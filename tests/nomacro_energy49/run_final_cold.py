"""Fresh-process final-state decode only; preserve original continuous proof."""
import argparse,hashlib,json,os,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def run(build,trial,output):
 scope=check();bm=json.loads((build/'BUILD.json').read_bytes());old=json.loads((trial/'EXECUTION.json').read_bytes());assert old['status']=='CURRENT_SHARED_OWNER_AND_FRESH_WORKER_WORDS_PASS_NOT_INDEPENDENTLY_QUALIFIED'
 path='tests/nomacro_energy49/owner_driver.f90';original=git('cat-file','blob',old['actual_build_source']+':'+path).decode();current=git('cat-file','blob',bm['actual_source']+':'+path).decode()
 start=current.index(' ! This additional fresh-worker mode performs only codec operations.\n');end=current.index(' f%soil_contact=1d-5;',start);assert current[:start]+current[end:]==original
 for s in bm['sources']:assert git('cat-file','blob','HEAD:'+s)==git('cat-file','blob',bm['actual_source']+':'+s)
 for s in ['app/soil_energy49/owner.f90','app/soil_energy49/phase_codec.f90','app/soil_energy49/codec.f90']:assert git('cat-file','blob','HEAD:'+s)==git('cat-file','blob',old['actual_build_source']+':'+s)
 exe=build/('owner49.exe'if sys.platform=='win32'else'owner49');assert H(exe.read_bytes())==bm['executable_sha256'];body=(trial/'continuous/BARE_DIRECT.bin').read_bytes();assert body==(trial/'resume/BARE_COLD_ROUNDTRIP.bin').read_bytes()
 output.mkdir(exist_ok=False);(output/'BARE_COLD.bin').write_bytes(body);argv=[str(exe),'final-cold',old['context_identity']]
 meta=dict(status='BEFORE_FRESH_FINAL_WORDS_DECODE',actual_source=scope['actual_source'],actual_build_source=bm['actual_source'],original_continuous_build_source=old['actual_build_source'],original_context_identity=old['context_identity'],original_complete_words_sha256=H(body),executable_sha256=H(exe.read_bytes()),argv=argv,model_calls=0,compiler_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'BEFORE_EXECUTION.json').write_text(json.dumps(meta,indent=2)+'\n');q=subprocess.run(argv,cwd=output,env={**os.environ,'PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=30);(output/'STDOUT.txt').write_bytes(q.stdout);(output/'STDERR.txt').write_bytes(q.stderr)
 meta.update(status='FRESH_FINAL_COLD_WORDS_REFUSAL_NOT_QUALIFIED',returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr));(output/'EXECUTION.json').write_text(json.dumps(meta,indent=2)+'\n');assert q.returncode==0 and q.stdout.decode().split()==['FINAL_COLD49_FRESH_NO_MODEL_CALLS_PASS']
 assert(output/'BARE_FRESH_ROUNDTRIP.bin').read_bytes()==body;assert git('rev-parse','HEAD').decode().strip()==meta['actual_source'];meta.update(status='FRESH_FINAL_COLD_EVERY_WORD_EXACT_ZERO_MODEL_CALLS',complete_final_words=len(body)//8,actual_fresh_worker_executions=1);(output/'EXECUTION.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:v for k,v in meta.items()if k!='argv'})
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['build','trial','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();run(a.build,a.trial,a.output)
