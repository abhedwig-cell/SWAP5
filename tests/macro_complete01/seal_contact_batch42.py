"""Seal exact existing raw bytes once per content hash; no models or regeneration.

Each logical path resolves through MANIFEST.json to a fully verified ZIP blob.
Historical generated sources are authoritative for old builders' source hashes.
"""
from pathlib import Path
import json,hashlib,zipfile,subprocess
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01'
res=json.loads((R/'RESOURCE_PATHS.json').read_text())
groups={
 'BLOCK36_38':[
 'worker-coupled-perched-gradient-v36','worker-live-perched-jacobian-v36',
 'worker-coupled-perched-predictor-v37','worker-perched-rejection-v38',
 'PERCHED_V36_CONTEXT64TO65','PERCHEDFD36_CONTEXT64TO65','PREDICTOR_V37_CONTEXT64TO65',
 'REJECTION38_NORMAL_CONTEXT64TO65','REJECTION38_DIRECT_CONTEXT64TO65'],
 'BLOCK39_42':[
 'worker-coupled-attached-contact-v39','worker-coupled-attached-contact-v39r1',
 'worker-live-attached-jacobian-v39r1','worker-coupled-full-matrix-v40',
 'worker-live-full-matrix-v40','worker-contact-iteration-observer41',
 'worker-contact-face-probe42','worker-contact-face-probe42r1','worker-contact-face-probe42r2',
 'ATTACHED_V39_CONTEXT64TO65','ATTACHED_V39R1_CONTEXT64TO65','ATTACHEDFD39R1_CONTEXT64TO65',
 'MATRIX_V40_CONTEXT64TO65','MATRIXFD40_CONTEXT64TO65','ITERATION41_CONTEXT64TO65',
 'FACE42_CONTEXT64TO65','FACE42R2_CONTEXT64TO65']}
sha=lambda b:hashlib.sha256(b).hexdigest()
for label,dirs in groups.items():
 files={}
 for opt in ['O0','O2']:
  b=Path(res[opt]['path'])
  for name in dirs:
   folder=b/name;assert folder.is_dir(),folder
   for p in folder.rglob('*'):
    if p.is_file():files['raw/'+opt+'/'+p.relative_to(b).as_posix()]=p
 if label=='BLOCK39_42':
  for p in (Path(res['O2']['path'])/'manual-contract39').iterdir():
   if p.is_file():files['authority/'+p.name]=p
 for folder in ['app/hybrid_water','tests/macro_complete01']:
  for p in (ROOT/folder).iterdir():
   if p.is_file() and (folder.startswith('tests/') or p.name.startswith('macro_') or p.name=='coupled_macro_policy.py'):
    files['current_source/'+folder+'/'+p.name]=p
 low,high=(36,38) if label=='BLOCK36_38' else (39,42)
 for p in R.glob('*.json'):
  if p.name in ['RESOURCE_PATHS.json','STATUS.json'] or any(p.name.startswith('BLOCK'+str(i)+'_') for i in range(low,high+1)) or (p.name.endswith('_BUILD.json') and any(str(i) in p.name for i in range(low,high+1))):
   files['records/'+p.name]=p
 manifest={};blobs={};zp=R/(label+'_EVIDENCE.zip');assert not zp.exists()
 with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
  for name,p in sorted(files.items()):
   data=p.read_bytes();digest=sha(data);blob='blobs/'+digest
   manifest[name]=dict(sha256=digest,bytes=len(data),member=blob)
   if digest not in blobs:z.writestr(blob,data);blobs[digest]=len(data)
  z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
 with zipfile.ZipFile(zp) as z:
  saved=json.loads(z.read('MANIFEST.json'));assert saved==manifest
  for digest,size in blobs.items():
   data=z.read('blobs/'+digest);assert len(data)==size and sha(data)==digest
  assert all(x['sha256'] in blobs and blobs[x['sha256']]==x['bytes'] for x in saved.values())
 q=dict(format='CONTENT_ADDRESSED_ZIP_WITH_LOGICAL_PATH_MANIFEST',sha256=sha(zp.read_bytes()),bytes=zp.stat().st_size,logical_paths=len(manifest),unique_blobs=len(blobs),all_blob_bytes_read_and_sha256_verified=True,checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),models_launched=0,scope='Exact raw diagnostic and failed day65 routes; no accepted day65. Generated historical source/build identities retained; original provider and parent day64 input remain in earlier accepted archives.')
 (R/(label+'_EVIDENCE.json')).write_text(json.dumps(q,indent=2)+'\n');print(label,json.dumps(q),flush=True)
