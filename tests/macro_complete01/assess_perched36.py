"""Independent actual matrix, FD/restoration and pressure-zero operator evidence."""
from pathlib import Path
import json,math
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01'
res=json.loads((R/'RESOURCE_PATHS.json').read_text());reports=[]
for opt in ['O0','O2']:
 b=Path(res[opt]['path']);fd=b/'PERCHEDFD36_CONTEXT64TO65/original'
 a=list(map(float,(fd/'macro_live_jacobian_fd.txt').read_text().split()));i=0;checks=[]
 for before in fd.glob('replay_fd_*_before_*.bin'):
  assert before.read_bytes()==(fd/before.name.replace('_before_','_after_')).read_bytes()
 while i<len(a):
  h=a[i:i+9];i+=9;n=int(h[0]);v=[a[i+k*n:i+(k+1)*n] for k in range(7)];i+=7*n;e=h[3]
  f1=[(x-y)/(2*e) for x,y in zip(v[3],v[4])];f2=[(x-y)/e for x,y in zip(v[5],v[6])]
  checks.append(dict(kind=int(h[1]),column=int(h[2]),time=h[4],iteration=h[6],Jnorm=max(map(abs,v[2])),error_e=max(abs(x-y) for x,y in zip(v[2],f1)),error_half_e=max(abs(x-y) for x,y in zip(v[2],f2))))
 systems=b/'PERCHED_V36_CONTEXT64TO65/original/macro_perched_systems.txt'
 ar=list(map(float,systems.read_text().split()));i=count=0;worst=0.
 while i<len(ar):
  n,nr=map(int,ar[i:i+2]);i+=5;v=[ar[i+k*n:i+(k+1)*n] for k in range(5+2*nr)];i+=(5+2*nr)*n
  aa,bb,cc,rr=v[:4];u=v[4:4+nr];w=v[4+nr:4+2*nr];x=v[-1]
  dots=[math.fsum(q*z for q,z in zip(wk,x)) for wk in w]
  for j in range(n):
   terms=[bb[j]*x[j],-rr[j],*(uk[j]*d for uk,d in zip(u,dots))]
   if j:terms.append(aa[j]*x[j-1])
   if j+1<n:terms.append(cc[j]*x[j+1])
   err=abs(math.fsum(terms));worst=max(worst,err);assert err/(1+max(map(abs,rr)))<=5e-12
  count+=1
 z=list(map(float,(fd/'macro_zero_contact_operator.txt').read_text().split()));i=0;jumps=[]
 while i<len(z):
  h=z[i:i+10];i+=10;n,nd=map(int,h[:2]);col=int(h[5])-1
  vec=[z[i+k*n:i+(k+1)*n] for k in range(4)];i+=4*n
  sat=z[i:i+n*nd];i+=n*nd;uns=z[i:i+n*nd];i+=n*nd;cm=z[i:i+24*nd];i+=24*nd
  jumps.append(dict(epsilon=h[6],side=h[7],head=vec[0][col],gwl=h[8],pegwl=h[9],matrix_residual=vec[2][col],macro_exchange=vec[3][col],sat_outflow=math.fsum(sat[col*nd:(col+1)*nd]),unsat_outflow=math.fsum(uns[col*nd:(col+1)*nd]),incoming_factors=[cm[24*d+7] for d in range(nd)],outgoing_factors=[cm[24*d+15] for d in range(nd)]))
 q=json.loads((b/'PERCHED_V36_CONTEXT64TO65/RESULT.json').read_text())
 reports.append(dict(opt=opt,model_status=q['status'],elapsed_seconds=q['elapsed_seconds'],day65_accepted=False,physical25_matrix_and_flux_restore_exact=True,FD=checks,perched_linear_systems=count,max_linear_residual=worst,pressure_zero_operator=jumps))
out=dict(scope='Actual originalday64 context. Perched Jacobian partial-interval differential evidence; no acceptedday65 or fullperiod claim.',results=reports,models_launched=0)
(R/'BLOCK36_PERCHED_DIFFERENTIAL_AND_BOUNDARY.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
