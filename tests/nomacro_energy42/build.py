"""Nine actual existing products; compile only new open-radiative module and caller."""
import argparse,hashlib,json,pathlib,subprocess,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def g(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def build(previous,closed,output,opt):
 assert not g('status','--porcelain=v1','--untracked-files=all')
 bm=json.loads((previous/'BUILD.json').read_bytes());cm=json.loads((closed/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes())
 assert pin==bm['compiler_sha256']==cm['compiler_sha256'] and cm['optimization']==opt
 assert len(cm['invocations'])==9 and all(v['returncode']==0 for v in cm['invocations'])
 output.mkdir(exist_ok=False)
 for p in previous.glob('*.mod'):shutil.copyfile(p,output/p.name)
 for n in ['mod_soil_energy08.mod','mod_phase_energy13.mod','mod_pure_water_phase31.mod']:
  assert (closed/n).read_bytes()==(previous/n).read_bytes()
 objects={};reused={}
 for i,(source,sha) in enumerate(list(cm['sources'].items())[:6]):
  b=g('cat-file','blob',cm['actual_source']+':'+source);assert sha in (H(b),H(b.replace(b'\n',b'\r\n'))) and (ROOT/source).read_bytes().replace(b'\r\n',b'\n')==b
  invocation=cm['invocations'][i]['argv'];assert '-c' in invocation and '-'+opt in invocation and invocation[invocation.index('-c')+1].replace('\\','/').endswith(source)
  name=str(i)+'.o';b=(closed/name).read_bytes();assert H(b)==cm['objects'][name];p=output/name;p.write_bytes(b);objects[name]=p
  reused[name]=dict(sha256=H(b),selected_actual_compilation_source=cm['actual_source'],selected_unit_source=source,actual_flags=cm['flags'],actual_BUILD_sha256=H((closed/'BUILD.json').read_bytes()),selected_original_object=name)
 for name,source in [('open_water33.o','src/process/mod_open_water_phase33.f90'),('atmosphere39.o','src/process/mod_atmosphere_phase_soil39.f90'),('observer.o','tests/nomacro_energy40/observer.f90')]:
  b=(previous/name).read_bytes();assert H(b)==bm['objects'][name]
  origin=bm['actual_source'] if name=='observer.o' else bm['reused_objects'][name]['original_actual_compiled_source']
  assert (ROOT/source).read_bytes().replace(b'\r\n',b'\n')==g('cat-file','blob',origin+':'+source)
  p=output/name;p.write_bytes(b);objects[name]=p
  reused[name]=dict(sha256=H(b),selected_actual_compilation_source=origin,selected_unit_source=source,actual_flags=bm['new_owner_flags'] if name=='observer.o' else bm['reused_objects'][name]['original_flags'],actual_B40_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),selected_original_object=name)
 flags=cm['flags'];sources=['src/process/mod_open_atmosphere_phase_soil42.f90','tests/nomacro_energy42/driver.f90'];commands=[]
 record=dict(actual_source=g('rev-parse','HEAD').decode().strip(),compiler_sha256=pin,optimization=opt,flags=flags,sources={n:H((ROOT/n).read_bytes()) for n in sources},reused_objects=reused,all_retained_products_match_requested_optimization=all('-'+opt in q['actual_flags'] for q in reused.values()),retained_product_optimizations=sorted(set(next(f for f in q['actual_flags'] if f in ['-O0','-O2']) for q in reused.values())),old_numerical_units_compiled=False,original_B1_units_compiled=False,old_model_periods_repeated=0)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(record,indent=2)+'\n')
 def command(args,label):
  commands.append(list(map(str,args)));q=subprocess.run(args,cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);(output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');assert q.returncode==0,(label,q.returncode,q.stderr.decode(errors='replace'))
 for i,source in enumerate(sources,9):
  target=output/(str(i)+'.o');command([compiler,*flags,'-J'+str(output),'-I'+str(output),'-c',ROOT/source,'-o',target],str(i));objects[target.name]=target
 exe=output/('atmosphere42.exe' if sys.platform=='win32' else 'atmosphere42');command([compiler,*flags,*objects.values(),'-o',exe],'link')
 record.update(status='NEW_OPEN_RADIATIVE_PHASE_SOIL_LINKED_NOT_QUALIFIED',objects={n:H(p.read_bytes()) for n,p in objects.items()},executable_sha256=H(exe.read_bytes()),compiler_executions=len(commands),commands=commands);assert len(commands)==3 and len(objects)==11
 (output/'BUILD.json').write_text(json.dumps(record,indent=2)+'\n');print({k:record[k] for k in ['status','actual_source','compiler_executions']});return record
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','closed','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.closed,a.output,a.opt)
