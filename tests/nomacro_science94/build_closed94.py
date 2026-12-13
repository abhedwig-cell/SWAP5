"""Produce four new closed-column original thermal component cases per optimization."""
import argparse,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tools.vq.b0_source_runner import select_dec_branches,SYMBOLS
H=lambda b:hashlib.sha256(b).hexdigest()
def build(cache,out,opt):
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 assert out.is_dir() and not any(out.iterdir());source=cache/'source';files={p.name:p.read_bytes() for p in source.iterdir() if p.is_file()}
 manifest=''.join(f'{H(v)}  {len(v):8d}  SWAP/{k}\n' for k,v in sorted(files.items())).encode();expected='5bab54598c3519c1b1f2f313431ba0947f39c9673eb1fbc7eec719477f9f2d0e';assert len(files)==63 and H(manifest)==expected
 def declarations(name,module):
  b=files[name];prefix=b[:b.lower().index(b'   contains')]
  if module=='MOD_swap_base':
   line=b'   private :: read_soil_layer, read_texture_orgmat, calcgrid\r\n';assert prefix.count(line)==1;prefix=prefix.replace(line,b'')
  return prefix+b'end module '+module.encode()+b'\r\n'
 start=files['functions.f90'].index(b'   subroutine afgen_2(');finish=files['functions.f90'].index(b'   end subroutine afgen_2',start);finish=files['functions.f90'].index(b'\n',finish)+1;afgen=files['functions.f90'][start:finish]
 units={'arrays_selected.f90':select_dec_branches(files['arrays.f90'].decode('cp1252')).encode('cp1252'),'variables.f90':files['variables.f90'],'interface_atmosphere.f90':files['interface_atmosphere.f90'],'declarations.f90':declarations('swap_base.f90','MOD_swap_base')+declarations('snow.f90','MOD_snow'),'temperature.f90':files['temperature.f90'],'tridag.f90':files['tridag.f90'],'afgen_2_literal.f90':afgen}
 stubs=[]
 for name in ['swap_error','swap_warning','rdinit','rdsinr','rdscha','rdinne','rdfdor','rdadortb','rdsdor','rdftim','checkdate']:
  stubs.append(f"subroutine {name}()\n error stop 'UNEXPECTED_ORIGINAL94_EXTERNAL:{name}'\nend subroutine\n")
 stubs += ["logical function rdinqr()\n error stop 'UNEXPECTED_ORIGINAL94_EXTERNAL:rdinqr'\nend function\n","integer function getun2()\n error stop 'UNEXPECTED_ORIGINAL94_EXTERNAL:getun2'\nend function\n"]
 units['panic_io_stubs.f90']=''.join(stubs).encode();units['driver94.f90']=(R/'tests/nomacro_science94/closed_column94.f90').read_bytes();assert len(units)==9
 for n,b in units.items():(out/n).write_bytes(b)
 compiler=Path(shutil.which('gfortran'));flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-fallow-argument-mismatch'];commands=[]
 recipe=dict(stage='PROSPECTIVE_ORIGINAL94_CLOSED_SENSIBLE_COMPONENT_BUILD',actual_source=head,source_manifest_sha256=expected,source_sha256={k:H(v) for k,v in files.items()},units={k:dict(bytes=len(v),sha256=H(v)) for k,v in units.items()},original_temperature_and_tridag_whole_bytes_literal=True,original_afgen_2_body_literal=True,afgen_original_byte_range=[start,finish],standalone_selector=dict(SYMBOLS),declared_fixture=(R/'tests/nomacro_science94/CLOSED_COLUMN_PROSPECTIVE94_V1.json').as_posix(),declared_fixture_sha256=H((R/'tests/nomacro_science94/CLOSED_COLUMN_PROSPECTIVE94_V1.json').read_bytes()),declaration_context_not_original_project_caller=True,prescribed_internal_water_transfer_not_original_hydraulic_solve=True,compiler=str(compiler),compiler_sha256=H(compiler.read_bytes()),flags=flags,actual_compiles=0,actual_links=0,actual_model_processes=0,actual_original_thermal_steps=0,original_hydraulic_solves=0,original_project_periods=0,excluded_pair_actual_selections=0,commands=commands)
 (out/'PROSPECTIVE_BUILD94.json').write_text(json.dumps(recipe,indent=2)+'\n')
 for n in units:
  cmd=[str(compiler),*flags,'-c',n];commands.append(cmd);q=subprocess.run(cmd,cwd=out,capture_output=True);(out/(n+'.compile.stdout')).write_bytes(q.stdout);(out/(n+'.compile.stderr')).write_bytes(q.stderr);assert q.returncode==0,(n,q.stderr.decode(errors='replace'));recipe['actual_compiles']+=1
 exe=out/'original94.exe';cmd=[str(compiler),*flags,*[str(Path(n).with_suffix('.o')) for n in units],'-o',str(exe)];commands.append(cmd);q=subprocess.run(cmd,cwd=out,capture_output=True);(out/'link.stdout').write_bytes(q.stdout);(out/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr.decode(errors='replace');recipe['actual_links']=1
 results=out/'results';results.mkdir();cmd=[str(exe),str(results)];commands.append(cmd);q=subprocess.run(cmd,cwd=out,capture_output=True,timeout=30);(out/'run.stdout').write_bytes(q.stdout);(out/'run.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr.decode(errors='replace');assert b'ACTUAL_ORIGINAL94_FOUR_CLOSED_THERMAL_COMPONENT_STEPS_NO_HYDRAULIC_SOLVE_OR_PROJECT_PERIOD' in q.stdout
 recipe.update(stage='ACTUAL_ORIGINAL94_FOUR_CLOSED_THERMAL_COMPONENT_OUTPUTS_NOT_SCIENTIFICALLY_PROMOTED',actual_model_processes=1,actual_original_thermal_steps=4,actual_material_initializations=4,raw_results={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in results.iterdir()},compiled_objects={str(Path(n).with_suffix('.o')):H((out/Path(n).with_suffix('.o')).read_bytes()) for n in units},executable_sha256=H(exe.read_bytes()))
 assert len(recipe['raw_results'])==4 and head==subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip() and not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 (out/'BUILD94.json').write_text(json.dumps(recipe,indent=2)+'\n');print(json.dumps(dict(status=recipe['stage'],actual_source=head,actual_compiles=9,actual_links=1,actual_model_processes=1,actual_original_thermal_steps=4,original_hydraulic_solves=0,original_project_periods=0)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.cache,a.output,a.opt)
