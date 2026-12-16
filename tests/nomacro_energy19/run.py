"""Read actual leaf production amounts at 100 decimal digits; no model periods."""
import argparse,hashlib,json,shutil,subprocess,time
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
SOURCES=['src/process/mod_dry_canopy_energy19.f90']
def observe(body):
 lines=iter(body.decode().splitlines());reports=[]
 with localcontext() as ctx:
  ctx.prec=100;ex=D.from_float;cl=ex(4.18);cv=ex(1.819)
  for k in range(1,21):
   header=next(lines).split();assert header[:2]==['LEAF',str(k)]
   q,h,ta,e,lo,hi=map(float,next(lines).split());amounts=next(lines)
   out=list(map(float,next(lines).split()));produced=header[3]=='T';assert produced==(k<=5)
   if produced:
    x1,x2,o1,o2,t1,t2=map(float,amounts.split());t,root,air,vapor,mass,residual=out
    dm=ex(x1)+ex(x2)-ex(e);re=cl*(ex(x1)*ex(t1)+ex(x2)*ex(t2))
    ae=ex(h)*(ex(ta)-ex(t));ve=ex(e)*(D(2501)+cv*ex(t));de=ex(q)+ae+re-ve
    assert 0<=x1<=o1 and 0<=x2<=o2 and lo<=t<=hi
    assert abs(dm)<=min(D('1e-10'),D(128)*D(2)**-52*(ex(e)+ex(x1)+ex(x2)))
    assert abs(de)<=D('1e-9')
    for actual,expected in [(root,re),(air,ae),(vapor,ve),(mass,dm),(residual,de)]:assert abs(ex(actual)-expected)<=D(128)*D(2)**-52*max(D(1),abs(expected))
    reports.append(dict(case=k,produced=True,energy_residual=str(de),mass_residual=str(dm),leaf_temperature=t,root_energy=str(re)))
   else:
    assert int(header[2])!=0 and out==[0.]*6;reports.append(dict(case=k,produced=False,status=int(header[2])))
  assert next(lines,None) is None
 assert reports[1]['leaf_temperature']>reports[0]['leaf_temperature'],'actual changed donor must affect leaf heat'
 return reports
def run(output,opt):
 output.mkdir(exist_ok=False);start=time.monotonic();compiler=Path(shutil.which('gfortran'));flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
 for path in [*[ROOT/p for p in SOURCES],ROOT/'tests/nomacro_energy19/driver.f90']:
  options=flags if path.name!='driver.f90' else ['-O0',*flags[1:]]
  cmd=[str(compiler),*options,'-I',str(output),'-J',str(output),'-c',str(path)];commands.append(cmd)
  q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=30);(output/(path.stem+'.compile.stdout')).write_bytes(q.stdout);(output/(path.stem+'.compile.stderr')).write_bytes(q.stderr);assert q.returncode==0,q.stderr
 binary=output/'driver.exe';cmd=[str(compiler),*flags,*map(str,sorted(output.glob('*.o'))),'-o',str(binary)];commands.append(cmd)
 q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=30);(output/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
 q=subprocess.run([str(binary)],cwd=output,capture_output=True,timeout=15);(output/'run.stdout').write_bytes(q.stdout);(output/'run.stderr').write_bytes(q.stderr);assert q.returncode==0,(q.stdout,q.stderr)
 reports=observe(q.stdout);result=dict(status='ACTUAL_DRY_MASSLESS_LEAF_CALORIC_COMPONENT_PASS_PORTABLE_AND_ADMISSION_PENDING',actual_source=source,optimization=opt,compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],sources={p:H((ROOT/p).read_bytes()) for p in SOURCES},commands=commands,observations=reports,positive_controls=5,refusal_controls=15,full_input_result_retry_controls=20,compiled_production_units=1,model_periods_executed=0,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('commands','observations','sources')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
