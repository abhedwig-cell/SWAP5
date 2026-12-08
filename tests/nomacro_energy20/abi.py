"""Same actual old compiled public caller linked to baseline and new skin body."""
import argparse,hashlib,importlib.util,json,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='c9684dfaa887d0761c069984b64a8f15b97749d9';H=lambda b:hashlib.sha256(b).hexdigest()
def blob(ref,path):return subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=ROOT)
def run(output,component,opt):
 output.mkdir(exist_ok=False);start=time.monotonic();compiler=Path(shutil.which('gfortran'));flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
 meta=json.loads((component/'RESULT.json').read_bytes());assert meta['optimization']==opt and meta['compiler_sha256']==H(compiler.read_bytes())
 for p,pin in meta['sources'].items():assert H((ROOT/p).read_bytes())==pin
 spec=importlib.util.spec_from_file_location('skin20_inverse',ROOT/'tests/nomacro_energy20/render_skin.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);body,inverse=p.render();assert (ROOT/p.PATH).read_bytes().replace(b'\r\n',b'\n')==body
 baseline=output/'baseline';baseline.mkdir();(baseline/'mod_bare_surface_energy15.f90').write_bytes(blob(BASE,p.PATH))
 def command(cmd,cwd,label):
  commands.append(cmd);(output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n',encoding='utf8');q=subprocess.run(cmd,cwd=cwd,capture_output=True,timeout=40);(cwd/(label+'.stdout')).write_bytes(q.stdout);(cwd/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr)
 command([str(compiler),*flags,'-I',str(component),'-J',str(baseline),'-c',str(baseline/'mod_bare_surface_energy15.f90')],baseline,'old-production')
 for name in ('fixture','abi_driver'):
  command([str(compiler),'-O0',*flags[1:],'-I',str(baseline),'-I',str(component),'-J',str(baseline),'-c',str(ROOT/'tests/nomacro_energy20'/(name+'.f90'))],baseline,name)
 reused=[component/(name+'.o') for name in ('mod_linear_mixture_sensible_storage','mod_reference_linear_solver','mod_soil_energy08')]
 actual_caller=[baseline/'fixture.o',baseline/'abi_driver.o'];binary=baseline/'driver.exe'
 command([str(compiler),*flags,*map(str,actual_caller),str(baseline/'mod_bare_surface_energy15.o'),*map(str,reused),'-o',str(binary)],baseline,'old-link');command([str(binary)],baseline,'old-run')
 replacement=output/'replacement';replacement.mkdir();binary=replacement/'driver.exe'
 command([str(compiler),*flags,*map(str,actual_caller),str(component/'mod_bare_surface_energy15.o'),*map(str,reused),'-o',str(binary)],replacement,'replacement-link');command([str(binary)],replacement,'replacement-run')
 raw=(baseline/'OLD_PUBLIC_RESULTS.bin').read_bytes();assert raw==(replacement/'OLD_PUBLIC_RESULTS.bin').read_bytes()
 assert (baseline/'old-run.stdout').read_bytes()==(replacement/'replacement-run.stdout').read_bytes()
 result=dict(status='ACTUAL_UNCHANGED_OLD_COMPILED_SKIN_PUBLIC_CALLER_AND_COMPLETE_RESULT_ABI_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_production_source=meta['actual_source'],baseline=BASE,optimization=opt,compiler_sha256=meta['compiler_sha256'],old_caller_object_sha256=H((baseline/'abi_driver.o').read_bytes()),old_fixture_object_sha256=H((baseline/'fixture.o').read_bytes()),complete_public_result_sha256=H(raw),old_public_cases=10,complete_source_inverse=inverse,commands=commands,modern_production_recompiles=0,exact_old_entry_units_compiled=1,reused_compiler_coherent_unchanged_dependencies={p.name:H(p.read_bytes()) for p in reused},historical_model_periods_executed=0,whole_SWAP_energy_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('complete_source_inverse','commands','reused_compiler_coherent_unchanged_dependencies')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--component',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.component.resolve(),a.opt)
