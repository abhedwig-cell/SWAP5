"""Preserve actual Windows and original Ubuntu HTTP proof with all negative roles."""
import argparse,hashlib,io,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();work=a.root.resolve();ev=work/'macro-general07-evidence';out=ev/'archive001';out.mkdir();archive=out/'RAW_001.zip'
groups={
 'qualification001':'Original observer wrong file-count refusal; zero compiler/native calls',
 'qualification002':'Earlier actual raw inventory observer, not new physical execution',
 'qualification003':'Actual raw inventory and original complete/independent balance readback',
 'qualification004':'Final actual inventory observer after explicit50702schema support',
 'material001-O0':'Actual WindowsO0production material normalization, explicit/default identities and refusals',
 'material001-O2':'Actual WindowsO2production material normalization, explicit/default identities and refusals',
 'material-audit001-O0':'Original observer wrong constitutive-array offset refusal, no new native calls',
 'material-audit002-O0':'Actual original-state and manufactured hydrostatic inventory readback plus semantic refusals',
 'material-audit002-O2':'Actual original-state and manufactured hydrostatic inventory readback plus semantic refusals',
 'material-audit003-O0':'Additional exact source-document binding and CRC-correct forged-digest refusal',
 'public001-O0':'Actual preserved public default0..3and own2..3cold, entire native/history exact',
 'public001-O2':'Original large bootstrap60second compilation censor; zero hydraulic model calls, never public PASS',
 'public002-O2':'Actual public default/cold after verified isolated same60second compile and explicit partial object reuse',
 'handoff001-O0':'Incomplete witness forcing carrier refused before HeadCalc; not a hydraulic trajectory',
 'handoff002-O0':'Exact incomplete forcing refusal classification and entire native rollback witness',
 'handoff002-O2':'Exact incomplete forcing refusal classification and entire native rollback witness',
 'handoff003-O0':'Read-only stage selection for same incomplete forcing; no changed physical request',
 'handoff004-O0':'Complete explicit manufactured forcing, real five-cell/two-domain hot/cold and component/total balances',
 'handoff004-O2':'Complete explicit manufactured forcing, real five-cell/two-domain hot/cold and component/total balances',
 'ubuntu-O0':'Original actual HTTP ZIP plus independent immutable-source/input/executable/native/balance readback',
 'ubuntu-O2':'Original actual HTTP ZIP plus independent immutable-source/input/executable/native/balance readback'}
paths=[]
for group,role in groups.items():
 folder=ev/group
 if not folder.exists():continue
 paths.extend((p,'evidence/'+p.relative_to(ev).as_posix(),role)for p in folder.rglob('*')if p.is_file())
paths.extend((p,'evidence/'+p.name,'Exact original evidence/negative/compile-source/CI/observer record; contained status and producer identity authoritative')for p in ev.iterdir()if p.is_file())
for opt in ('O0','O2'):
 base=work/('macro-general07-'+opt)
 for group in ('material001','public001','public002','handoff001','handoff002','handoff003','handoff004','isolated-bootstrap001'):
  folder=base/group
  if not folder.exists():continue
  for path in folder.rglob('*'):
   if path.is_file()and(path.suffix in('.json','.exe','.f90','.rsp')or'input'in path.relative_to(folder).parts):paths.append((path,'builds/'+opt+'/'+group+'/'+path.relative_to(folder).as_posix(),'Actual source/input/executable and build identity for the matching original producer; objects/modules are reproducible intermediates'))
manifest=dict(scope='Actual dimensioned material/input/inventory verification, preserved original public route, short manufactured handoff, original HTTP and all observer/compile/witness negatives. Not a second field case or generic full-project admission.',source_parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),original_macro_data='bf901fc5eda19f0364548f78ca49e7c591915748',CI_source='e010e7c596453a39be8f05ba52cdac6662846a9a',CI_run=48291609634,files=[]);seen={}
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for path,label,role in paths:
  body=path.read_bytes();digest=H(body);member='bodies/'+digest
  if digest not in seen:z.writestr(member,body);seen[digest]=len(body)
  manifest['files'].append(dict(path=label,original_physical_path=str(path),sha256=digest,bytes=len(body),member=member,role=role))
 z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(archive)as z:
 for row in manifest['files']:assert H(z.read(row['member']))==row['sha256']
env={**os.environ,'GIT_NO_LAZY_FETCH':'1','GIT_INDEX_FILE':str(work/'macro-general07-analysis/data001.index')}
def git(*args,input=None):return subprocess.check_output(['git',*args],cwd=ROOT,env=env,input=input).decode().strip()
ref='refs/heads/codex/data-macro-general07';assert not git('for-each-ref','--format=%(refname)',ref)
git('read-tree','HEAD');oid=git('hash-object','-w',str(archive));git('update-index','--add','--cacheinfo','100644',oid,'integration/macro-general07/RAW_001.zip');tree=git('write-tree');commit=git('commit-tree',tree,'-p',manifest['source_parent'],'-p',manifest['original_macro_data'],input=b'Preserve actual general macro material inventory and handoff verification with original negative roles\n');git('update-ref',ref,commit)
body=subprocess.check_output(['git','cat-file','blob',commit+':integration/macro-general07/RAW_001.zip'],cwd=ROOT,env=env);assert body==archive.read_bytes()
with zipfile.ZipFile(io.BytesIO(body))as z:
 for row in manifest['files']:assert H(z.read(row['member']))==row['sha256']
receipt=dict(data_commit=commit,archive='integration/macro-general07/RAW_001.zip',sha256=H(body),bytes=len(body),original_paths=len(manifest['files']),unique_bodies=len(seen),every_actual_Git_body_reread=True,original_HTTP_ZIPs_and_negative_roles_preserved=True,original_macro_data=manifest['original_macro_data'],CI_source=manifest['CI_source'],CI_run=manifest['CI_run'],field_qualified=False)
(out/'GIT_CUSTODY.json').write_text(json.dumps(receipt,indent=2)+'\n');git('push','--no-thin','origin',ref+':'+ref);print(json.dumps(receipt))
