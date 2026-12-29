"""Compile TEST instrumentation/caller only; all original numerical objects retained."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def build(previous,provider,emitted,output,opt):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 meta=json.loads((previous/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());assert pin==meta['compiler_sha256']
 source='app/soil_energy43/runtime.f90';original=subprocess.check_output(['git','cat-file','blob',meta['actual_source']+':'+source],cwd=ROOT)
 assert meta['sources'][source] in (H(original),H(original.replace(b'\n',b'\r\n'))) and (ROOT/source).read_bytes().replace(b'\r\n',b'\n')==original
 inverse=json.loads((emitted/'INSTRUMENTATION_INVERSE.json').read_bytes());assert inverse['original_sha256']==H(original) and inverse['exact_textual_inverse']
 instrumented=(emitted/'runtime-test44.f90').read_bytes();assert H(instrumented)==inverse['instrumented_sha256']
 for edit in reversed(inverse['edits']):
  a,b=edit['original'].encode(),edit['instrumented'].encode();assert instrumented.count(b)==1;instrumented=instrumented.replace(b,a,1)
 assert instrumented==original
 output.mkdir(exist_ok=False);objects={};reused={}
 for p in previous.glob('*.mod'):shutil.copyfile(p,output/p.name)
 for name,sha in meta['objects'].items():
  b=(previous/name).read_bytes();assert H(b)==sha
  if name in ['runtime.o','swap_main.o']:continue
  q=output/name;q.write_bytes(b);objects[name]=q;reused[name]=dict(sha256=sha,original_build_source=meta['actual_source'],original_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_numerical_compilation=meta['reused_objects'].get(name),original_path=str(previous/name))
 assert len(reused)==91
 for name in ['runtime-test44.f90','INSTRUMENTATION_INVERSE.json']:shutil.copyfile(emitted/name,output/name)
 shutil.copyfile(ROOT/'tests/nomacro_energy44/driver.f90',output/'driver.f90')
 actual=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();commands=[]
 record=dict(actual_source=actual,compiler_sha256=pin,optimization=opt,original_application_source=meta['actual_source'],original_application_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_application_optimization=meta['optimization'],retained_application_optimization=meta.get('retained_E30_optimization',meta['optimization']),explicit_TEST_instrumented_binary_not_original_release=True,exact_production_body_inverse=inverse,reused_objects=reused,old_model_periods_repeated=0,original_B1_numerical_recompiled=False,compiler_executions=0)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(record,indent=2)+'\n')
 def run(cmd,label):
  commands.append(list(map(str,cmd)));p=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr);(output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');assert p.returncode==0,(label,p.returncode,p.stderr.decode(errors='replace'))
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];inc=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)]
 for name,object_name in [('runtime-test44','runtime'),('driver','driver44')]:
  run([compiler,*flags,*inc,'-c',output/(name+'.f90'),'-o',output/(object_name+'.o')],object_name);objects[object_name+'.o']=output/(object_name+'.o')
 exe=output/('typed-rollback44.exe' if sys.platform=='win32' else 'typed-rollback44');run([compiler,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',exe,*objects.values(),provider/'build/ttutil-obj/libttutil.a'],'link')
 record.update(status='TEST_TYPED_CONTACT_ROLLBACK_BINARY_LINKED_NOT_QUALIFIED',objects={n:H(p.read_bytes()) for n,p in objects.items()},executable_sha256=H(exe.read_bytes()),compiler_executions=len(commands),commands=commands,flags=flags)
 assert len(commands)==3 and len(objects)==93
 (output/'BUILD.json').write_text(json.dumps(record,indent=2)+'\n');print({k:record[k] for k in ['status','actual_source','compiler_executions']});return record
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('previous','provider','emitted','output'):p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.provider,a.emitted,a.output,a.opt)
