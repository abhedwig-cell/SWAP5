"""Three fresh workers: new controlled steps, cold suffix, final codec only."""
import argparse,hashlib,json,os,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def run(build,output):
 scope=check();bm=json.loads((build/'BUILD.json').read_bytes());exe=build/('owner50-v2.exe'if sys.platform=='win32'else'owner50-v2')
 assert H(exe.read_bytes())==bm['executable_sha256']
 for name,pin in bm['objects'].items():assert H((build/name).read_bytes())==pin
 for source in bm['sources']:assert git('cat-file','blob',bm['actual_source']+':'+source)==git('cat-file','blob','HEAD:'+source)
 contract=(ROOT/'tests/nomacro_energy50/CONSERVATIVE_PRIMARY_MASS_V2_CONTRACT.json').read_bytes()
 identity=H(contract+git('cat-file','blob',bm['actual_source']+':tests/nomacro_energy50/owner_driver_v2.f90'))
 output.mkdir(exist_ok=False);meta=dict(status='BEFORE_PERSISTENT_PHASE_PRIMARY_MASS_V2_THREE_INTERVAL_OWNER_PROBE',actual_build_source=bm['actual_source'],actual_execution_source=scope['actual_source'],source_scope=scope,executable_sha256=H(exe.read_bytes()),compiler_sha256=bm['compiler_sha256'],optimization=bm['optimization'],context_identity=identity,contract_sha256=H(contract),original_periods_repeated=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'BEFORE_EXECUTION.json').write_text(json.dumps(meta,indent=2)+chr(10));records=[]
 for mode in ['continuous','resume','final-cold']:
  folder=output/mode;folder.mkdir()
  if mode=='resume':(folder/'STATE1.bin').write_bytes((output/'continuous/STATE1.bin').read_bytes())
  if mode=='final-cold':(folder/'STATE3.bin').write_bytes((output/'continuous/STATE3.bin').read_bytes())
  argv=[str(exe),mode,identity];p=subprocess.run(argv,cwd=folder,env={**os.environ,'PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=120)
  (folder/'STDOUT.txt').write_bytes(p.stdout);(folder/'STDERR.txt').write_bytes(p.stderr)
  records.append(dict(mode=mode,argv=argv,returncode=p.returncode,model_calls_zero=mode=='final-cold',stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr),outputs={f.name:dict(bytes=f.stat().st_size,sha256=H(f.read_bytes()))for f in folder.iterdir()if f.is_file()}))
  meta.update(status='PERSISTENT_PHASE_PRIMARY_MASS_V2_OWNER_EXECUTION_FAILED_NOT_QUALIFIED'if p.returncode else'PERSISTENT_PHASE_PRIMARY_MASS_V2_OWNER_EXECUTION_IN_PROGRESS',actual_worker_executions=len(records),runs=records);(output/'EXECUTION.json').write_text(json.dumps(meta,indent=2)+chr(10))
  assert p.returncode==0,(mode,p.stdout.decode(errors='replace')[-1600:],p.stderr.decode(errors='replace')[-1800:])
 a=output/'continuous';b=output/'resume'
 for name in ['STATE1.bin','STATE2.bin','STATE3.bin','FINAL_ROUNDTRIP.bin','CANDIDATE-2.bin','CANDIDATE-5.bin','CACHE-2.bin','CACHE-5.bin','PHASE-2.bin','PHASE-5.bin']:assert(a/name).read_bytes()==(b/name).read_bytes(),('Cold continuation mismatch',name)
 assert(a/'CANDIDATE-2.bin').read_bytes()==(a/'CANDIDATE-4.bin').read_bytes()
 assert(a/'STATE1.bin').read_bytes()==(a/'AFTER_REFUSAL.bin').read_bytes()==(b/'COLD_IMPORT.bin').read_bytes()
 assert(a/'STATE3.bin').read_bytes()==(output/'final-cold/FRESH_FINAL.bin').read_bytes()
 assert git('rev-parse','HEAD').decode().strip()==meta['actual_execution_source']
 meta.update(status='PERSISTENT_PHASE_PRIMARY_MASS_V2_THREE_INTERVAL_OWNER_REAL_REFUSAL_DIRECT_RETRY_AND_FRESH_COLD_WORDS_PASS_NOT_INDEPENDENTLY_QUALIFIED',actual_worker_executions=3,last_fresh_worker_model_calls=0,independent_full_energy_qualified=False,native_four_contexts_qualified=False)
 (output/'EXECUTION.json').write_text(json.dumps(meta,indent=2)+chr(10));print({k:meta[k]for k in ['status','actual_build_source','actual_execution_source','actual_worker_executions']});return meta
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();run(a.build,a.output)
