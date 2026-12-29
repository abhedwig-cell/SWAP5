"""Run only the predeclared current owner composition and fresh cold worker."""
import argparse,hashlib,json,os,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def run(build,output):
 scope=check();bm=json.loads((build/'BUILD.json').read_bytes());exe=build/('owner49.exe'if sys.platform=='win32'else'owner49');assert H(exe.read_bytes())==bm['executable_sha256']
 for s in bm['sources']:assert git('cat-file','blob',bm['actual_source']+':'+s)==git('cat-file','blob','HEAD:'+s)
 output.mkdir(exist_ok=False);identity=H((ROOT/'tests/nomacro_energy49/OWNED_TRANSITION_CONTRACT_V1.json').read_bytes()+git('cat-file','blob',bm['actual_source']+':tests/nomacro_energy49/owner_driver.f90'));meta=dict(status='BEFORE_CURRENT_SHARED_OWNER_PROBE',actual_build_source=bm['actual_source'],actual_execution_source=scope['actual_source'],source_scope=scope,executable_sha256=H(exe.read_bytes()),compiler_sha256=bm['compiler_sha256'],optimization=bm['optimization'],context_identity=identity,original_periods_repeated=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'BEFORE_EXECUTION.json').write_text(json.dumps(meta,indent=2)+'\n');records=[]
 for mode in ['continuous','resume']:
  folder=output/mode;folder.mkdir()
  if mode=='resume':(folder/'PHASE_COLD.bin').write_bytes((output/'continuous/PHASE_COLD.bin').read_bytes())
  argv=[str(exe),mode,identity];p=subprocess.run(argv,cwd=folder,env={**os.environ,'PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=120);(folder/'STDOUT.txt').write_bytes(p.stdout);(folder/'STDERR.txt').write_bytes(p.stderr);records.append(dict(mode=mode,argv=argv,returncode=p.returncode,stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr),outputs={f.name:dict(bytes=f.stat().st_size,sha256=H(f.read_bytes()))for f in folder.iterdir()if f.is_file()}));meta.update(status='CURRENT_SHARED_OWNER_EXECUTION_FAILED_NOT_QUALIFIED'if p.returncode else'CURRENT_SHARED_OWNER_EXECUTION_IN_PROGRESS',actual_worker_executions=len(records),runs=records);(output/'EXECUTION.json').write_text(json.dumps(meta,indent=2)+'\n');assert p.returncode==0,(mode,p.stdout.decode(errors='replace')[-1600:],p.stderr.decode(errors='replace')[-1800:])
 a=output/'continuous';b=output/'resume'
 for name in ['BARE_DIRECT.bin','BARE_COLD_ROUNDTRIP.bin']:assert(a/name).read_bytes()==(b/name).read_bytes(),('Fresh cold continuation mismatch',name)
 assert(a/'BARE_RETRY.bin').read_bytes()==(a/'BARE_DIRECT.bin').read_bytes();assert(a/'AFTER_REFUSAL.bin').read_bytes()==(a/'PHASE_COLD.bin').read_bytes();assert git('rev-parse','HEAD').decode().strip()==meta['actual_execution_source'];meta.update(status='CURRENT_SHARED_OWNER_AND_FRESH_WORKER_WORDS_PASS_NOT_INDEPENDENTLY_QUALIFIED',actual_worker_executions=2,independent_full_energy_qualified=False,native_four_contexts_qualified=False);(output/'EXECUTION.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:meta[k]for k in ['status','actual_build_source','actual_execution_source','actual_worker_executions']})
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();run(a.build,a.output)
