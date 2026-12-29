"""Independent Decimal node accounting of retained, unchanged original heat data.

No model execution. A continuity-derived water flux is never a Richards-law proof.
Missing physical energy terms remain unknown, including active inflow temperature.
"""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,io,json,re,subprocess,tarfile

ROOT=Path(__file__).resolve().parents[2]
H=lambda body:hashlib.sha256(body).hexdigest()
PINS={'windows':'2e0c3fbc5efd12c20242004bbe1a7298659b2bf1cd69df417465535b555a8d68','linux':'6d03dced083e4e18fa4e5e70a44d260eb0e1015da4e695e520b7c47af4d26825'}
D=Decimal

def heat(body):
 lines=iter(body.decode().splitlines());steps=[]
 with localcontext() as context:
  context.prec=100
  for line in lines:
   header=line.split();assert len(header)==17 and header[0]=='HEAT_STEP'
   assert header[-1]=='F' and header[-2]=='F','Original incomplete energy flags promoted'
   clock,dt=D(header[1]),D(header[2]);n=int(header[3]);nodes=[]
   for i in range(n):
    row=next(lines).split();assert row[:2]==['HEAT_NODE',str(i+1)] and len(row)==12
    v=list(map(D,row[2:]));assert all(x.is_finite() for x in v);nodes.append(v)
   frozen=[];physical=[];residual=[];composition=[]
   for dz,sat,w0,w1,t0,t1,capacity,solid,above,below in nodes:
    assert dz>0 and capacity>0
    stored=dz*capacity*(t1-t0);frozen.append(stored);residual.append(stored-above+below)
    c0=solid+D('4.18')*w0+D('0.001212')*(sat-w0)
    c1=solid+D('4.18')*w1+D('0.001212')*(sat-w1)
    physical.append(dz*(c1*t1-c0*t0));composition.append(dz*(t1+t0)/2*(c1-c0))
   assert all(left[-1]==right[-2] for left,right in zip(nodes,nodes[1:])),'Unmatched conductive face'
   boundary=nodes[0][-2]-nodes[-1][-1]
   maximum=max(map(abs,residual));global_residual=sum(frozen,D(0))-boundary
   assert maximum<=D('1e-9') and abs(global_residual)<=D('1e-9'),'Local or global original conduction budget exceeded'
   counterfactual=sum(physical,D(0))-boundary;changing_composition=sum(composition,D(0))
   assert abs(counterfactual-changing_composition)<=D('1e-9'),'Unexplained energy beyond unchanged conduction and mixture identity'
   steps.append(dict(t0=str(clock),dt=str(dt),nodes=n,local_residual_max=str(maximum),global_residual=str(global_residual),physical_storage_change=str(sum(physical,D(0))),conductive_into=str(boundary),changing_composition_energy=str(changing_composition),zero_missing_terms_counterfactual_residual=str(counterfactual)))
 assert steps
 return steps

def carriers(body):
 lines=iter(body.decode().splitlines());steps=[]
 with localcontext() as context:
  context.prec=100
  for line in lines:
   h=line.split();assert len(h)==5 and h[0]=='CARRIER_STEP' and h[4]=='0','Nonmacro carrier observations only'
   t0,dt=D(h[1]),D(h[2]);n=int(h[3]);nodes=[];residual=[]
   for i in range(n):
    row=next(lines).split();assert row[:2]==['CARRIER_NODE',str(i+1)] and len(row)==16
    v=list(map(D,row[2:]));assert all(x.is_finite() for x in v)
    dz,fraction,w0,w1,immobile,above,below,root,outward,inward,exchange,drip,temp0,temp1=v
    assert dz>0 and fraction==1 and exchange==0
    residual.append(dz*fraction*(w1-w0+immobile)-dt*(-above+below-root-outward+inward+exchange+drip));nodes.append(v)
   assert all(left[6]==right[5] for left,right in zip(nodes,nodes[1:]))
   maximum=max(map(abs,residual));assert maximum<=D('1e-10'),'Local water budget exceeded'
   top_in=dt*max(-nodes[0][5],D(0));bottom_in=dt*max(nodes[-1][6],D(0))
   steps.append(dict(t0=str(t0),dt=str(dt),nodes=n,local_water_residual_max=str(maximum),top_in_cm=str(top_in),bottom_in_cm=str(bottom_in),top_in_energy_sensitivity_j_cm2_per_K=str(D('4.18')*top_in),external_liquid_donor_temperature_available=False,gas_energy_available=False))
 assert steps
 return steps

def controls(body):
 lines=body.decode().splitlines();i=next(i for i,s in enumerate(lines) if s.startswith('HEAT_NODE 1 '));left=lines[i].split();right=lines[i+1].split()
 # Change one shared face: the whole-column cancellation remains exact while
 # two local equations acquire equal/opposite errors. This must be refused.
 shifted=str(D(left[-1])+D('0.001'));left[-1]=shifted;right[-2]=shifted;lines[i]=' '.join(left);lines[i+1]=' '.join(right)
 try:heat(('\n'.join(lines)+'\n').encode())
 except AssertionError:return 'EQUAL_OPPOSITE_LOCAL_ERRORS_WITH_GLOBAL_CANCELLATION_REFUSED'
 raise AssertionError('Local residual failure hidden by column sum')

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--original-temperature',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args();current=a.original_temperature.read_bytes().replace(b'\r\n',b'\n');reports=[]
 for host,pin in PINS.items():
  path='research/hybrid-water01/thermal-carriers-'+host+'-20261111.tar.xz';raw=subprocess.check_output(['git','cat-file','blob','HEAD:'+path],cwd=ROOT);assert H(raw)==pin
  with tarfile.open(fileobj=io.BytesIO(raw),mode='r:xz') as archive:
   names={m.name:m for m in archive if m.isfile()}
   for case in ['grass-O0','grass-O2','hupsel-O0','hupsel-O2']:
    prefix='phase-0/'+case+'/'
    source=archive.extractfile(names[prefix+'temperature.f90']).read();normalized=source.decode('cp1252').replace('\r\n','\n')
    stripped=re.sub(r'! BEGIN (?:HEAT|CARRIER) OBSERVATION\n.*?! END (?:HEAT|CARRIER) OBSERVATION\n','',normalized,flags=re.S).encode('cp1252')
    assert stripped==current,'Relevant original temperature operations changed; inheritance refused'
    hn=next(n for n in names if n.startswith(prefix) and n.endswith('/original-heat-accounting.txt'));cn=next(n for n in names if n.startswith(prefix) and n.endswith('/original-thermal-carriers.txt'))
    hb=archive.extractfile(names[hn]).read();cb=archive.extractfile(names[cn]).read();hs=heat(hb);cs=carriers(cb)
    assert [(s['t0'],s['dt'],s['nodes']) for s in hs]==[(s['t0'],s['dt'],s['nodes']) for s in cs]
    reports.append(dict(host=host,case=case,archive=path,archive_sha256=pin,heat_member=hn,heat_member_sha256=H(hb),carrier_member=cn,carrier_member_sha256=H(cb),original_temperature_operations_exact=True,observed_temperature_source_sha256=H(source),steps=len(hs),node_observations=sum(s['nodes'] for s in hs),maximum_local_conduction_residual_j_cm2=str(max(D(s['local_residual_max']) for s in hs)),maximum_local_continuity_residual_cm=str(max(D(s['local_water_residual_max']) for s in cs)),maximum_zero_missing_terms_counterfactual_residual_j_cm2=str(max(abs(D(s['zero_missing_terms_counterfactual_residual'])) for s in hs)),changing_composition_identity_checked=True,maximum_composition_energy_j_cm2=str(max(abs(D(s['changing_composition_energy'])) for s in hs)),active_top_inflow_steps=sum(D(s['top_in_cm'])>0 for s in cs),missing_external_liquid_temperature=True,full_energy_balance_complete=False,negative_control=controls(hb)))
 q=dict(status='INDEPENDENT_RETAINED_NONMACRO_LOCAL_HEAT_AND_WATER_ACCOUNTING_COMPLETE_PHYSICAL_ENERGY_INCOMPLETE',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),original_temperature_sha256=H(a.original_temperature.read_bytes()),contexts=reports,model_executions=0,compiler_executions=0,excluded_tillage_bottom9_model_and_negative_selections=0,richards_constitutive_residual_qualified=False,water_limitation='Original accepted face fluxes may be reconstructed from continuity; these are local accounting checks, not independent Darcy/Richards-law checks.',energy_decision='Actual nonzero inflow lacks external donor temperature and gas/reference terms. The original temperature solve contains conduction with composition-averaged capacity. No missing energy is assigned zero; counterfactual residual is not an actual complete physical residual.',scientific_equivalence='NOT_QUALIFIED')
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8',newline='\n');print(q['status'],len(reports),'contexts',sum(r['node_observations'] for r in reports),'node observations')
if __name__=='__main__':main()
