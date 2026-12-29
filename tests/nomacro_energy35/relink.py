"""Only changed runtime only; all actual other compiled products retained."""
import argparse,hashlib,json,pathlib,re,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
def relink(previous,emission,case,provider,output):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 old=json.loads((previous/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==old['compiler_sha256']
 emitted=json.loads((emission/'EMITTED35.json').read_bytes());assert emitted['input_inventory']==old['input_inventory']==dict(inputs.inventory(case))
 before=subprocess.check_output(['git','cat-file','blob',old['actual_source']+':app/soil_energy35/runtime.f90'],cwd=ROOT).decode();after=N((ROOT/'app/soil_energy35/runtime.f90').read_bytes()).decode()
 # The four retained callers import only the unchanged existing interfaces.
 # Check their complete owner bodies, plus the old snow35 call signature.
 for name in ['seed35','native35','precheck_native35','step35','finish35','contact35','top_donor35']:
  pattern=r'(?ms)^ (?:subroutine|real\(real64\) function) '+name+r'\(.*?^ end (?:subroutine|function)\n'
  a=re.findall(pattern,before);b=re.findall(pattern,after);assert len(a)==len(b)==1 and a==b,name
 assert re.search(r'(?m)^ subroutine snow35\(.*$',before)[0]==re.search(r'(?m)^ subroutine snow35\(.*$',after)[0]
 output.mkdir(exist_ok=False);objects={};reused=dict(old['reused_objects']);changed={'runtime.o'}
 for p in previous.glob('*.mod'):shutil.copyfile(p,output/p.name)
 for name,sha in old['objects'].items():
  p=previous/name;assert H(p.read_bytes())==sha
  if name in changed:continue
  target=output/name;shutil.copyfile(p,target);objects[name]=target
  if name not in reused:reused[name]=dict(sha256=sha,original_path=str(p),original_actual_compiled_source=old['actual_source'],original_unit_source='tests/nomacro_energy35/observer.f90' if name=='observer.o' else name.removesuffix('.o')+'.f90',unchanged_existing_owner_body_and_interface=True)
 for p in emission.glob('*.f90'):
  assert H(N(p.read_bytes()))==emitted['generated_closure'][p.name]
  assert N(p.read_bytes())==N((previous/p.name).read_bytes()),p.name
  shutil.copyfile(p,output/p.name)
 shutil.copytree(case,output/'producer-case');meta=dict(old);meta.update(status='BEFORE_RELINK_EXPLICIT_DAILY_ET_OWNERSHIP_CORRECTION',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),sources={p:H((ROOT/p).read_bytes()) for p in old['sources']},generated={p.name:H(p.read_bytes()) for p in output.glob('*.f90')},generated_normalized_closure=emitted['generated_closure'],reused_objects=reused,previous_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),previous_actual_source=old['actual_source'],relink_method_sha256=H(pathlib.Path(__file__).read_bytes()))
 for name in changed:reused.pop(name,None)
 meta['sources']['tests/nomacro_energy35/relink.py']=H(pathlib.Path(__file__).read_bytes())
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2));calls=[]
 def command(cmd,label):
  q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);calls.append(list(map(str,cmd)));(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);(output/'COMMANDS.json').write_text(json.dumps(calls,indent=2));assert q.returncode==0,(label,q.stderr.decode(errors='replace'))
 inc=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)]
 command([str(compiler),*old['new_owner_flags'],*inc,'-c',str(ROOT/'app/soil_energy35/runtime.f90'),'-o',str(output/'runtime.o')],'runtime');objects['runtime.o']=output/'runtime.o'
 exe=host.executable(output,'energy35-donor');command([str(compiler),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',str(exe),*map(str,objects.values()),str(provider/'build/ttutil-obj/libttutil.a')],'link')
 kernel=host.executable(previous,'day_kernel');shutil.copy2(kernel,output/kernel.name);publisher=previous/('restart_publish.dll' if sys.platform=='win32' else 'restart_publish.so');shutil.copyfile(publisher,output/publisher.name)
 meta.update(status='RELINKED_DAILY_ET_OWNERSHIP_CORRECTION_NOT_MODEL_QUALIFIED',objects={n:H(p.read_bytes()) for n,p in objects.items()},donor_sha256=H(exe.read_bytes()),compiler_executions=len(calls),production_model_executions=0,commands=calls)
 assert len(meta['objects'])==90 and len(calls)==2
 (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k] for k in ['status','actual_source','compiler_executions']})
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','emission','case','provider','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();relink(a.previous,a.emission,a.case,a.provider,a.output)
