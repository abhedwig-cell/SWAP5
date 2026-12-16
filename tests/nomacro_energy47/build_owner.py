"""Compile only new typed owner/probe; retain six actual numerical products."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy47.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def build(previous,output,opt):
 scope=check();bm=json.loads((previous/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());assert pin==bm['compiler_sha256'];output.mkdir(exist_ok=False);objects=[];reused={}
 for p in previous.glob('*.mod'):shutil.copyfile(p,output/p.name)
 for i in range(5):
  n=str(i)+'.o';b=(previous/n).read_bytes();assert H(b)==bm['objects'][n];r=bm['reused_objects'].get(n)
  if r is None:
   assert i==4;r=dict(original_actual_compilation_source=bm['actual_source'],unit='src/process/mod_bare_surface_energy15.f90',original_actual_invocation=bm['invocations'][0],original_BUILD_sha256=H((previous/'BUILD.json').read_bytes()))
  assert git('cat-file','blob',r['original_actual_compilation_source']+':'+r['unit'])==git('cat-file','blob','HEAD:'+r['unit']);(output/n).write_bytes(b);objects.append(output/n);reused[n]=dict(sha256=H(b),original_metadata=r)
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all','-fno-fast-math','-ffpe-trap=zero,overflow'];calls=[];record=dict(status='BEFORE_TYPED_OWNER_AND_PROBE_COMPILE',actual_source=scope['actual_source'],owner_actual_compilation_source=scope['actual_source'],probe_actual_compilation_source=scope['actual_source'],compiler_sha256=pin,owner_optimization=opt,numeric_baseline_optimization=bm['optimization'],whole_old_numeric_closure_O2_not_inferred=opt!=bm['optimization'],retained_numeric_products=reused,retained_E46_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),flags=flags,sources={n:H((ROOT/n).read_bytes()) for n in ['app/soil_energy47/owner.f90','tests/nomacro_energy47/owner_probe.f90','tests/nomacro_energy47/owner_probe_io.inc']},old_numerical_bodies_recompiled=False,changed_E45_interface_recompiled=True,optimization=opt,reused_objects={n:v['original_metadata'] for n,v in reused.items()},model_executions=0)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(record,indent=2)+'\n')
 def run(cmd,label):
  cmd=list(map(str,cmd));p=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);calls.append(dict(argv=cmd,returncode=p.returncode));(output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr);(output/'INVOCATIONS.json').write_text(json.dumps(calls,indent=2)+'\n');assert p.returncode==0,(label,p.stderr.decode(errors='replace'))
 inc=['-I'+str(output),'-I'+str(ROOT/'tests/nomacro_energy47'),'-J'+str(output)]
 for source,name in [('src/process/mod_bare_atmosphere_soil45.f90','5.o'),('app/soil_energy47/owner.f90','owner47.o'),('tests/nomacro_energy47/owner_probe.f90','owner_probe47.o')]:run([compiler,*flags,*inc,'-c',ROOT/source,'-o',output/name],name);objects.append(output/name)
 exe=output/('owner_probe47.exe' if sys.platform=='win32' else 'owner_probe47');run([compiler,*flags,*objects,'-o',exe],'link');record.update(status='TYPED_OWNER_AND_PROBE_LINKED_NOT_QUALIFIED',objects={p.name:H(p.read_bytes()) for p in objects},executable_sha256=H(exe.read_bytes()),compiler_executions=len(calls),invocations=calls);record['reused_objects']['5.o']=dict(original_actual_compilation_source=scope['actual_source'],unit='src/process/mod_bare_atmosphere_soil45.f90',compiler_sha256=pin,flags=flags);assert len(calls)==4;(output/'BUILD.json').write_text(json.dumps(record,indent=2)+'\n');print({k:record[k] for k in ['status','actual_source','owner_optimization','numeric_baseline_optimization','compiler_executions']});return record
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous.resolve(),a.output.resolve(),a.opt)
