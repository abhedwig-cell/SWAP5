"""Compile literal existing E08 and bind four actual original94 component inputs."""
import argparse,hashlib,json,os,shutil,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def build(original,out,opt):
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=R);assert out.is_dir() and not any(out.iterdir())
 old=json.loads((original/'BUILD94.json').read_bytes());assert old['actual_source']=='d11cc1298e1dc827cdc09b6e2618dca89331186c' and old['actual_original_thermal_steps']==4
 sources=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','tests/nomacro_science94/compare_e08_closed94.f90'];units={s:subprocess.check_output(['git','show',head+':'+s],cwd=R) for s in sources}
 for src in sources[:3]:assert units[src]==subprocess.check_output(['git','show','20ceb67b57c3a37603d55e86490bfce40c3b9fd2:'+src],cwd=R)
 inputs=out/'actual-original-inputs';inputs.mkdir();bindings={}
 for name,row in old['raw_results'].items():
  raw=(original/'results'/name).read_bytes();assert H(raw)==row['sha256'] and len(raw)==row['bytes'];(inputs/name).write_bytes(raw);bindings[name]=dict(row)
 for src,raw in units.items():(out/Path(src).name).write_bytes(raw)
 compiler=Path(shutil.which('gfortran'));flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
 recipe=dict(stage='PROSPECTIVE_LITERAL_E08_BINDING_TO_ACTUAL_ORIGINAL94_CASES',actual_source=head,original_model_source=old['actual_source'],original_build_sha256=H((original/'BUILD94.json').read_bytes()),actual_original_inputs=bindings,source_sha256={s:H(raw) for s,raw in units.items()},all_three_E08_physical_sources_literal_to_qualified92=True,compiler=str(compiler),compiler_sha256=H(compiler.read_bytes()),flags=flags,actual_compiles=0,actual_links=0,actual_model_processes=0,actual_E08_trials=0,original_thermal_steps_reexecuted=0,original_hydraulic_solves=0,original_project_periods=0,excluded_pair_actual_selections=0,commands=commands)
 (out/'PROSPECTIVE_BUILD_E08_94.json').write_text(json.dumps(recipe,indent=2)+'\n')
 for src in sources:
  name=Path(src).name;cmd=[str(compiler),*flags,'-c',name];commands.append(cmd);q=subprocess.run(cmd,cwd=out,capture_output=True);(out/(name+'.compile.stdout')).write_bytes(q.stdout);(out/(name+'.compile.stderr')).write_bytes(q.stderr);assert q.returncode==0,(name,q.stderr.decode(errors='replace'));recipe['actual_compiles']+=1
 exe=out/'compare_e08_94.exe';cmd=[str(compiler),*flags,*[str(Path(s).with_suffix('.o').name) for s in sources],'-o',str(exe)];commands.append(cmd);q=subprocess.run(cmd,cwd=out,capture_output=True);(out/'link.stdout').write_bytes(q.stdout);(out/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr.decode(errors='replace');recipe['actual_links']=1
 results=out/'results';results.mkdir();cmd=[str(exe),str(inputs),str(results)];commands.append(cmd);q=subprocess.run(cmd,cwd=out,capture_output=True,timeout=30);(out/'run.stdout').write_bytes(q.stdout);(out/'run.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr.decode(errors='replace');assert b'ACTUAL94_FOUR_UNCHANGED_E08_CLOSED_TRIALS_NO_ORIGINAL_MODEL_REPLAY' in q.stdout
 recipe.update(stage='ACTUAL94_LITERAL_E08_FOUR_CLOSED_COMPONENT_TRIALS_NOT_GLOBALLY_PROMOTED',actual_model_processes=1,actual_E08_trials=4,raw_results={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in results.iterdir()},compiled_objects={str(Path(s).with_suffix('.o').name):H((out/Path(s).with_suffix('.o').name).read_bytes()) for s in sources},executable_sha256=H(exe.read_bytes()))
 assert len(recipe['raw_results'])==4 and head==subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip() and not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 (out/'BUILD_E08_94.json').write_text(json.dumps(recipe,indent=2)+'\n');print(json.dumps(dict(status=recipe['stage'],actual_source=head,actual_compiles=4,actual_links=1,actual_model_processes=1,actual_E08_trials=4,original_thermal_steps_reexecuted=0)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--original',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.original,a.output,a.opt)
