"""Recompile one changed explicit runtime; preserve actual unchanged compiler units."""
import argparse,hashlib,json,pathlib,subprocess,shutil,sys,copy
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
def rebuild(previous,provider,case,emission,output):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 old=json.loads((previous/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==old['compiler_sha256'] and old['optimization']=='O0'
 assert len(old['objects'])==93 and len(old['commands'])==7
 for source,sha in old['sources'].items():
  b=subprocess.check_output(['git','cat-file','blob',old['actual_source']+':'+source],cwd=ROOT);assert sha in [H(b),H(b.replace(b'\n',b'\r\n'))]
  if source.endswith('.f90') and source!='app/soil_energy43/runtime.f90':assert N((ROOT/source).read_bytes())==b
 e=json.loads((emission/'EMITTED43.json').read_bytes());assert e['generated_closure']==old['generated_normalized_closure'];assert e['input_inventory']==dict(inputs.inventory(case))
 output.mkdir(exist_ok=False)
 for p in previous.glob('*.mod'):shutil.copyfile(p,output/p.name)
 for name,sha in old['generated'].items():assert H((previous/name).read_bytes())==sha;shutil.copyfile(previous/name,output/name)
 objects={};reused={}
 for name,sha in old['objects'].items():
  assert H((previous/name).read_bytes())==sha
  if name=='runtime.o':continue
  q=output/name;shutil.copyfile(previous/name,q);objects[name]=q
  reused[name]=dict(sha256=sha,actual_predecessor_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),actual_predecessor_compilation_source=old['actual_source'],original_object=name,original_retained_metadata=old['reused_objects'].get(name))
 assert len(objects)==92
 flags=old['new_owner_flags'];inc=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)];commands=[]
 meta=copy.deepcopy(old);meta.update(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),status='BEFORE_REBUILD_EXACT_PROSPECTIVE_RADIATION_CONSTANTS',reused_objects=reused,input_inventory=dict(inputs.inventory(case)),actual_predecessor_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),actual_predecessor_source=old['actual_source'],invalid_predecessor_model_qualified=False,sources={p:H((ROOT/p).read_bytes()) for p in [*old['sources'],'tests/nomacro_energy43/rebuild_runtime.py']},production_model_executions=0)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n')
 def run(cmd,label):
  commands.append(list(map(str,cmd)));q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);(output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');assert q.returncode==0,(label,q.returncode,q.stderr.decode(errors='replace'))
 run([str(compiler),*flags,*inc,'-c',str(ROOT/'app/soil_energy43/runtime.f90'),'-o',str(output/'runtime.o')],'runtime');objects['runtime.o']=output/'runtime.o'
 exe=host.executable(output,'energy43-donor');run([str(compiler),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',str(exe),*map(str,objects.values()),str(provider/'build/ttutil-obj/libttutil.a')],'link')
 for name in [host.executable(previous,'day_kernel').name,'restart_publish.dll' if sys.platform=='win32' else 'restart_publish.so']:shutil.copyfile(previous/name,output/name)
 shutil.copytree(case,output/'producer-case');meta.update(status='EXACT_PROSPECTIVE_RADIATION_ONE_RUNTIME_RELINK_NOT_MODEL_QUALIFIED',objects={name:H(p.read_bytes()) for name,p in objects.items()},donor_sha256=H(exe.read_bytes()),compiler_executions=2,commands=commands,retained_compiler_products=92,new_compiled_units=['app/soil_energy43/runtime.f90'])
 (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k] for k in ['status','actual_source','retained_compiler_products','compiler_executions']})
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','provider','case','emission','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();rebuild(a.previous,a.provider,a.case,a.emission,a.output)
