"""Preserve actual completed raw roles once; never read active daily outputs."""
import argparse,hashlib,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();ev=a.root/'macro-release06-evidence';out=ev/'archive-predecessors001';out.mkdir();archive=out/'PREDECESSORS_RAW_001.zip'
groups={
 'O2-original001':'Original build002 accepted0..232then bare-adapter SIGSEGV; not full-period PASS',
 'O0-bare-diagnostic001':'Genuine imported O2accepted232for reproduction only, not own O0trajectory',
 'O2-continuation002':'Allocation-only source-associated prefix; accepted233..282then missing-proposal temporal refusal',
 'O0-original003':'Own original0..282predecessor trajectory then same day283temporal refusal',
 'temporal283-run001':'One private retained refused-context diagnostic, not public continuation',
 'temporal283-observed002':'Same original context, temporary read-only existing observation gate',
 'source-policy-probe004':'Focused exact refused-context restored existing numerical policy O0/O2, not full period',
 'O2-initial005':'Balanced native day1but Windows public checkpoint fsync failure; not published accepted prefix',
 'public-refusals001':'Original six real zero-native preflight refusals',
 'O2-own-cold-day3-001':'Earlier public own cold native exact, old numerical profile',
 'public-refusals006':'Final006eight real zero-native preflight refusals',
 'O0-initial006':'Final006original0..3accepted, not standalone full-period claim',
 'O2-initial006':'Final006original0..3accepted, not standalone full-period claim',
 'O2-cold006':'Final006own2..3cold, complete original-initial period CSV exact',
 'accepted-output-controls007-O2':'Control compile rejected stale predecessor module image; zero model calls',
 'accepted-output-controls008-O0':'Existing affected v5/bootstrap controls, synthetic module verification',
 'accepted-output-controls008-O2':'Existing affected v5/bootstrap controls, synthetic module verification'}
manifest=dict(scope='Actual completed public predecessors, negative controls and bounded final006initial gates; no active final full-period output and no new qualification/admission.',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),files=[],groups=groups,unique_bodies=0)
paths=[]
for group,role in groups.items():
 folder=ev/group;assert folder.is_dir(),folder
 paths.extend((p,'evidence/'+p.relative_to(ev).as_posix(),role)for p in folder.rglob('*')if p.is_file())
for p in ev.glob('*.json'):paths.append((p,'evidence/'+p.name,'Exact original evidence/observer record; role from contained metadata'))
for opt in ['O0','O2']:
 for name in ['build002','build003','build005','build006']:
  folder=a.root/f'macro-release06-{opt}'/name
  if not folder.exists():continue
  for p in folder.rglob('*'):
   if p.is_file()and(p.suffix in('.json','.exe')or'input'in p.relative_to(folder).parts):paths.append((p,'builds/'+opt+'/'+name+'/'+p.relative_to(folder).as_posix(),'Actual immutable bundle/input/build/executable identity, source roles in its own records'))
 for name in ['policy-probe004','accepted-output-controls007','accepted-output-controls008']:
  folder=a.root/f'macro-release06-{opt}'/name
  if not folder.exists():continue
  paths.extend((p,'builds/'+opt+'/'+name+'/'+p.relative_to(folder).as_posix(),'Exact focused control source/build/executable, not application trajectory')for p in folder.rglob('*')if p.is_file()and p.suffix in('.json','.f90','.exe','.rsp'))
folder=a.root/'macro-release06-temporal283-O2'
paths.extend((p,'builds/temporal283/'+p.relative_to(folder).as_posix(),'Exact temporary diagnostic build; overlay does not modify production checkout')for p in folder.rglob('*')if p.is_file()and p.suffix in('.json','.f90','.exe','.rsp'))
seen=set()
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True)as z:
 for p,label,role in paths:
  body=p.read_bytes();digest=H(body);member='bodies/'+digest
  if digest not in seen:z.writestr(member,body);seen.add(digest)
  manifest['files'].append(dict(path=label,original_physical_path=str(p),sha256=digest,bytes=len(body),member=member,role=role))
 manifest['unique_bodies']=len(seen);z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(archive)as z:
 assert json.loads(z.read('manifest.json'))==manifest
 for row in manifest['files']:
  body=z.read(row['member']);assert len(body)==row['bytes']and H(body)==row['sha256']
receipt=dict(archive=str(archive),sha256=H(archive.read_bytes()),bytes=archive.stat().st_size,original_paths=len(manifest['files']),unique_bodies=len(seen),every_archived_body_reread=True,active_full_outputs_excluded=True,full_period_qualified=False)
(out/'RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
