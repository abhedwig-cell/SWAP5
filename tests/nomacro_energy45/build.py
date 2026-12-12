"""Four actual E32 compiler products; literal E15 + new E45 + new driver only."""
import argparse,hashlib,json,pathlib,subprocess,sys,shutil
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy45.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def build(closed,interface,output,opt):
 scope=check();bm=json.loads((closed/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());im=json.loads((interface/'BUILD.json').read_bytes());assert pin==bm['compiler_sha256']==im['compiler_sha256'];assert bm['optimization']==opt
 assert len(bm['invocations'])==9 and all(c['returncode']==0 for c in bm['invocations'])
 output.mkdir(exist_ok=False);reused={};objects={}
 for p in closed.glob('*.mod'):shutil.copyfile(p,output/p.name)
 for i,u in enumerate(list(bm['sources'])[:4]):
  inv=bm['invocations'][i]['argv'];assert '-c' in inv and '-'+opt in inv and inv[inv.index('-c')+1].replace('\\','/').endswith(u)
  b=git('cat-file','blob',bm['actual_source']+':'+u);assert b==git('cat-file','blob','HEAD:'+u)
  name=str(i)+'.o';b=(closed/name).read_bytes();assert H(b)==bm['objects'][name];(output/name).write_bytes(b);objects[name]=output/name
  reused[name]=dict(sha256=H(b),original_actual_compilation_source=bm['actual_source'],unit=u,original_actual_invocation=bm['invocations'][i],original_BUILD_sha256=H((closed/'BUILD.json').read_bytes()),flags=bm['flags'])
 # Only a compiler module TYPE interface is imported; no old atmosphere runtime is linked.
 name='mod_atmosphere_phase_soil39.mod';b=(interface/name).read_bytes();(output/name).write_bytes(b)
 if (interface/'TYPE_INTERFACE.json').exists():
  interface_record=json.loads((interface/'TYPE_INTERFACE.json').read_bytes());assert interface_record['module_sha256']==H(b) and interface_record['compiler_sha256']==pin and interface_record['optimization']==opt
  assert interface_record['original_BUILD_sha256']==H((interface/'BUILD.json').read_bytes()) and interface_record['original_actual_compilation_source']==im['actual_source']
  assert git('cat-file','blob',im['actual_source']+':src/process/mod_atmosphere_phase_soil39.f90')==git('cat-file','blob','HEAD:src/process/mod_atmosphere_phase_soil39.f90')
 else:
  origin=im['reused_objects']['atmosphere39.o'];assert git('cat-file','blob','8792c519c3ba5009569600d0f2c6e4135909d4a1:src/process/mod_atmosphere_phase_soil39.f90')==git('cat-file','blob','HEAD:src/process/mod_atmosphere_phase_soil39.f90')
  interface_record=dict(sha256=H(b),actual_B43_BUILD_sha256=H((interface/'BUILD.json').read_bytes()),original_transitive_compilation_records=origin,actual_local_atmosphere39_compilation_source='8792c519c3ba5009569600d0f2c6e4135909d4a1',type_interface_only=True,old_atmosphere39_runtime_linked=False)
 sources=['src/process/mod_bare_surface_energy15.f90','src/process/mod_bare_atmosphere_soil45.f90','tests/nomacro_energy45/driver.f90'];flags=bm['flags'];calls=[]
 record=dict(actual_source=git('rev-parse','HEAD').decode().strip(),scope=scope,compiler_sha256=pin,compiler_version=subprocess.check_output([compiler,'--version']).decode().splitlines()[0],optimization=opt,flags=flags,sources={u:H((ROOT/u).read_bytes()) for u in sources},reused_objects=reused,retained_module_type_interface=interface_record,old_E15_body_compiled_literal_once=True,literal_E15_unit_language_mode="GNU_EXTENSION_AS_EXISTING_E15_RECIPE",new_E45_and_driver_language_mode="STRICT_F2008",old_B1_numerical_units_compiled=False,old_model_periods_repeated=0)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(record,indent=2)+'\n')
 def invoke(argv,label):
  p=subprocess.run(list(map(str,argv)),cwd=output,capture_output=True,timeout=60);calls.append(dict(argv=list(map(str,argv)),returncode=p.returncode));(output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr);(output/'INVOCATIONS.json').write_text(json.dumps(calls,indent=2)+'\n');assert p.returncode==0,(label,p.stderr.decode(errors='replace'))
 for i,u in enumerate(sources,4):
  name=str(i)+'.o';unit_flags=[('-std=gnu' if f=='-std=f2008' else f) for f in flags] if i==4 else flags;invoke([compiler,*unit_flags,'-J'+str(output),'-I'+str(output),'-c',ROOT/u,'-o',output/name],str(i));objects[name]=output/name
 exe=output/('bare45.exe' if sys.platform=='win32' else 'bare45');invoke([compiler,*flags,*objects.values(),'-o',exe],'link');assert len(calls)==4 and len(objects)==7
 record.update(status='NEW_PURE_BARE_EXPLICIT_OPTICS_LINKED_NOT_QUALIFIED',objects={n:H(p.read_bytes()) for n,p in objects.items()},executable_sha256=H(exe.read_bytes()),compiler_executions=len(calls),invocations=calls)
 (output/'BUILD.json').write_text(json.dumps(record,indent=2)+'\n');print({k:record[k] for k in ['status','actual_source','compiler_executions']});return record
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['closed','interface','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.closed,a.interface,a.output,a.opt)
