"""Independent exact stock/transport equations and rational Thomas reference."""
import argparse,io,json,math,struct,sys,zipfile
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science95.read_actual95 import frames
from tests.nomacro_science96.make_requests96 import LOCAL,NATIVE
EL=F(1,10**9);ML=F(1,10**12);TL=F(1,10**10);CW=F(4.18);CG=F(.001212)
def packet(raw):
 assert len(raw)>=32,'REQUEST_TRUNCATED';magic,n,index,kind=struct.unpack_from('<4q',raw);assert magic==9601 and n>=2 and kind in [0,1] and len(raw)==32+8*(9*n+1),'REQUEST_SHAPE';offset=32;v={};loc={}
 for name,count in [('dz',n),('porosity',n),('solid',n),('water0',n),('water1',n),('T0',n),('g',n-1),('water',n+1),('gas',n+1)]:
  values=struct.unpack_from('<'+str(count)+'d',raw,offset);assert all(math.isfinite(x) for x in values),'NONFINITE_REQUEST';loc[name]=offset;v[name]=list(map(F,values));offset+=8*count
 assert offset==len(raw);return n,index,kind,v,loc
def result(raw,n,index,kind):
 assert len(raw)>=64,'RESULT_TRUNCATED';header=struct.unpack_from('<8q',raw);assert header[:4]==(9602,n,index,kind),'RESULT_IDENTITY'
 if kind==1:assert header[4:]==(2,0,0,0) and len(raw)==64,'ORIGINAL_WATER_REFUSAL_PROMOTED';return header,None,{}
 assert header[4:]==(0,1,1,0) and len(raw)==64+8*(7*n+6),'POSITIVE_RESULT_ROLE_OR_SHAPE';offset=64;v={};loc={}
 for name,count in [('global',3),('T1',n),('storage',n),('external',n),('residual',n),('water',n+1),('gas',n+1),('conductive',n+1)]:
  values=struct.unpack_from('<'+str(count)+'d',raw,offset);assert all(math.isfinite(x) for x in values),'NONFINITE_RESULT';loc[name]=offset;v[name]=list(map(F,values));offset+=8*count
 assert offset==len(raw);return header,v,loc
def capacity(v,k):return [s+CW*w+CG*(p-w) for s,p,w in zip(v['solid'],v['porosity'],v[k])]
def fluxes(v,temp):
 n=len(v['dz']);qc=[F(0)]+[v['g'][i]*(temp[i]-temp[i+1]) for i in range(n-1)]+[F(0)]
 def carried(volume,cp):return [F(0)]+[cp*volume[i]*(temp[i-1] if volume[i]>=0 else temp[i]) for i in range(1,n)]+[F(0)]
 return qc,carried(v['water'],CW),carried(v['gas'],CG)
def reference(v):
 n=len(v['dz']);c0,c1=capacity(v,'water0'),capacity(v,'water1');a=[F(0)]*n;b=[v['dz'][i]*c1[i] for i in range(n)];c=[F(0)]*n;rhs=[v['dz'][i]*c0[i]*v['T0'][i] for i in range(n)]
 for i,g in enumerate(v['g']):b[i]+=g;b[i+1]+=g;c[i]-=g;a[i+1]-=g
 for cp,face in [(CW,v['water']),(CG,v['gas'])]:
  for j in range(1,n):
   amount=cp*face[j]
   if amount>=0:b[j-1]+=amount;a[j]-=amount
   else:c[j-1]+=amount;b[j]-=amount
 for i in range(1,n):assert b[i-1]>0,'REFERENCE_PIVOT';f=a[i]/b[i-1];b[i]-=f*c[i-1];rhs[i]-=f*rhs[i-1]
 assert b[-1]>0;temp=[F(0)]*n;temp[-1]=rhs[-1]/b[-1]
 for i in range(n-2,-1,-1):assert b[i]>0;temp[i]=(rhs[i]-c[i]*temp[i+1])/b[i]
 return temp
def audit(request,raw):
 n,index,kind,v,_=packet(request);header,r,_=result(raw,n,index,kind);assert all(x>0 for x in v['dz']) and all(x>=0 for x in v['g']+v['solid']),'MATERIAL_DOMAIN'
 assert all(F(0)<=w<=p<=1 for name in ['water0','water1'] for w,p in zip(v[name],v['porosity'])),'WATER_DOMAIN'
 assert v['water'][0]==v['water'][-1]==v['gas'][0]==v['gas'][-1]==0 and v['gas']==[-x for x in v['water']],'DECLARED_FIXED_PORE_GAS_AND_CLOSED_PORTS'
 mass=[v['dz'][i]*(v['water1'][i]-v['water0'][i])-(v['water'][i]-v['water'][i+1]) for i in range(n)];maximum_mass=max(map(abs,mass))*10
 if kind==1:assert maximum_mass>ML,'NOT_A_REAL_STRICT_WATER_NEGATIVE';return dict(id=index,kind=kind,status='ORIGINAL_E08_WATER_GUARD_REFUSAL_PRESERVED',actual_E08_status=header[4],maximum_water_residual_kg_m2=float(maximum_mass),produced=False,complete_soil_energy=False)
 assert maximum_mass<=ML,'STRICT_LOCAL_WATER';temp=r['T1'];assert all(x>=0 for x in temp),'WARM_DOMAIN';c0,c1=capacity(v,'water0'),capacity(v,'water1');du=[v['dz'][i]*(c1[i]*temp[i]-c0[i]*v['T0'][i]) for i in range(n)];qc,qw,qg=fluxes(v,temp)
 ext=[sum(q[i]-q[i+1] for q in [qc,qw,qg]) for i in range(n)];res=[x-y for x,y in zip(du,ext)];assert max(map(abs,res))<=EL and abs(sum(du))<=EL,'INDEPENDENT_EVERY_CELL_OR_COLUMN_ENERGY'
 exact=reference(v);temp_error=max(abs(x-y) for x,y in zip(temp,exact));assert temp_error<=TL,'RATIONAL_REFERENCE_TEMPERATURE'
 assert max(abs(x-y) for name,expected in [('storage',du),('external',ext),('residual',res),('conductive',qc),('water',qw),('gas',qg)] for x,y in zip(r[name],expected))<=EL,'FORGED_PRODUCER_BOOK_OR_FLUX'
 assert max(abs(r['global'][0]-sum(du)),abs(r['global'][1]),abs(r['global'][2]-sum(res)))<=EL,'FALSE_EXTERIOR_OR_GLOBAL_BOOK'
 midpoint=[v['dz'][i]*(c0[i]+c1[i])/2*(temp[i]-v['T0'][i]) for i in range(n)]
 return dict(id=index,kind=kind,status='UNCHANGED_E08_ACTUAL_WATER_FULL_DECLARED_SENSIBLE_ENERGY_PASS',nodes=n,actual_E08_status=0,produced=True,complete_soil_energy=True,full_SWAP_energy_complete=False,maximum_water_residual_kg_m2=float(maximum_mass),maximum_independent_cell_energy_residual_J_cm2=float(max(map(abs,res))),independent_column_inventory_change_J_cm2=float(sum(du)),actual_exterior_energy_J_cm2=0.,maximum_rational_temperature_difference_C=float(temp_error),missing_liquid_transport_residual_J_cm2=float(max(abs(du[i]-(qc[i]-qc[i+1]+qg[i]-qg[i+1])) for i in range(n))),missing_gas_transport_residual_J_cm2=float(max(abs(du[i]-(qc[i]-qc[i+1]+qw[i]-qw[i+1])) for i in range(n))),wrong_midpoint_storage_residual_J_cm2=float(max(abs(midpoint[i]-ext[i]) for i in range(n))),cells=[dict(cell=i+1,true_inventory_change_J_cm2=float(du[i]),actual_net_port_energy_J_cm2=float(ext[i]),residual_J_cm2=float(res[i])) for i in range(n)])
def controls(request,raw,negative_request,negative_raw):
 n,index,kind,v,ploc=packet(request);_,r,rloc=result(raw,n,index,kind);assert kind==0;mutations=[]
 mutations.append(('truncated_output',request,raw[:-1]))
 b=bytearray(raw);i,j=n//2,n//2+1;c1=capacity(v,'water1');delta=F(1,100);struct.pack_into('<d',b,rloc['T1']+i*8,float(r['T1'][i]+delta));struct.pack_into('<d',b,rloc['T1']+j*8,float(r['T1'][j]-delta*v['dz'][i]*c1[i]/(v['dz'][j]*c1[j])));_,rr,_=result(b,n,index,kind);assert abs(sum(v['dz'][k]*c1[k]*(rr['T1'][k]-r['T1'][k]) for k in range(n)))<=EL;mutations.append(('opposite_T_errors_column_inventory_preserved',request,b))
 b=bytearray(request);struct.pack_into('<d',b,ploc['solid'],float(v['solid'][0]+F(1,100)));mutations.append(('foreign_original_material_stock',b,raw))
 b=bytearray(request);fi=n//2;struct.pack_into('<d',b,ploc['water']+fi*8,float(-v['water'][fi]));struct.pack_into('<d',b,ploc['gas']+fi*8,float(v['water'][fi]));mutations.append(('flipped_internal_transport_column_mass_still_cancels',b,raw))
 b=bytearray(request)
 for k in range(n+1):struct.pack_into('<d',b,ploc['gas']+k*8,0.)
 mutations.append(('omitted_compensating_gas',b,raw));b=bytearray(raw);struct.pack_into('<d',b,rloc['global']+8,.001);mutations.append(('fictitious_exterior_book',request,b));b=bytearray(raw);struct.pack_into('<d',b,rloc['T1'],float(r['T1'][0]+1));mutations.append(('foreign_accepted_temperature',request,b))
 b=bytearray(negative_raw);struct.pack_into('<q',b,4*8,0);struct.pack_into('<q',b,5*8,1);mutations.append(('original_water_failure_promoted',negative_request,b));refused=[]
 for name,p,rdata in mutations:
  try:audit(bytes(p),bytes(rdata))
  except (AssertionError,struct.error) as e:refused.append(dict(name=name,reason=str(e),refused=True))
  else:raise AssertionError(('Accepted invalid96 physical or role control',name))
 assert len(refused)==8;return refused
def verify_bindings(manifest,requests):
 ars={'local':RetainedArchive(LOCAL),'native':RetainedArchive(NATIVE)};zips={};parsed={};checked=0
 for r in manifest['requests']:
  body=(requests/r['file']).read_bytes();n,index,kind,_,_=packet(body);payload=struct.pack('<2q',n,kind)+body[32:];assert H(payload)==r['request_payload_sha256']
  for b in r['source_bindings']:
   key=(b['context'],b['case'])
   if key not in parsed:
    if b['context'].startswith('local-'):raw=ars['local'].read('results/'+b['context']+'/case'+str(b['case'])+'-trace1/accepted-water-heat95.bin')
    else:
     aid=str(b['original_HTTP_id'])
     if aid not in zips:zips[aid]=zipfile.ZipFile(io.BytesIO(ars['native'].read('native-http/'+aid+'.zip')))
     raw=zips[aid].read('results/case'+str(b['case'])+'-trace1/accepted-water-heat95.bin')
    assert H(raw)==b['original_trace_sha256'];parsed[key]=(raw,frames(raw))
   raw,fs=parsed[key];row=fs[b['original_step']-1];v=row['v'];assert row['offset']==b['original_frame_offset'] and H(raw[row['offset']:row['offset']+b['original_frame_bytes']])==b['original_frame_sha256']
   dt=row['scalar'][1];solid=[float(sum(x*cp*rho for x,cp,rho in [(v['quartz'][i],800,2660),(v['clay'][i],900,2650),(v['organic'][i],1920,1300)])/10**6) for i in range(n)];water=[0.]+[float(-dt*v['q'][i]) for i in range(1,n)]+[0.];gas=[-x for x in water];gas[0]=gas[-1]=0.
   arrays=[list(map(float,v[k])) for k in ['dz','porosity']]+[solid]+[list(map(float,v[k])) for k in ['water0','water1','T0']]+[[float(dt*v['conductivity'][i]/v['distance'][i]) for i in range(1,n)],water,gas]
   expected=struct.pack('<2q',n,kind)+struct.pack('<'+str(9*n+1)+'d',*[x for a in arrays for x in a]);assert expected==payload,'REQUEST_NOT_ACTUAL_ORIGINAL_STOCK_PORTS';assert b['kind']==kind and (b['original_step']==1)==(kind==0);checked+=1
 assert checked==36;return checked
def read(bundle,output,expected_producer='8e823b0a258489b623c55bd7e8df3a2c1b880c0f'):
 build=json.loads((bundle/'BUILD96.json').read_bytes());assert build['actual_source']==expected_producer and build['status']=='ACTUAL96_UNCHANGED_E08_REAL_WATER_TRIALS_COMPLETE_INDEPENDENT_BALANCE_READ_PENDING';requests=bundle/'requests';mf=json.loads((requests/'REQUESTS96.json').read_bytes());assert H((requests/'REQUESTS96.json').read_bytes())==build['request_manifest_sha256']
 for path,sha in build['source_sha256'].items():
  assert H(git('show',expected_producer+':'+path))==sha
  if path.startswith('src/'):assert git('show',expected_producer+':'+path)==git('show','20ceb67b57c3a37603d55e86490bfce40c3b9fd2:'+path)
 checked=verify_bindings(mf,requests);reports=[];positive=None;negative=None
 for row in mf['requests']:
  p=(requests/row['file']).read_bytes();raw=(bundle/'results'/row['file']).read_bytes();assert H(p)==row['sha256'] and H(raw)==build['result_files'][row['file']]['sha256'];r=audit(p,raw);reports.append(r)
  if r['kind']==0 and positive is None:positive=(p,raw)
  if r['kind']==1 and negative is None:negative=(p,raw)
 assert positive and negative;ctrl=controls(*positive,*negative);r=dict(status='INDEPENDENT96_ACTUAL_WATER_CONSERVATIVE_SENSIBLE_CORRECTION_AND_REAL_MASS_REFUSALS_PASS',actual_independent_reader_source=git('rev-parse','HEAD').decode().strip(),actual_E08_producer=expected_producer,optimization=build['optimization'],source_bindings_actually_rederived=checked,cases=reports,physical_controls_refused=ctrl,count=len(ctrl),maximum_cell_energy_residual_J_cm2=max(c['maximum_independent_cell_energy_residual_J_cm2'] for c in reports if c['kind']==0),maximum_column_energy_residual_J_cm2=max(abs(c['independent_column_inventory_change_J_cm2']) for c in reports if c['kind']==0),maximum_rational_temperature_difference_C=max(c['maximum_rational_temperature_difference_C'] for c in reports if c['kind']==0),all_original_energy_and_mass_limits_unchanged=True,all_three_E08_physical_sources_literal=True,full_SWAP_energy_complete=False,production_default_B1_patch_selected=False,original_hydraulic_thermal_or_project_periods_reexecuted=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k] for k in ['status','optimization','source_bindings_actually_rederived','count','maximum_cell_energy_residual_J_cm2','maximum_column_energy_residual_J_cm2','maximum_rational_temperature_difference_C']}));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.bundle,a.output)
