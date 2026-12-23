"""Link the current caller to the exact already compiled owner and complete codecs."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def build(previous,output,opt):
 scope=check();pm=json.loads((previous/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==pm['compiler_sha256'] and pm['optimization']==opt
 for s in pm['sources']:assert git('cat-file','blob',pm['actual_source']+':'+s)==git('cat-file','blob','HEAD:'+s)
 output.mkdir(exist_ok=False);mods={};objects=[]
 for p in previous.glob('*.mod'):
  b=p.read_bytes();(output/p.name).write_bytes(b);mods[p.name]=H(b)
 for name,pin in pm['objects'].items():
  b=(previous/name).read_bytes();assert H(b)==pin;target=output/name;target.write_bytes(b);objects.append(target)
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 source='tests/nomacro_energy50/owner_driver.f90';meta=dict(status='BEFORE_CURRENT_INTERNAL_OWNER_CALLER_COMPILE',actual_source=scope['actual_source'],source_scope=scope,compiler_sha256=pm['compiler_sha256'],optimization=opt,flags=flags,sources={source:H((ROOT/source).read_bytes()),**pm['sources']},original_owner_BUILD=pm,original_owner_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),retained_interfaces=mods,original_numeric_models_recompiled=False,compiler_executions=0,model_executions=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');calls=[]
 def run(argv,label):
  argv=list(map(str,argv));q=subprocess.run(argv,cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);calls.append(dict(argv=argv,returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)))
  meta.update(status='CURRENT_INTERNAL_OWNER_BUILD_PROGRESS'if q.returncode==0 else'CURRENT_INTERNAL_OWNER_CALLER_COMPILE_OR_LINK_REFUSAL',invocations=calls,compiler_executions=len(calls));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');assert q.returncode==0,q.stderr.decode(errors='replace')
 target=output/'owner_driver50.o';run([compiler,*flags,'-c',ROOT/source,'-o',target],'caller');objects.append(target);exe=output/('owner50.exe'if sys.platform=='win32'else'owner50');run([compiler,*flags,*objects,'-o',exe],'link')
 assert git('rev-parse','HEAD').decode().strip()==meta['actual_source'];meta.update(status='CURRENT_INTERNAL_OWNER_PROBE_LINKED_NOT_QUALIFIED',objects={p.name:H(p.read_bytes())for p in objects},executable_sha256=H(exe.read_bytes()));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k]for k in ['status','actual_source','compiler_executions','model_executions']})
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.output,a.opt)
