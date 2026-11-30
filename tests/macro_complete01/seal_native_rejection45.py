"""Preserve exact current build and original64->65 raw bytes once per hash."""
from pathlib import Path
import json,hashlib,zipfile,subprocess
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01';res=json.loads((R/'RESOURCE_PATHS.json').read_text())
files={};folders=['NATIVE45_CONTINUOUS','NATIVE45_OWN','REJECTION45_NORMAL_OWN65TO66','REJECTION45_DIRECT_OWN65TO66','REJECTION45R1_NORMAL_OWN65TO66','REJECTION45R1_DIRECT_OWN65TO66','REJECTION45R1_CONTINUOUS64TO66','worker-rejection-observer45','worker-rejection-observer45r1']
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
 if p.name in ['STATUS.json','RESOURCE_PATHS.json','BLOCK43_CONTACT_CONTRACT.json','BLOCK44_QUALIFICATION.json','BLOCK45_NATIVE_REJECTION_QUALIFICATION.json'] or (p.name.endswith('_BUILD.json') and '45' in p.name):files['records/'+p.name]=p
manifest={};blobs={};zp=R/'BLOCK45_EVIDENCE.zip';assert not zp.exists()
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
q=dict(format='CONTENT_ADDRESSED_ZIP_WITH_LOGICAL_PATH_MANIFEST',sha256=hashlib.sha256(zp.read_bytes()).hexdigest(),bytes=zp.stat().st_size,logical_paths=len(manifest),unique_blobs=len(blobs),all_members_read_and_hash_verified=True,source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),models_launched=0,scope='ActualV44 original64continuous andown65native failurepath, genuineactive .002rejection, fullphysical25/matrixrollback anddirectFIRSTsmall comparison O0/O2, all20sroutecaps. Noaccepted66. R0overwrittenfinalsmall snapshots andr1separateFIRSTsmall snapshots both retained.')
(R/'BLOCK45_EVIDENCE.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q))
