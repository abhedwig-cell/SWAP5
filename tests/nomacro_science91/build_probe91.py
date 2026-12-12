"""Compile a literal original thermal component; no B1 repair or promotion."""
import argparse,hashlib,json,os,re,shutil,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tools.vq.b0_source_runner import select_dec_branches,SYMBOLS
H=lambda b:hashlib.sha256(b).hexdigest()
def build(cache,out,opt):
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 assert out.is_dir() and not any(out.iterdir());source=cache/'source'
 expected='5bab54598c3519c1b1f2f313431ba0947f39c9673eb1fbc7eec719477f9f2d0e'
 files={p.name:p.read_bytes() for p in source.iterdir() if p.is_file()};manifest=''.join(f'{H(v)}  {len(v):8d}  SWAP/{k}\n' for k,v in sorted(files.items())).encode();assert len(files)==63 and H(manifest)==expected
 def declarations(name,module):
  b=files[name];at=b.lower().index(b'   contains');prefix=b[:at]
  if module=='MOD_swap_base':
   line=b'   private :: read_soil_layer, read_texture_orgmat, calcgrid\r\n';assert prefix.count(line)==1;prefix=prefix.replace(line,b'')
  return prefix+b'end module '+module.encode()+b'\r\n'
 units={'arrays_selected.f90':select_dec_branches(files['arrays.f90'].decode('cp1252')).encode('cp1252'),
  'variables.f90':files['variables.f90'],'interface_atmosphere.f90':files['interface_atmosphere.f90'],
  'declarations.f90':declarations('swap_base.f90','MOD_swap_base')+declarations('snow.f90','MOD_snow'),
  'temperature.f90':files['temperature.f90'],'tridag.f90':files['tridag.f90']}
 # These symbols are not active in Task11/Task2 top1/bottom1. Refuse rather
 # than return fabricated input/error/table values if any is actually called.
 stubs=[]
 for name in ['afgen_2','swap_error','swap_warning','rdinit','rdsinr','rdscha','rdinne','rdfdor','rdadortb','rdsdor','rdftim','checkdate']:
  stubs.append(f"subroutine {name}()\n error stop 'UNEXPECTED_ORIGINAL91_EXTERNAL:{name}'\nend subroutine\n")
 stubs+= ["logical function rdinqr()\n error stop 'UNEXPECTED_ORIGINAL91_EXTERNAL:rdinqr'\nend function\n", "integer function getun2()\n error stop 'UNEXPECTED_ORIGINAL91_EXTERNAL:getun2'\nend function\n"]
 units['panic_io_stubs.f90']=''.join(stubs).encode();units['driver91.f90']=(R/'tests/nomacro_science91/original_boundary91.f90').read_bytes()
 for n,b in units.items():(out/n).write_bytes(b)
 compiler=Path(shutil.which('gfortran'));flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-fallow-argument-mismatch']
 recipe=dict(actual_source=head,source_manifest_sha256=expected,source_sha256={k:H(v) for k,v in files.items()},units={k:dict(bytes=len(v),sha256=H(v)) for k,v in units.items()},original_temperature_and_tridag_whole_bytes_literal=True,standalone_selector=dict(SYMBOLS),declaration_contexts_not_original_project_callers=True,panic_stubs_supply_no_active_physics=True,compiler=str(compiler),compiler_sha256=H(compiler.read_bytes()),flags=flags,actual_compiles=0,actual_links=0,actual_model_processes=0,actual_original_thermal_steps=0,original_project_periods=0,excluded_pair_actual_selections=0)
 (out/'PROSPECTIVE_BUILD91.json').write_text(json.dumps(recipe,indent=2)+'\n')
 for n in units:
  q=subprocess.run([str(compiler),*flags,'-c',n],cwd=out,capture_output=True);(out/(n+'.compile.stdout')).write_bytes(q.stdout);(out/(n+'.compile.stderr')).write_bytes(q.stderr);assert q.returncode==0,(n,q.stderr.decode(errors='replace'));recipe['actual_compiles']+=1
 objects=[str(Path(n).with_suffix('.o')) for n in units];exe=out/('original91.exe' if os.name=='nt' else 'original91')
 q=subprocess.run([str(compiler),*flags,*objects,'-o',str(exe)],cwd=out,capture_output=True);(out/'link.stdout').write_bytes(q.stdout);(out/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr.decode(errors='replace');recipe['actual_links']=1
 results=out/'results';results.mkdir();q=subprocess.run([str(exe),str(results)],cwd=out,capture_output=True,timeout=60);(out/'run.stdout').write_bytes(q.stdout);(out/'run.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr.decode(errors='replace');assert b'ACTUAL_ORIGINAL91_FOUR_THERMAL_STEPS_NO_PROJECT_PERIOD' in q.stdout
 recipe.update(actual_model_processes=1,actual_original_thermal_steps=4,actual_material_initializations=4,raw_results={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in results.iterdir()})
 assert len(recipe['raw_results'])==4 and head==subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip() and not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 (out/'BUILD91.json').write_text(json.dumps(recipe,indent=2)+'\n');print(json.dumps(dict(status='ORIGINAL91_LITERAL_THERMAL_COMPONENT_PRODUCED_NOT_SCIENTIFICALLY_PROMOTED',actual_source=head,actual_compiles=recipe['actual_compiles'],actual_original_thermal_steps=4,original_project_periods=0,excluded_pair_actual_selections=0)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.cache,a.output,a.opt)
