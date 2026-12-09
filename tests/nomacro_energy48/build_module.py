"""Compile only the new terminal-interface prototype; no linking or model call."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCE='src/process/mod_terminal_phase_surface48.f90'
def build(previous,output,opt):
 scope=check();meta=(previous/'BUILD.json').read_bytes();prior=json.loads(meta);compiler=pathlib.Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes());assert pin==prior['compiler_sha256'];assert prior['actual_source']=='10fc63a9dac53dea3285fc0f1e8bbf6c2fc6e6d7'
 # Primitive interfaces and all their numerical bodies are unchanged.
 primitives=['mod_linear_mixture_sensible_storage.f90','mod_phase_energy13.f90','mod_pure_water_phase31.f90','mod_open_water_phase33.f90','mod_soil_energy08.f90','mod_atmosphere_phase_soil39.f90']
 for n in primitives:p='src/process/'+n;assert git('cat-file','blob','HEAD:'+p)==git('cat-file','blob',prior['actual_source']+':'+p)
 output.mkdir(exist_ok=False);mods={}
 for n in ['mod_linear_mixture_sensible_storage.mod','mod_reference_linear_solver.mod','mod_soil_energy08.mod','mod_phase_energy13.mod','mod_pure_water_phase31.mod','mod_open_water_phase33.mod','mod_atmosphere_phase_soil39.mod']:
  b=(previous/n).read_bytes();(output/n).write_bytes(b);mods[n]=dict(sha256=H(b),bytes=len(b))
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 record=dict(status='BEFORE_NEW_PROTOTYPE_COMPILE',actual_source=scope['actual_source'],source_scope=scope,compiler_sha256=pin,optimization=opt,source=SOURCE,source_sha256=H((ROOT/SOURCE).read_bytes()),previous_actual_build_source=prior['actual_source'],previous_BUILD_sha256=H(meta),previous_optimization=prior['optimization'],retained_interface_images=mods,flags=flags,primitive_numerical_bodies_recompiled=False,original_B1_recompiled=False,model_calls=0,qualified=False,excluded_pair_actual_selections=0);(output/'BEFORE_COMPILE.json').write_text(json.dumps(record,indent=2)+'\n')
 argv=[str(compiler),*flags,'-c',str(ROOT/SOURCE),'-o',str(output/'terminal48.o')];q=subprocess.run(argv,cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60);(output/'compile.stdout').write_bytes(q.stdout);(output/'compile.stderr').write_bytes(q.stderr);record.update(compiler_calls=1,argv=argv,returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr),actual_post_compile_source=git('rev-parse','HEAD').decode().strip());assert record['actual_post_compile_source']==record['actual_source']
 if q.returncode==0:record.update(status='NEW_TERMINAL_INTERFACE_COMPILED_NOT_LINKED_OR_QUALIFIED',object_sha256=H((output/'terminal48.o').read_bytes()),module_sha256=H((output/'mod_terminal_phase_surface48.mod').read_bytes()))
 else:record.update(status='NEW_TERMINAL_INTERFACE_COMPILE_FAILURE_NO_QUALIFICATION')
 (output/'BUILD.json').write_text(json.dumps(record,indent=2)+'\n');print({k:record[k] for k in ['status','actual_source','compiler_calls','model_calls','returncode']});assert q.returncode==0,q.stderr.decode(errors='replace');return record
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.output,a.opt)
