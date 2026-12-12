"""Independent numerical closure limits, local cancellation and managed refusals."""
import argparse,hashlib,json,math,os,shutil,subprocess
from decimal import Decimal as D,localcontext
from pathlib import Path
R=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args()
T=a.output.resolve();T.mkdir(exist_ok=False)
def literal(x):
 if math.isnan(x):return 'ieee_value(0d0,ieee_quiet_nan)'
 return format(x,'.17e').replace('e','d')
cases=[]
def add(name,**changes):
 q=dict(dt=1.,pde=[0.]*4,dz=[1.]*4,w0=[.25]*4,w1=[.25]*4,v0=0.,v1=0.,inlet=0.,evap=0.,out=0.,top=0.,shape=False);q.update(changes);cases.append((name,q))
add('closed');add('pond-store',v0=.2,v1=.21,inlet=.01)
add('local-cancellation',pde=[1e-12,-1e-12,0.,0.]);add('column-only',pde=[2e-15]*4)
add('pond-loss',inlet=.01);add('wrong-shape',shape=True);add('nan-dt',dt=float('nan'));add('negative-water',w0=[-.01]*4)
add('zero-dt',dt=0.);add('retry-closed')
src=['program check','use iso_fortran_env,only:int64','use ieee_arithmetic','use mod_energy17_water_acceptance','implicit none','type(water_acceptance17_t)::r','real(8)::dt,pde(4),dz(4),w0(4),w1(4),v0,v1,inlet,evap,out,top','integer(int64)::before(23),after(23)']
snapshot='transfer([dt,pde,dz,w0,w1,v0,v1,inlet,evap,out,top],before)'
for i,(name,q) in enumerate(cases):
 for key,value in q.items():
  if key=='shape':continue
  src.append(key+'='+('['+','.join(map(literal,value))+']' if isinstance(value,list) else literal(value)))
 src+=['before='+snapshot,'call assess_energy17_water(dt,'+('pde(:3)' if q['shape'] else 'pde')+',dz,w0,w1,v0,v1,inlet,evap,out,top,r)','after='+snapshot,"if(any(before/=after))error stop 'INPUT_CHANGED'",f"write(*,*)'CASE',{i},r%evaluated,r%closed",'if(r%evaluated)then',"write(*,'(*(es46.35e4,1x))')r%cell_residual","write(*,'(*(es46.35e4,1x))')r%cell_limit","write(*,'(*(es46.35e4,1x))')r%column_residual,r%column_limit,r%pond_residual,r%pond_limit",'else',"if(allocated(r%cell_residual).or.allocated(r%cell_limit))error stop 'INVALID_DIAGNOSTIC_PUBLISHED'",'endif']
src+=['end program'];source='\n'.join(src)+'\n';reports=[]
for opt in (a.opt,):
 O=T/('water-policy-'+opt);O.mkdir(exist_ok=True);(O/'driver.f90').write_text(source,encoding='utf8')
 cmd=['gfortran','-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all',str(R/'src/solver/mod_energy17_water_acceptance.f90'),str(O/'driver.f90'),'-J',str(O),'-o',str(O/('driver.exe' if os.name=='nt' else 'driver'))]
 q=subprocess.run(cmd,cwd=O,capture_output=True,timeout=30);(O/'compile.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
 q=subprocess.run([str(O/('driver.exe' if os.name=='nt' else 'driver'))],capture_output=True,timeout=10);(O/'run.stdout').write_bytes(q.stdout);(O/'run.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
 rows=iter(q.stdout.decode().splitlines());observations=[]
 for i,(name,c) in enumerate(cases):
  h=next(rows).split();assert h[:2]==['CASE',str(i)];evaluated=h[2]=='T';closed=h[3]=='T'
  with localcontext() as ctx:
   ctx.prec=100;ex=D.from_float
   expected_eval=not c['shape'] and math.isfinite(c['dt']) and c['dt']>0 and min(c['w0'])>=0
   assert evaluated==expected_eval
   if evaluated:
    actual=[list(map(D,next(rows).split())) for _ in range(3)]
    cell=[ex(c['dt'])*ex(x) for x in c['pde']];limit=[D('.25')*min(D('1e-10'),128*ex(2**-52)*ex(dz)*(ex(a)+ex(b))) for dz,a,b in zip(c['dz'],c['w0'],c['w1'])]
    pr=ex(c['v1'])-ex(c['v0'])+ex(c['evap'])-ex(c['inlet'])+ex(c['out'])-ex(c['top'])
    scale=max(ex(2**-1022),sum(map(ex,[c['v0'],c['v1'],c['inlet'],c['evap'],c['out'],abs(c['top'])]),D(0)))
    pl=D('.25')*min(D('1e-10'),128*ex(2**-52)*scale)
    expect=[cell,limit,[sum(cell,D(0)),limit[0],pr,pl]]
    # es46.35 output has36 significant digits; permit only its explicit
    # representation rounding, independently of unchanged physical gates.
    for ar,er in zip(actual,expect):assert len(ar)==len(er) and all(abs(a-e)<=max(D('1e-360'),D('1e-33')*abs(e)) for a,e in zip(ar,er)),(name,list(map(str,ar)),list(map(str,er)))
    expected_closed=all(abs(a)<=b for a,b in zip(cell,limit)) and abs(sum(cell,D(0)))<=limit[0] and abs(pr)<=pl
   else:expected_closed=False
   assert closed==expected_closed
  observations.append(dict(name=name,evaluated=evaluated,closed=closed,inputs_bit_exact=True,independent_100_digit_limits=True))
 assert next(rows,None) is None
 reports.append(dict(optimization=opt,actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),compiler_sha256=hashlib.sha256(Path(shutil.which('gfortran')).read_bytes()).hexdigest(),source_sha256=hashlib.sha256((R/'src/solver/mod_energy17_water_acceptance.f90').read_bytes()).hexdigest(),observations=observations,command=cmd))
(T/'RESULT.json').write_text(json.dumps(dict(status='ACTUAL_NUMERICAL_WATER_CRITERIA_INPUTS_AND_INDEPENDENT_LIMITS_LOCAL_PASS',reports=reports),indent=2)+'\n',encoding='utf8');print(json.dumps(dict(status='ACTUAL_NUMERICAL_WATER_CRITERIA_INPUTS_AND_INDEPENDENT_LIMITS_LOCAL_PASS',optimization=a.opt,cases=len(cases))))
