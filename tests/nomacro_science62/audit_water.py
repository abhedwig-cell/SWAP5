"""Fresh read-only actual E52 water-to-phase interface audit; no model replay.

Original E52 remains its separately qualified warm-soil model. A failed proposed
binding is not an E52 regression, and is never repaired by inventing water flux.
"""
import argparse,hashlib,io,json,subprocess,sys,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import read_request,read_result
DATA='bbad2b6a9faa629100659407421f292c31e3dadb'
INDEX='integration/nomacro-energy52/RAW/ENERGY52_APPLICATION_NATIVE_RAW_V1.zip.parts.json'
SHA='836f5f2b11e8cc3ab1182cd70b0df355e6163d52c73a41a5fd0052dd3e3a9f6d'
H=lambda b:hashlib.sha256(b).hexdigest();EX=lambda x:D.from_float(float(x));LIMIT=D('1e-12')
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def frames(body):
 lines=iter(body.decode().splitlines())
 for line in lines:
  h=line.split();assert len(h)==7 and h[0]=='STEP52';step,kind,calls,day=map(int,h[1:5]);clock,dt=map(float,h[5:]);assert kind in [1,2,3]and dt>0
  for tag,n in [('ATMOS52',8),('PORTS52',8),('ORIGIN52',9),('PRIMARY52',4),('FULL52',9)]:
   v=next(lines).split();assert v[0]==tag and len(v)==n+1
  q=read_request(lines);r=read_result(lines,len(q['dz']));assert r['produced'];yield step,kind,clock,dt,q
def inspect(body):
 maximum=D(0);first=None;first_two=[];nodes=set();count=0;bad=0;missing=set();gas_missing=set();gas_active=False;prior=None;local_exact=D(0);gas_volume_residual=D(0);first_material=None;material_changed=False
 with localcontext()as ctx:
  ctx.prec=100
  for step,kind,clock,dt,q in frames(body):
   n=len(q['dz']);nodes.add(n);count+=1
   assert all(not q[k]for k in ['phase_change_active','vapor_active','macro_active','mechanical_active'])
   assert all(0<=a<=s and 0<=b<=s for a,b,s in zip(q['water0'],q['water1'],q['porosity']))
   if prior is not None:assert q['water0']==prior
   prior=q['water1'];rr=[];exact=[];gas_rr=[]
   material={k:q[k]for k in ['dz','porosity','solid','reference','water_cp','gas_cp']}
   if first_material is None:first_material=material
   material_changed|=material!=first_material
   for i in range(n):
    # Actual proposed real64 SI caller packets, not continuity-reconstructed ports.
    m0=EX(10*q['dz'][i]*q['water0'][i]);m1=EX(10*q['dz'][i]*q['water1'][i]);left=EX(10*q['water_face'][i]);right=EX(10*q['water_face'][i+1]);si=EX(10*q['water_in'][i]);so=EX(10*q['water_out'][i]);rr.append(m1-m0-left+right-si+so)
    exact.append(D(10)*(EX(q['dz'][i])*(EX(q['water1'][i])-EX(q['water0'][i]))-EX(q['water_face'][i])+EX(q['water_face'][i+1])-EX(q['water_in'][i])+EX(q['water_out'][i])))
    if q['water_in'][i]!=0 and not q['water_source_available'][i]:missing.add('source_in:'+str(i+1))
    gas_rr.append(EX(q['dz'][i])*(EX(q['water0'][i])-EX(q['water1'][i]))-EX(q['gas_face'][i])+EX(q['gas_face'][i+1])-EX(q['gas_in'][i])+EX(q['gas_out'][i]))
    if q['gas_in'][i]!=0 and not q['gas_source_available'][i]:gas_missing.add('source_in:'+str(i+1))
   if q['water_face'][0]>0 and not q['water_boundary_available'][0]:missing.add('top_in')
   if q['water_face'][-1]<0 and not q['water_boundary_available'][1]:missing.add('bottom_in')
   if q['gas_face'][0]>0 and not q['gas_boundary_available'][0]:gas_missing.add('top_in')
   if q['gas_face'][-1]<0 and not q['gas_boundary_available'][1]:gas_missing.add('bottom_in')
   gas_volume_residual=max(gas_volume_residual,max(map(abs,gas_rr)))
   gas_active|=any(x!=0 for k in ['gas_face','gas_in','gas_out']for x in q[k]);value=max(map(abs,rr));maximum=max(maximum,value);local_exact=max(local_exact,max(map(abs,exact)));nb=sum(abs(x)>LIMIT for x in rr);bad+=nb
   row=dict(step=step,cells=n,clock=clock,dt=dt,maximum_mapped_mass_residual_kg_m2=str(value),maximum_exact_physical_conversion_residual_kg_m2=str(max(map(abs,exact))),cells_exceeding_phase_binding_limit=nb)
   if step<=2:first_two.append(dict(**row,actual_request=q,maximum_dry_gas_volume_residual_cm=str(max(map(abs,gas_rr)))))
   if nb and first is None:first=dict(**row,node=next(i+1 for i,x in enumerate(rr)if abs(x)>LIMIT),actual_residuals_kg_m2=list(map(str,rr)))
 return dict(actual_intervals=count,actual_grid_sizes=sorted(nodes),actual_cell_intervals=count*next(iter(nodes))if len(nodes)==1 else None,maximum_mapped_mass_residual_kg_m2=str(maximum),maximum_exact_physical_conversion_residual_kg_m2=str(local_exact),cells_exceeding_phase_binding_limit=bad,first_proposed_binding_refusal=first,first_two_actual_intervals=first_two,missing_active_liquid_donors=sorted(missing),actual_nonzero_dry_gas_ports=gas_active,missing_active_dry_gas_donors=sorted(gas_missing),maximum_dry_gas_volume_residual_cm=str(gas_volume_residual),original_geometry_and_material_changed=material_changed,original_requests_have_no_soil_ice_inventory=True)
def main(output):
 actor=git('rev-parse','HEAD').decode().strip();ix=json.loads(git('show',DATA+':'+INDEX));assert ix['bytes']==60585907 and ix['sha256']==SHA;parts=[]
 for p in ix['parts']:
  b=git('show',DATA+':'+p['path']);assert len(b)==p['bytes']and H(b)==p['sha256'];parts.append(b)
 raw=b''.join(parts);assert len(raw)==ix['bytes']and H(raw)==SHA;rows=[]
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'));assert mf['scientific_actor']=='5a6cca5101a367dc150415be4cdf028b88e595eb'and mf['actual_original_water_coupling_qualified']and not mf['whole_SWAP_energy_qualified']
  for name,pin in mf['original_HTTP'].items():
   b=z.read(name);assert len(b)==pin['bytes']and H(b)==pin['sha256']
   with zipfile.ZipFile(io.BytesIO(b))as original:
    top=json.loads(original.read('RESULT.json'));assert top['actual_source']==mf['scientific_actor'];path='full/original/energy52-steps.txt';body=original.read(path)
    rows.append(dict(original_HTTP_member=name,original_HTTP_sha256=H(b),actual_scientific_actor=top['actual_source'],compiler_sha256=top['compiler_sha256'],optimization=top['optimization'],actual_request_member=path,actual_request_member_bytes=len(body),actual_request_member_sha256=H(body),audit=inspect(body)))
 result=dict(status='ACTUAL_WATER_TO_FROZEN_PHASE_INTERFACE_AUDIT_ONLY',actual_reader_source=actor,actual_reader_sha256=H(Path(__file__).read_bytes()),literal_protocol_helper_sha256=H(git('show','HEAD:app/soil_energy08/protocol.py')),original_data=DATA,original_index=INDEX,original_partset_sha256=SHA,contexts=rows,proposed_mass_binding_limit_kg_m2=str(LIMIT),actual_new_phase_bindings_executed=0,original_warm_E52_qualification_unchanged=True,soil_ice_convention_not_inferred_from_original_RFCP=True,actual_application_profile_coupling_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,old_closed_owner_executed=False,old_owner_HEAD_projected=False,downloaded_binaries_executed=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);main(p.parse_args().output)
