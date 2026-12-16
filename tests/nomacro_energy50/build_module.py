"""Compile only the new internal receiver against retained unchanged interfaces."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest();SOURCE='src/process/mod_persistent_phase_soil50.f90'
def build(previous,output,opt):
 scope=check();prior=json.loads((previous/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes());assert prior['compiler_sha256']==pin and prior['optimization']==opt
 units=['src/process/'+s for s in ['mod_linear_mixture_sensible_storage.f90','mod_phase_energy13.f90','mod_pure_water_phase31.f90','mod_open_water_phase33.f90','mod_soil_energy08.f90','mod_atmosphere_phase_soil39.f90']]+['src/solver/mod_reference_linear_solver.f90']
 for unit in units:assert git('cat-file','blob','HEAD:'+unit)==git('cat-file','blob',prior['actual_source']+':'+unit)
 output.mkdir(exist_ok=False);mods={}
 for name in ['mod_linear_mixture_sensible_storage.mod','mod_reference_linear_solver.mod','mod_soil_energy08.mod','mod_phase_energy13.mod','mod_pure_water_phase31.mod','mod_open_water_phase33.mod','mod_atmosphere_phase_soil39.mod']:
  b=(previous/name).read_bytes();assert H(b)==prior['retained_interfaces'][name];(output/name).write_bytes(b);mods[name]=dict(bytes=len(b),sha256=H(b))
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 meta=dict(status='BEFORE_NEW_INTERNAL_RECEIVER_MODULE_COMPILE',actual_source=scope['actual_source'],source_scope=scope,compiler_sha256=pin,optimization=opt,source=SOURCE,source_sha256=H((ROOT/SOURCE).read_bytes()),flags=flags,original_retained_interface_container_source=prior['actual_source'],original_retained_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),retained_interfaces=mods,original_numerical_bodies_recompiled=False,compiler_executions=0,model_executions=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');argv=[str(compiler),*flags,'-c',str(ROOT/SOURCE),'-o',str(output/'persistent50.o')];q=subprocess.run(argv,cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60);(output/'compile.stdout').write_bytes(q.stdout);(output/'compile.stderr').write_bytes(q.stderr);meta.update(compiler_executions=1,argv=argv,returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr),status='INTERNAL_RECEIVER_MODULE_COMPILED_NOT_LINKED_OR_QUALIFIED'if q.returncode==0 else'INTERNAL_RECEIVER_MODULE_COMPILE_REFUSAL_NO_QUALIFICATION')
 if q.returncode==0:meta.update(object_sha256=H((output/'persistent50.o').read_bytes()),module_sha256=H((output/'mod_persistent_phase_soil50.mod').read_bytes()))
 assert git('rev-parse','HEAD').decode().strip()==meta['actual_source'];(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k]for k in ['status','actual_source','compiler_executions','model_executions','returncode']});assert q.returncode==0,q.stderr.decode(errors='replace');return meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.output,a.opt)
