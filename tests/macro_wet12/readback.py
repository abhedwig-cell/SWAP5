"""Verify accepted Git bytes and their original observation roles; no model."""
import argparse,hashlib,io,json,os,subprocess,zipfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();env={**os.environ,'GIT_NO_LAZY_FETCH':'1'};H=lambda b:hashlib.sha256(b).hexdigest()
def git(*x):return subprocess.check_output(['git',*x],env=env)
head=git('rev-parse','HEAD').decode().strip();proof=[];sets={}
for name,recordname in [('UNCACHED_RAW.zip','UNCACHED_RECORD.json'),('CACHED_RAW.zip','QUALIFICATION.json')]:
 record=json.loads(git('show',head+':integration/macro-wet12/'+recordname));raw=git('show',head+':integration/macro-wet12/'+name);assert H(raw)==record['sha256']and len(raw)==record['bytes']
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  rows=json.loads(z.read('manifest.json'))['files'];bodies={}
  for row in rows:
   b=z.read(row['member']);assert H(b)==row['sha256']and len(b)==row['bytes'];bodies[row['path']]=b
  cases=('O0-route','O2-route')if name.startswith('UNCACHED')else('O0-cached','O2-cached')
  for case in cases:
   r=json.loads(bodies[case+'/result.json']);sets[case]=r
   for native,report in r['native_files'].items():assert H(bodies[case+'/'+native])==report['sha256']
  if name.startswith('CACHED'):
   audit=json.loads(bodies['INDEPENDENT_AUDIT.json']);assert audit['all_complete_O0_O2_and_original_uncached_O2_native_images_exact']and audit['original_O0_uncached_censor_retained_not_PASS']
   for case in cases:
    assert all(call['executed_runner_sha256']==H(bodies['executed-control/run.py'])for call in sets[case]['runs'].values())
 proof.append(dict(archive=name,sha256=H(raw),bytes=len(raw),all_manifest_members_verified=len(rows),all_original_native_hashes_verified=True))
assert sets['O0-route']['qualification']=='CENSORED_NOT_QUALIFIED'and sets['O0-route']['cold_route']=='NOT_EXECUTED_AFTER_UNSUCCESSFUL_PRIMARY'
assert sets['O0-cached']['native_files']==sets['O2-cached']['native_files']==sets['O2-route']['native_files']
for case in ('O0-cached','O2-cached','O2-route'):
 assert all(c['seconds']<=20 and not c['censored']and c['deadline_includes_process_creation']for c in sets[case]['runs'].values())
assert not git('diff','--name-only','87bbaa08129b64f9c419c3180a654b6a07d45069',head,'--','src/')
receipt=dict(status='ACTUAL_GIT_RAW_CUSTODY_AND_ORIGINAL_ROLES_PASS',source_and_data_commit=head,original_archives=proof,all_accepted_cached_native_routes_within_total20_seconds=True,
 original_uncached_O0_censor_not_relabelled=True,production_bodies_unchanged=True,own_day2_native_sha256=sets['O0-cached']['native_files']['day.bin']['sha256'],
 qualification_scope='Windows O0/O2, one original full wet calendar day1->2, existing1->1.002 prefix joined without replay, native1.002->2 and own cold',
 canonically_admitted=False,Ubuntu='NOT_EXECUTED',model_executions=0,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
