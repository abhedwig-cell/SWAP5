"""Actual standalone finite heat-state transaction/native controls; no original-model claim."""
import argparse,hashlib,json,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,opt,bundle=None):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());commands=[]
 def command(cmd,label):
  commands.append(cmd);q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr);return q.stdout
 source=['app/soil_energy24/canopy_state.f90','tests/nomacro_energy24/state_driver.f90'];flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];binary=output/'state.exe'
 if bundle:
  meta=json.loads((bundle/'BUILD.json').read_bytes());assert meta['compiler_sha256']==pin and meta['optimization']==opt and meta['sources'][source[0]]==H((ROOT/source[0]).read_bytes())
  for name in ('canopy_state.o','mod_canopy_state24.mod'):(output/name).write_bytes((bundle/name).read_bytes())
 for p in (source[1:] if bundle else source):command([str(compiler),*flags,'-J',str(output),'-I',str(output),'-c',str(ROOT/p)],'compile-'+Path(p).stem)
 command([str(compiler),*flags,str(output/'canopy_state.o'),str(output/'state_driver.o'),'-o',str(binary)],'link')
 body=command([str(binary)],'run');rows=body.decode().splitlines();assert len(rows)==9 and rows[-1]=='STATE24_NATIVE_REFUSAL_CONTINUITY_PASS'
 for k,row in enumerate(rows[:8],1):
  v=row.split();assert v[:2]==['STATE24',str(k)] and float(v[2])==18+.01*k
 r=dict(status='FINITE_CANOPY_OWNED_STATE_LOCAL_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_sha256=pin,optimization=opt,sources={p:H((ROOT/p).read_bytes()) for p in source},pending_refusal_exact_retry_controls=8,native_bytes=8,native_restore_configuration_preserves_temperature=True,native_NaN_refusal_preserves_accepted_temperature=True,unowned_stock_change_refused=True,unowned_capacity_loss_refused=True,original_integral_wrapper_executed=False,actual_B1_rollback_qualified=False,original_Rutter_application_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0)
 r['production_state_compiles']=0 if bundle else 1
 if bundle:r.update(reused_actual_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),actual_binary_producer=meta['actual_source'])
 (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');(output/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
