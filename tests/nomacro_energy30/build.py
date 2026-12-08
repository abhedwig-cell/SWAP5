"""Compile affected atmospheric owner/callers; preserve exact prior unit identities."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from tests.nomacro_energy30 import render
from app.hybrid_water import daily_host as host
from app.hybrid_water import experimental_project as inputs
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
def build(previous,ancestor,provider,emission,case,output):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 old=json.loads((previous/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());assert pin==old['compiler_sha256'];opt=old['optimization']
 # Actual old method/physical source pins belong to their real producer. The
 # old build recipe can have newer portable plumbing; never assign that body
 # to the already compiled older local unit receipt.
 for p,sha in old['sources'].items():
  b=subprocess.check_output(['git','cat-file','blob',old['actual_source']+':'+p],cwd=ROOT)
  assert sha in (H(b),H(b.replace(b'\n',b'\r\n')))
  if p.endswith('.f90'):assert N((ROOT/p).read_bytes())==b
 emitted=json.loads((emission/'EMITTED.json').read_bytes());assert emitted['input_inventory']==dict(inputs.inventory(case))
 assert emitted['compiler_executions']==emitted['model_executions']==0
 output.mkdir(exist_ok=False)
 for folder in (ancestor,previous):
  for p in folder.glob('*.mod'):shutil.copyfile(p,output/p.name)
 reused={};objects={}
 for name,sha in old['objects'].items():
  p=next((p for p in (previous/name,ancestor/name,provider/'build/swap-obj'/name) if p.is_file() and H(p.read_bytes())==sha),None);assert p is not None,name
  if name=='original_temperature29.o':continue
  target=output/name;shutil.copyfile(p,target);assert H(target.read_bytes())==sha;objects[name]=target
  reused[name]=dict(sha256=sha,original_path=str(p),original_link_receipt_source=old['actual_source'])
 changes=[]
 for p in emission.glob('*.f90'):
  b=p.read_bytes();assert H(N(b))==emitted['generated_closure'][p.name]
  target=output/p.name;target.write_bytes(b);name=p.stem+'.o';oldname=name.replace('original_temperature30','original_temperature29')
  prior=next((candidate for root in (previous,ancestor) for n in (p.name,p.name.replace('30','29')) for candidate in [root/n] if candidate.is_file()),None)
  if prior is not None and N(prior.read_bytes())==N(b):assert oldname in old['objects']
  else:changes.append((p.name,oldname))
 assert {n for n,_ in changes}=={'macropore.f90','swap.f90','swap_main.f90','original_temperature30.f90'},changes
 for _,name in changes:
  objects.pop(name,None);reused.pop(name,None)
 objects.pop('runtime.o');reused.pop('runtime.o')
 runtime,proof=render.runtime((ROOT/'app/soil_energy29/runtime.f90').read_bytes());assert runtime==N((ROOT/'app/soil_energy30/runtime.f90').read_bytes())
 shutil.copytree(case,output/'producer-case')
 sources={p:H((ROOT/p).read_bytes()) for p in ['app/soil_energy30/runtime.f90','tests/nomacro_energy30/build.py','tests/nomacro_energy30/emit.py','tests/nomacro_energy30/render.py','tests/nomacro_energy30/application.py']}
 meta=dict(status='BEFORE_COMPILE_NEW_ATMOSPHERIC_PHASE_OWNER',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_sha256=pin,optimization=opt,sources=sources,input_inventory=dict(inputs.inventory(case)),generated={p.name:H(p.read_bytes()) for p in output.glob('*.f90')},generated_normalized_closure=emitted['generated_closure'],original_E29_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_E29_actual_compiled_source=old['actual_source'],original_E29_reused_objects=reused,restart_publisher=old['restart_publisher'],runtime_sources=old['runtime_sources'],generation_provider_path=str(provider.resolve()),generation_provider_prepared_sha256=H((provider/'PREPARED.json').read_bytes()),new_runtime_inverse=proof,old_qualified_periods_repeated=0,original_provider_recompiled=False,original_kernel_recompiled=False,whole_SWAP_energy_qualified=False)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');commands=[]
 def command(cmd,label):
  commands.append(list(map(str,cmd)));q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);(output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');assert q.returncode==0,(label,q.returncode,q.stderr.decode(errors='replace'))
 inc=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)]
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];donor=old['actual_donor_flags']
 command([str(compiler),*flags,*inc,'-c',str(ROOT/'app/soil_energy30/runtime.f90')],'runtime');objects['runtime.o']=output/'runtime.o'
 for name in ('macropore.f90','swap.f90','swap_main.f90','original_temperature30.f90'):
  command([str(compiler),*donor,*inc,'-c',str(output/name)],pathlib.Path(name).stem);objects[pathlib.Path(name).stem+'.o']=output/(pathlib.Path(name).stem+'.o')
 executable=host.executable(output,'energy30-donor')
 command([str(compiler),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',str(executable),*map(str,objects.values()),str(provider/'build/ttutil-obj/libttutil.a')],'link')
 kernel=host.executable(previous,'day_kernel');shutil.copy2(kernel,output/kernel.name)
 publisher=previous/('restart_publish.dll' if sys.platform=='win32' else 'restart_publish.so');shutil.copyfile(publisher,output/publisher.name)
 meta.update(status='NEW_ATMOSPHERIC_PHASE_OWNER_LINKED_NOT_MODEL_QUALIFIED',actual_donor_flags=donor,objects={n:H(p.read_bytes()) for n,p in objects.items()},donor_sha256=H(executable.read_bytes()),kernel_sha256=H(kernel.read_bytes()),compiler_executions=len(commands),production_model_executions=0,commands=commands)
 assert len(meta['objects'])==87
 (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps({k:meta[k] for k in ('status','actual_source','compiler_executions','production_model_executions')}));return meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('previous','ancestor','provider','emission','case','output'):p.add_argument('--'+k,type=pathlib.Path,required=True)
 a=p.parse_args();build(a.previous,a.ancestor,a.provider,a.emission,a.case,a.output)
