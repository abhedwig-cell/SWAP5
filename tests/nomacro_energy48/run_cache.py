"""Prove all original GNU bytes survive the new cache decoder; zero models."""
import argparse,hashlib,json,os,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def run(build,fixture,output):
 scope=check();bm=json.loads((build/'BUILD.json').read_bytes());fm=json.loads((fixture/'FIXTURE.json').read_bytes());exe=build/('owner48.exe'if sys.platform=='win32'else'owner48');assert H(exe.read_bytes())==bm['executable_sha256']
 for s in bm['sources']:assert git('cat-file','blob',bm['actual_source']+':'+s)==git('cat-file','blob','HEAD:'+s)
 output.mkdir(exist_ok=False)
 for row in fm['fixtures']:
  name=f"CACHE48-{row['case']}.bin";body=(fixture/name).read_bytes();assert H(body)==row['native_word_sha256'];(output/name).write_bytes(body)
 argv=[str(exe),'cache','a'*64];p=subprocess.run(argv,cwd=output,env={**os.environ,'PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=30);(output/'STDOUT.txt').write_bytes(p.stdout);(output/'STDERR.txt').write_bytes(p.stderr);meta=dict(status='CACHE_ORIGINAL_BYTES_EXECUTION_REFUSED'if p.returncode else'CACHE_ORIGINAL_BYTES_CHECK_PENDING',actual_build_source=bm['actual_source'],actual_execution_source=scope['actual_source'],actual_original_fixture=fm,argv=argv,returncode=p.returncode,stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr),model_calls=0,compiler_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'EXECUTION.json').write_text(json.dumps(meta,indent=2)+'\n');assert p.returncode==0,p.stdout.decode(errors='replace')
 for row in fm['fixtures']:
  body=(output/f"CACHE48-{row['case']}-GNU.bin").read_bytes();assert H(body)==row['original_GNU_sha256'];assert body==(fixture/f"ORIGINAL48-{row['case']}-GNU.bin").read_bytes()
 meta.update(status='ALL_COMPLETE_ORIGINAL_GNU_BYTES_AND_CANONICAL_WORDS_EXACT_NO_MODEL_CALLS',complete_original_phase_caches=2);(output/'EXECUTION.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:v for k,v in meta.items()if k not in ['actual_original_fixture','argv']})
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['build','fixture','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();run(a.build,a.fixture,a.output)
