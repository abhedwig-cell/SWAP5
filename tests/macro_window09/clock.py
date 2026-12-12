"""Actual incumbent refusal on the byte-exact admitted native checkpoint."""
import argparse,hashlib,json,os,struct,subprocess,time
from pathlib import Path
def H(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--original',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
r=json.loads(a.build.read_text());assert r['build_complete'];exe=Path(r['executable']);assert H(exe)==r['executable_sha256']
out=a.output;out.mkdir(parents=True,exist_ok=False);source=out/'original.bin';source.write_bytes(a.original.read_bytes())
assert H(source)=='a3dbc5f83001cf5524c5b44333eb64abe565456459bbd0d6ed9ea92908c67548'
material=struct.unpack_from('<q',(a.build.parent/'input/material.bin').read_bytes(),32)[0]
argv=list(map(str,[exe,a.build.parent/'input',source,out/'retained.bin',material]));start=time.monotonic()
env={**os.environ,'PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1'}
try:
 q=subprocess.run(argv,capture_output=True,env=env,timeout=20);call=dict(argv=argv,returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=20,censored=False)
except subprocess.TimeoutExpired as e:
 call=dict(argv=argv,returncode=None,stdout=str(e.stdout),stderr=str(e.stderr),seconds=time.monotonic()-start,limit_seconds=20,censored=True)
result=dict(complete=False,actual_build_source_head=r['source_head'],build_receipt_sha256=H(a.build),native=call,original_sha256=H(source))
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
assert call['returncode']==0 and 'ORIGINAL_WINDOW_CLOCK_REFUSAL_PASS'in call['stdout'],call
assert source.read_bytes()==(out/'retained.bin').read_bytes()
result.update(complete=True,original_native_retained_exact=True,existing_completion_guard_changed=False,richards_calls=0)
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
