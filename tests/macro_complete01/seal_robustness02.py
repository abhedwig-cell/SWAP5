"""Seal structural numerical dossiers, controls and negative builds once per hash."""
from pathlib import Path
import json,hashlib,zipfile,subprocess
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01';res=json.loads((R/'RESOURCE_PATHS.json').read_text())
groups={
 'ROBUSTNESS02_DOSSIERS':['worker-robustness-dossier46','worker-robustness-dossier46r1','worker-robustness-fd47','ROBUST46_DOSSIER_OWN65TO66','ROBUST46R1_DOSSIER_OWN65TO66','ROBUST47_FULLFD_OWN65TO66'],
 'ROBUSTNESS02_STRATEGIES':['worker-robustness-linesearch48','worker-robustness-slice49','worker-robustness-slice49r1','ROBUST49R1_SLICE_OWN65TO66']+[f'ROBUST48_{mode}_DAY{day}' for mode in ['NATIVE','STRICT_DESCENT'] for day in [2,42,65,66] if not (mode=='NATIVE' and day==65)]}
for label,folders in groups.items():
 files={}
 for opt in ['O0','O2']:
  b=Path(res[opt]['path'])
  for name in folders:
   assert (b/name).is_dir(),name
   for p in (b/name).rglob('*'):
    if p.is_file():files['raw/'+opt+'/'+p.relative_to(b).as_posix()]=p
 for folder in ['app/hybrid_water','tests/macro_complete01']:
  for p in (ROOT/folder).iterdir():
   if p.is_file() and (folder.startswith('tests/') or p.name.startswith('macro_') or p.name=='coupled_macro_policy.py'):
    files['source/'+folder+'/'+p.name]=p
 for p in R.glob('*.json'):
  if p.name in ['STATUS.json','RESOURCE_PATHS.json'] or (p.name.startswith('ROBUST') and not p.name.endswith('_EVIDENCE.json')):files['records/'+p.name]=p
 manifest={};blobs={};zp=R/(label+'_EVIDENCE.zip');assert not zp.exists()
 with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
  for name,p in sorted(files.items()):
   data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest;manifest[name]=dict(member=member,sha256=digest,bytes=len(data))
   if digest not in blobs:z.writestr(member,data);blobs[digest]=len(data)
  z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
 with zipfile.ZipFile(zp) as z:
  assert json.loads(z.read('MANIFEST.json'))==manifest
  for digest,size in blobs.items():
   data=z.read('blobs/'+digest);assert len(data)==size and hashlib.sha256(data).hexdigest()==digest
 q=dict(format='CONTENT_ADDRESSED_ZIP_WITH_LOGICAL_PATH_MANIFEST',sha256=hashlib.sha256(zp.read_bytes()).hexdigest(),bytes=zp.stat().st_size,logical_paths=len(manifest),unique_blobs=len(blobs),all_members_read_and_hash_verified=True,source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),models_launched=0,scope='Structural ROBUSTNESS02 originalV44operator dossiers, fullFD, explicitglobalisationcontrol and localnonlinearroot slices. Noaccepted66, no generaldefaultsolverreplacement or physicalchange installed. Failedinitialkshapebuild and correctedr1 retained.')
 (R/(label+'_EVIDENCE.json')).write_text(json.dumps(q,indent=2)+'\n');print(label,json.dumps(q),flush=True)
