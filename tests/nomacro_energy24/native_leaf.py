"""Finite leaf controls with actual current native object, no production recompile."""
import hashlib,json,shutil,subprocess
from pathlib import Path
from tests.nomacro_energy24.leaf import observe
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,opt,bundle):
 output.mkdir(exist_ok=False);meta=json.loads((bundle/'BUILD.json').read_bytes());compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());assert pin==meta['compiler_sha256'] and opt==meta['optimization'];path='src/process/mod_dry_canopy_energy19.f90';assert meta['sources'][path]==H((ROOT/path).read_bytes());commands=[]
 for name in ('mod_dry_canopy_energy19.o','mod_dry_canopy_energy19.mod'):
  b=(bundle/name).read_bytes();assert H(b)==meta['reused_component_objects'][name];(output/name).write_bytes(b)
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];binary=output/'leaf.exe'
 def command(cmd,label):
  commands.append(cmd);q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr);return q.stdout
 command([str(compiler),'-O0',*flags[1:],'-I',str(output),'-J',str(output),'-c',str(ROOT/'tests/nomacro_energy24/leaf_driver.f90')],'compile-neutral-caller')
 command([str(compiler),*flags,str(output/'mod_dry_canopy_energy19.o'),str(output/'leaf_driver.o'),'-o',str(binary)],'link');reports=observe(command([str(binary)],'run'))
 r=dict(status='FINITE_CANOPY_LEAF_NATIVE_COMPONENT_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_binary_producer=meta['actual_source'],compiler_sha256=pin,optimization=opt,reused_actual_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),production_compiles=0,positive_controls=12,refusal_controls=24,full_input_result_retry_controls=36,observations=reports,canonical_admitted=False,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n');(output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');return r
