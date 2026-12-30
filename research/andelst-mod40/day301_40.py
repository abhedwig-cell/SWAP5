"""Diagnostic replay with exactly the MOD34 archived seeds; no public checkpoint export."""
from pathlib import Path
import sys,tarfile,hashlib,json,subprocess as sp,time
from test_301 import compile_trial,ARCHIVE,digest,require,project,read_native
bundle,out,archive=map(lambda s:Path(s).resolve(),sys.argv[1:4])
assert digest(archive)==ARCHIVE
meta,base=project.verify_bundle(bundle);cfg=meta['build'];native=bundle/'input/native-input';mat=(native/'material.bin').read_bytes()
for row in cfg['compile']:
 assert digest(Path(row['object']))==row['object_sha256']
out.mkdir()
results={}
with tarfile.open(archive) as tar:
 exe=compile_trial(out,bundle,tar,cfg,base,'both',False)
 for label in ('carried','registered'):
  d=out/label;d.mkdir();seed=d/'seed';seed.write_bytes(tar.extractfile('solver'+label+'O2/301.bin-initial.bin').read())
  target=d/'end.bin';start=time.monotonic()
  q=sp.run([str(exe),str(native),str(seed),str(target),str(meta['project']['material_id']),'301'],cwd=d,capture_output=True,timeout=20)
  elapsed=time.monotonic()-start;(d/'stdout').write_bytes(q.stdout);(d/'stderr').write_bytes(q.stderr)
  assert Path(str(target)+'-initial.bin').read_bytes()==seed.read_bytes()
  lines=q.stdout.decode().splitlines();splits=[l.split() for l in lines if 'OBS34_SPLIT' in l]
  for l in splits:
   j=l[1];assert Path(str(target)+'.pre'+j).read_bytes()==Path(str(target)+'.post'+j).read_bytes()
  r=dict(status=q.returncode,seed_sha256=digest(seed),splits=len(splits),elapsed_seconds=elapsed,source_head=meta['host_source_head'],optimization=cfg['optimization'],stdout_sha256=digest(d/'stdout'))
  if q.returncode==0:
   old,z=[read_native(p.read_bytes(),mat) for p in (seed,target)]
   c,=[list(map(float,x.split()[1:])) for x in lines if 'PROJECT_COMPONENTS' in x]
   v,=[list(map(float,x.split()[1:])) for x in lines if 'PROJECT_INVENTORY' in x]
   assert old['clock']==300 and z['clock']==301
   project.check_components(c[2:12],old['stocks_cm'],z['stocks_cm'],c[-1])
   bal=z['stock_cm']-old['stock_cm']-v[10]+v[11];assert abs(bal)<=1e-9
   r.update(final_sha256=digest(target),groundwater_cm=z['groundwater_cm'],stocks_cm=z['stocks_cm'],residual_cm=bal,child_residual_cm=c[-1],components_cm=c[2:12])
  else:
   assert not target.exists()
   r['refusal']=lines[-3:]
  results[label]=r
  print(label,r,flush=True)
(out/'results.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
