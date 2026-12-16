"""Affected first-window public cold route from the corrected own midpoint."""
import argparse,hashlib,json,os,struct,subprocess,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--producer',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
r=json.loads(a.build.read_text());assert r['build_complete']and H(r['executable'])==r['executable_sha256']
out=a.output;out.mkdir(parents=True,exist_ok=False)
mid=a.producer/'corrected.bin-first.bin';material=struct.unpack_from('<q',(a.build.parent/'input/material.bin').read_bytes(),32)[0]
argv=list(map(str,[r['executable'],'cold',a.build.parent/'input',out/'cold.bin',material,mid]));start=time.monotonic()
env={**os.environ,'PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1'}
try:q=subprocess.run(argv,capture_output=True,env=env,timeout=20);call=dict(argv=argv,returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=20,censored=False)
except subprocess.TimeoutExpired as e:call=dict(argv=argv,returncode=None,stdout=str(e.stdout),stderr=str(e.stderr),seconds=time.monotonic()-start,limit_seconds=20,censored=True)
result=dict(complete=False,native=call,origin_sha256=H(mid));(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
assert call['returncode']==0,call
assert (out/'cold.bin').read_bytes()==(a.producer/'corrected.bin').read_bytes()
result.update(complete=True,corrected_first_window_hot_cold_full_native_exact=True)
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(complete=True,corrected_first_window_hot_cold_full_native_exact=True)))
