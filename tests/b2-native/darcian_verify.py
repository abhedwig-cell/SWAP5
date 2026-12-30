"""Compile actual native provider and compare independent standard-MvG integral.

No Python physical process enters executable/application; numpy oracle is tests.
"""
import argparse,hashlib,json,math,subprocess,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
SOURCES=['src/solver/mod_soil_water_solver_contract.f90','src/solver/mod_b110_default_mvg_provider.f90',
 'src/solver/mod_surface_evaporation_capacity_contract.f90','src/solver/mod_b110_surface_evaporation_capacity_provider.f90',
 'src/solver/mod_b2_darcian_surface_capacity_provider.f90','tests/b2-native/darcian_driver.f90']
X,W=np.polynomial.legendre.leggauss(160)
def conductivity(s,p):
 a,n,l,ks=p;m=1-1/n;lns=-m*np.log1p((a*s)**n)
 return ks*np.exp(l*lns)*(-np.expm1(m*np.log1p(-np.exp(lns/m))))**2
def integral(p,hn,hs,q):
 span=np.log((-hs)/(-hn));s=(-hn)*np.exp(.5*span*(X+1));k=conductivity(s,p)
 return float(np.sum(.5*span*W*s*k/(k+q)))
def oracle(p,hn,hs,d):
 if hn-hs<=d:return 0.
 span=np.log((-hs)/(-hn));s=(-hn)*np.exp(.5*span*(X+1));k=conductivity(s,p)
 lo=0.;hi=float(np.sum(.5*span*W*s*k))/d
 for _ in range(75):
  mid=(lo+hi)/2
  if integral(p,hn,hs,mid)>d:lo=mid
  else:hi=mid
 return (lo+hi)/2
def run(out,opt):
 out.mkdir(parents=True,exist_ok=True);exe=out/'darcian_driver.exe'
 cmd=['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*[str(ROOT/p) for p in SOURCES],'-o',str(exe)]
 start=time.perf_counter();r=subprocess.run(cmd,cwd=out,capture_output=True,text=True)
 if r.returncode:raise RuntimeError(r.stderr)
 compile_s=time.perf_counter()-start
 soils=[(.0135,1.455,.365,4.75),(.00537650770625,1.387611088765,.5,361.0832315241)]
 cases=[(*p,h,-275000.,d) for p in soils for h in (-100.,-1408.,-30000.,-150000.) for d in (.125,.5,2.)]
 manufactured=[]
 for p in soils:
  for d in (.125,.5,2.):
   for q in (.0024,.24,2.4):
    lo=-275000.+d;hi=-.02
    for _ in range(60):
     mid=(lo+hi)/2
     if integral(p,mid,-275000.,q)<d:lo=mid
     else:hi=mid
    case=(*p,(lo+hi)/2,-275000.,d);cases.append(case);manufactured.append((len(cases)-1,q))
 cases += [(*soils[0],-275000.+d,-275000.,d) for d in (.125,.5,2.)]
 cases += [(*soils[0],-.005,-275000.,.5)]
 text='\n'.join(' '.join(map(str,c)) for c in cases)+'\n'
 start=time.perf_counter();r=subprocess.run([str(exe)],input=text,cwd=out,text=True,capture_output=True)
 if r.returncode:raise RuntimeError(r.stdout+r.stderr)
 native_s=time.perf_counter()-start
 parsed=[line.split() for line in r.stdout.splitlines()]
 assert len(parsed)==len(cases)
 maxrel=0.;maxmanufactured=0.
 for i,(c,row) in enumerate(zip(cases,parsed)):
  if i==len(cases)-1:assert row[0]=='F';continue
  assert row[0]=='T',(i,c,row)
  q,tangent,resid=map(float,row[1:]);expected=oracle(c[:4],*c[4:])
  error=abs(q-expected)/max(1e-14,abs(expected));maxrel=max(maxrel,error)
  assert error<2e-6,(i,c,q,expected,error)
  assert abs(resid)<1e-8 and q>=0 and tangent>=0
 for i,q in manufactured:
  err=abs(float(parsed[i][1])-q)/q;maxmanufactured=max(maxmanufactured,err);assert err<2e-6
 receipt=dict(qualification='EXPERIMENTAL_NOT_QUALIFIED',status='PASS',optimization=opt,cases=len(cases),
  manufactured_cases=len(manufactured),max_relative_oracle_error=maxrel,max_manufactured_relative_error=maxmanufactured,
  compile_s=compile_s,native_s=native_s,command=cmd,
  source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in SOURCES})
 (out/'darcian-result.json').write_text(json.dumps(receipt,indent=2)+'\n')
 (out/'native-output.txt').write_text(r.stdout)
 print(json.dumps(receipt,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
