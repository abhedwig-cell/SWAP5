"""Preserve exact current build and original64->65 raw bytes once per hash."""
from pathlib import Path
import json,hashlib,zipfile,subprocess
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01';res=json.loads((R/'RESOURCE_PATHS.json').read_text())
files={};folders=['worker-coupled-attached-restore-v44','worker-attached-restore-fd44','worker-attached-restore-face44','worker-attached-restore-accept44','RESTORE44_CONTEXT64TO65','RESTOREFD44_CONTEXT64TO65','RESTOREFACE44_CONTEXT64TO65','RESTOREACCEPT44_CONTEXT64TO65']
for opt in ['O0','O2']:
 b=Path(res[opt]['path'])
 for name in folders:
  assert (b/name).is_dir()
  for p in (b/name).rglob('*'):
   if p.is_file():files['raw/'+opt+'/'+p.relative_to(b).as_posix()]=p
for folder in ['app/hybrid_water','tests/macro_complete01']:
 for p in (ROOT/folder).iterdir():
  if p.is_file() and (folder.startswith('tests/') or p.name.startswith('macro_') or p.name=='coupled_macro_policy.py'):
   files['source/'+folder+'/'+p.name]=p
for p in R.glob('*.json'):
 if p.name in ['STATUS.json','RESOURCE_PATHS.json','BLOCK43_CONTACT_CONTRACT.json','BLOCK44_QUALIFICATION.json'] or (p.name.endswith('_BUILD.json') and '44' in p.name):files['records/'+p.name]=p
manifest={};blobs={};zp=R/'BLOCK44_EVIDENCE.zip';assert not zp.exists()
with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for name,p in sorted(files.items()):
  data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
  manifest[name]=dict(member=member,sha256=digest,bytes=len(data))
  if digest not in blobs:z.writestr(member,data);blobs[digest]=len(data)
 z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(zp) as z:
 assert json.loads(z.read('MANIFEST.json'))==manifest
 for digest,size in blobs.items():
  data=z.read('blobs/'+digest);assert len(data)==size and hashlib.sha256(data).hexdigest()==digest
 assert all(x['sha256'] in blobs and blobs[x['sha256']]==x['bytes'] for x in manifest.values())
q=dict(format='CONTENT_ADDRESSED_ZIP_WITH_LOGICAL_PATH_MANIFEST',sha256=hashlib.sha256(zp.read_bytes()).hexdigest(),bytes=zp.stat().st_size,logical_paths=len(manifest),unique_blobs=len(blobs),all_members_read_and_hash_verified=True,source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),models_launched=0,scope='Minimal BLOCK43 candidate, accepted original64->65 O0/O2 and three distinct observer routes per opt. All8native65 endpoints exact. No true timestep rejection or own65continuation in this block.')
(R/'BLOCK44_EVIDENCE.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q))
