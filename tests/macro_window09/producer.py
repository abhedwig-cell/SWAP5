"""Re-execute only the producer affected by the proved local-clock correction."""
import argparse,hashlib,json,os,struct,subprocess,time
from pathlib import Path
def H(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--original',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
r=json.loads(a.build.read_text());assert r['build_complete'];exe=Path(r['executable']);assert H(exe)==r['executable_sha256']
out=a.output;out.mkdir(parents=True,exist_ok=False)
material=struct.unpack_from('<q',(a.build.parent/'input/material.bin').read_bytes(),32)[0]
argv=list(map(str,[exe,'two',a.build.parent/'input',out/'corrected.bin',material]));start=time.monotonic()
env={**os.environ,'PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1'}
try:
 q=subprocess.run(argv,capture_output=True,env=env,timeout=20);call=dict(argv=argv,returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=20,censored=False)
except subprocess.TimeoutExpired as e:
 call=dict(argv=argv,returncode=None,stdout=str(e.stdout),stderr=str(e.stderr),seconds=time.monotonic()-start,limit_seconds=20,censored=True)
result=dict(complete=False,actual_build_source_head=r['source_head'],build_receipt_sha256=H(a.build),native=call,original_sha256=H(a.original))
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');assert call['returncode']==0,call
old=a.original.read_bytes();new=(out/'corrected.bin').read_bytes();assert len(old)==len(new)
words=lambda b:struct.unpack('<'+'q'*((len(b)-4)//8),b[:-4])
ow,nw=words(old),words(new);n=ow[13];start=26+2*n;nd=ow[start+2];surface=start+7+nd+5*nd*n+n
changed=[i for i,(x,y)in enumerate(zip(ow,nw))if x!=y]
assert changed==[surface+7],changed
values=struct.unpack('<'+'d'*len(nw),new[:-4]);assert values[surface+7]==values[surface+9]==values[11]==.002
result.update(complete=True,all_matrix_macro_canopy_boesten_and_other_native_words_exact=True,
 corrected_only_word_index_zero_based=surface+7,corrected_sha256=H(out/'corrected.bin'),clock=.002,source_endpoint=.002)
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
