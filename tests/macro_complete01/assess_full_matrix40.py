"""Separate full residual differential findings from macro-only qualification."""
from pathlib import Path
import json,math
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01';res=json.loads((R/'RESOURCE_PATHS.json').read_text());reports=[]
for opt in ['O0','O2']:
 d=Path(res[opt]['path'])/'MATRIXFD40_CONTEXT64TO65';p=d/'original';sets={}
 for name in ['macro_live_jacobian_fd.txt','macro_full_residual_fd.txt']:
  a=list(map(float,(p/name).read_text().split()));i=0;checks=[]
  while i<len(a):
   h=a[i:i+9];i+=9;n=int(h[0]);v=[a[i+k*n:i+(k+1)*n] for k in range(7)];i+=7*n;e=h[3]
   f1=[(x-y)/(2*e) for x,y in zip(v[3],v[4])];f2=[(x-y)/e for x,y in zip(v[5],v[6])];errs=[abs(x-y) for x,y in zip(v[2],f2)];j=max(range(n),key=lambda j:errs[j])
   checks.append(dict(kind=int(h[1]),column=int(h[2]),time=h[4],dt=h[5],iteration=h[6],head=v[0][int(h[2])-1],error_e=max(abs(x-y) for x,y in zip(v[2],f1)),error_half_e=max(errs),worst_node=j+1,J=v[2][j],FD=f2[j]))
  assert i==len(a);sets[name]=checks
 macro=sets['macro_live_jacobian_fd.txt'];assert {1,2,3,5}.issubset({x['kind'] for x in macro})
 assert max(max(x['error_e'],x['error_half_e']) for x in macro)<=1e-8
 restored=0
 for before in p.glob('replay_fd_*_before_*.bin'):
  assert before.read_bytes()==(p/before.name.replace('_before_','_after_')).read_bytes();restored+=1
 assert restored==12
 for x in sets['macro_full_residual_fd.txt']:
  assert max(x['error_e'],x['error_half_e'])<=1e-8,(opt,x)
 q=json.loads((d/'RESULT.json').read_text());assert q['status']=='FAILED' and not q['rows']
 reports.append(dict(opt=opt,scope='Actual trueperched, attachedcontact, activeprojector andlatefailure smoothstates',macro_derivative_bound_1e_8_pass=True,physical25_matrix_flux_restore_exact=True,full_F_derivative_bound_1e_8_pass=True,FD=sets,day65_accepted=False))
assert reports[0]['FD']==reports[1]['FD']
out=dict(scope='Macro and fullF differential columns qualify in trueperched, attached, activeprojector and late smoothstates. No day65 or fullperiod pass.',results=reports,models_launched=0)
(R/'BLOCK40_FULL_RESIDUAL_DIFFERENTIAL_QUALIFICATION.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(macro_gate=True,full_F_gate=True,restoration=True,models_launched=0)))
