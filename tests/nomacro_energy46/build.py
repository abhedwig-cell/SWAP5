"""Reuse actual E32/E15/E45 products; compile only a new typed caller and link."""
import argparse,hashlib,json,pathlib,subprocess,sys,shutil
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy46.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def build(previous,output,opt):
 scope=check();bm=json.loads((previous/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());assert pin==bm['compiler_sha256'] and bm['optimization']==opt
 output.mkdir(exist_ok=False);reused={};objects={}
 for p in previous.glob('*.mod'):shutil.copyfile(p,output/p.name)
 for i in range(6):
  n=str(i)+'.o';b=(previous/n).read_bytes();assert H(b)==bm['objects'][n];r=bm['reused_objects'].get(n)
  if r is None:
   assert i in [4,5];r=dict(original_actual_compilation_source=bm['actual_source'],unit=['src/process/mod_bare_surface_energy15.f90','src/process/mod_bare_atmosphere_soil45.f90'][i-4],original_actual_invocation=bm['invocations'][i-4])
  actor=r['original_actual_compilation_source'];unit=r['unit'];assert git('cat-file','blob',actor+':'+unit)==git('cat-file','blob','HEAD:'+unit)
  (output/n).write_bytes(b);objects[n]=output/n;reused[n]=dict(sha256=H(b),original_actual_compilation_source=actor,unit=unit,original_compilation_metadata=r,actual_predecessor_BUILD_sha256=H((previous/'BUILD.json').read_bytes()))
 flags=bm['flags'];calls=[];source='tests/nomacro_energy46/driver.f90';record=dict(actual_source=git('rev-parse','HEAD').decode().strip(),scope=scope,compiler_sha256=pin,optimization=opt,flags=flags,reused_objects=reused,retained_module_type_interface=bm['retained_module_type_interface'],original_E45_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),sources={source:H((ROOT/source).read_bytes())},old_numeric_units_compiled=False,old_original_periods_executed=0,new_public_runtime_not_inferred=True)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(record,indent=2)+'\n')
 def invoke(argv,label):
  p=subprocess.run(list(map(str,argv)),cwd=output,capture_output=True,timeout=60);calls.append(dict(argv=list(map(str,argv)),returncode=p.returncode));(output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr);(output/'INVOCATIONS.json').write_text(json.dumps(calls,indent=2)+'\n');assert p.returncode==0,(label,p.stderr.decode(errors='replace'))
 invoke([compiler,*flags,'-I'+str(output),'-J'+str(output),'-c',ROOT/source,'-o',output/'6.o'],'6');objects['6.o']=output/'6.o';exe=output/('thermal46.exe' if sys.platform=='win32' else 'thermal46');invoke([compiler,*flags,*[objects[str(i)+'.o'] for i in range(7)],'-o',exe],'link')
 record.update(status='NEW_34_NODE_RETAINED_WATER_THERMAL_CALLER_LINKED_NOT_QUALIFIED',objects={n:H(p.read_bytes()) for n,p in objects.items()},compiler_executions=len(calls),invocations=calls,executable_sha256=H(exe.read_bytes()));assert len(calls)==2
 (output/'BUILD.json').write_text(json.dumps(record,indent=2)+'\n');print({k:record[k] for k in ['status','actual_source','compiler_executions']});return record
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.output,a.opt)
