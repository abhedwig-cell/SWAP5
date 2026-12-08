"""Preserve completed dual-host full application proof and original HTTP ZIPs."""
import argparse,hashlib,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();ev=a.root/'macro-release06-evidence';out=ev/'archive-full002';out.mkdir();archive=out/'FULL_RAW_002.zip'
groups={
 'O0-full006':'Actual WindowsO0own-original481dayproducer, linked original first3days in predecessor archive',
 'O2-full006':'Actual WindowsO2own-original481dayproducer, linked original first3days in predecessor archive',
 'O0-cold-bare233-006':'Own exact original producer postharvest232to233native and complete period CSV',
 'O2-cold-bare233-006':'Own exact original producer postharvest232to233native and complete period CSV',
 'O0-cold-year366-006':'Own exact original producer year/second-crop365to366native and complete period CSV',
 'O2-cold-year366-006':'Own exact original producer year/second-crop365to366native and complete period CSV',
 'O0-cold-final481-006':'Own exact original producer final480to481harvest native and complete period CSV',
 'O2-cold-final481-006':'Own exact original producer final480to481harvest native and complete period CSV',
 'O0-initial011':'Current compile-helper source public original0to3, same actual native as006',
 'O2-initial011':'Current compile-helper source public original0to3, same actual native as006',
 'O0-cold011':'Current compile-helper source own2to3native and entire original history exact',
 'O2-cold011':'Current compile-helper source own2to3native and entire original history exact',
 'source-policy-probeoutput010':'Focused original refused-context unchanged-physics probe with new accepted-output field through repaired generic builder',
 'accepted-output-controlsindependent009-O0':'Declared independent10cm2cell rain/rapid-drain application verification, no second field data',
 'accepted-output-controlsindependent009-O2':'Declared independent10cm2cell rain/rapid-drain application verification, no second field data',
 'CI-source-failures-48105252188':'Original tiny HTTP source-preflight failure ZIPs, zero compilations/model calls'}
paths=[]
for group,role in groups.items():
 folder=ev/group;assert folder.is_dir(),folder
 paths.extend((p,'evidence/'+p.relative_to(ev).as_posix(),role)for p in folder.rglob('*')if p.is_file())
for opt in['O0','O2']:
 folder=ev/f'ubuntu481-{opt}'
 for name in['artifact.zip','HTTP_CUSTODY.json']:
  p=folder/name;assert p.is_file();paths.append((p,'evidence/'+p.relative_to(ev).as_posix(),'Original complete actual HTTP artifact and per-member custody; unpacked duplication omitted'))
 for name in['build011','policy-output-probe010','accepted-output-controlsindependent009']:
  folder=a.root/f'macro-release06-{opt}'/name;assert folder.is_dir()
  for p in folder.rglob('*'):
   if p.is_file()and(p.suffix in('.json','.exe','.f90','.rsp')or'input'in p.relative_to(folder).parts):paths.append((p,'builds/'+opt+'/'+name+'/'+p.relative_to(folder).as_posix(),'Actual completed current compile-helper/control input/build/executable/source identity'))
frozen=a.root/'macro-release06-analysis/frozen-runtime006'
paths.extend((p,'frozen-runtime006/'+p.relative_to(frozen).as_posix(),'Exact byte source capsule of Windows006producer, no new model or execution rebinding')for p in frozen.rglob('*')if p.is_file())
for p in ev.glob('*.json'):paths.append((p,'evidence/'+p.name,'Exact original evidence/audit/negative record; actual role preserved inside'))
manifest=dict(scope='Completed Windows and Ubuntu original full application, selected current/own cold, independent verification, source/observer negatives and actual original HTTP ZIPs. Not canonical admission.',source_parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),predecessor_data='c8bb9f4ce2553155a72e559d5b8243a3e726e671',predecessor_archive='integration/macro-release06/PREDECESSORS_RAW_001.zip',predecessor_sha256='d1e950d1a58730cf5d1559f6d4dedada110dfd202cbbd9a219021836496d18a0',files=[])
seen={}
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True)as z:
 for p,label,role in paths:
  body=p.read_bytes();digest=H(body);member='bodies/'+digest
  if digest not in seen:z.writestr(member,body);seen[digest]=len(body)
  manifest['files'].append(dict(path=label,original_physical_path=str(p),sha256=digest,bytes=len(body),member=member,role=role))
 z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(archive)as z:
 assert json.loads(z.read('manifest.json'))==manifest
 for digest,size in seen.items():body=z.read('bodies/'+digest);assert len(body)==size and H(body)==digest
 for row in manifest['files']:assert seen[row['sha256']]==row['bytes']
receipt=dict(archive=str(archive),sha256=H(archive.read_bytes()),bytes=archive.stat().st_size,original_paths=len(manifest['files']),unique_bodies=len(seen),every_archived_body_reread=True,actual_original_HTTP_ZIPs_preserved=True,predecessor_source_and_roles_retained=True,canonical_admitted=False)
(out/'RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
