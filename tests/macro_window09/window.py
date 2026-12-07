"""One actual source boundary and first wet proposal, independently budgeted."""
import argparse,hashlib,json,os,struct,subprocess,time
from pathlib import Path
def H(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--corrected',type=Path,required=True);p.add_argument('--original',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
r=json.loads(a.build.read_text());assert r['build_complete'];exe=Path(r['executable']);assert H(exe)==r['executable_sha256']
out=a.output;out.mkdir(parents=True,exist_ok=False)
material=struct.unpack_from('<q',(a.build.parent/'input/material.bin').read_bytes(),32)[0]
result=dict(complete=False,actual_build_source_head=r['source_head'],build_receipt_sha256=H(a.build),runs={},original_sha256=H(a.original),corrected_sha256=H(a.corrected))
def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
def run(label,mode,origin,extra=()):
 target=out/(label+'.bin');argv=list(map(str,[exe,mode,a.build.parent/'input',origin,target,material,*extra]));start=time.monotonic()
 env={**os.environ,'PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1'}
 try:
  q=subprocess.run(argv,capture_output=True,env=env,timeout=20);call=dict(argv=argv,returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=20,censored=False)
 except subprocess.TimeoutExpired as e:
  call=dict(argv=argv,returncode=None,stdout=str(e.stdout),stderr=str(e.stderr),seconds=time.monotonic()-start,limit_seconds=20,censored=True)
 result['runs'][label]=call;persist();assert call['returncode']==0,call
 return target
unchanged=run('old-refused','old-refuse',a.original);assert unchanged.read_bytes()==a.original.read_bytes()
prefix=run('prefix','prefix',a.corrected)
assert (out/'prefix.bin-initial.bin').read_bytes()==a.corrected.read_bytes()
wet=run('wet','wet',prefix)
hot=run('wet-two','wet-two',prefix)
endpoint=struct.unpack_from('<d',hot.read_bytes(),11*8)[0]
cold=run('cold','cold',out/'wet-two.bin-first.bin',[repr(endpoint)])
assert hot.read_bytes()==cold.read_bytes()
direct=run('wet-direct','direct',prefix);retry=run('wet-retry','reject',prefix)
assert direct.read_bytes()==retry.read_bytes()
assert (out/'wet-retry.bin-initial.bin').read_bytes()==(out/'wet-retry.bin-rejected.bin').read_bytes()
result.update(complete=True,original_checkpoint_refusal_exact=True,own_hot_cold_full_native_exact=True,
 retry_direct_full_native_exact=True,rollback_full_native_exact=True,
 maximum_route_seconds=max(c['seconds']for c in result['runs'].values()),
 files={p.name:dict(bytes=p.stat().st_size,sha256=H(p))for p in out.glob('*.bin')})
persist();print(json.dumps({k:v for k,v in result.items()if k not in ('runs','files')}))
