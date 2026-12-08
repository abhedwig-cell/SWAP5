"""Verify every original capsule body from actual Git, without model replay."""
import argparse,hashlib,io,json,os,struct,subprocess,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('commit');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
source_commit=subprocess.check_output(['git','rev-parse',a.commit],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).decode().strip()
def git(name):return subprocess.check_output(['git','show',a.commit+':integration/macro-nextday13/'+name],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'})
q=json.loads(git('QUALIFICATION.json'));raw=git('DAY_RAW.zip');assert H(raw)==q['raw_archive']['sha256']and len(raw)==q['raw_archive']['bytes'];bodies={}
with zipfile.ZipFile(io.BytesIO(raw))as z:
 rows=json.loads(z.read('manifest.json'))['files']
 for row in rows:
  b=z.read(row['member']);assert H(b)==row['sha256']and len(b)==row['bytes'];bodies[row['path']]=b
assert len(rows)==q['raw_archive']['members'];assert json.loads(bodies['INDEPENDENT_AUDIT.json'])==q['independent_audit'];assert q['independent_audit']['status']=='WINDOWS_O0_O2_NEXT_ORIGINAL_DAY_AND_OWN_COLD_PASS'
sets={};seconds={}
for opt in ('O0','O2'):
 prefix=opt+'-run001/';r=json.loads(bodies[prefix+'result.json']);sets[opt]=r['native_files'];seconds[opt]={k:c['seconds']for k,c in r['runs'].items()}
 assert H(bodies['final-executables/'+opt+'.exe'])==r['executable_sha256']
 for label,c in r['runs'].items():assert c['returncode']==0 and not c['censored']and c['seconds']<=20 and c['limit_seconds']==20 and c['deadline_includes_process_creation']and c['executed_runner_sha256']==H(bodies['executed-control/'+opt+'-run001.py'])
 for name,report in r['native_files'].items():
  b=bodies[prefix+name];assert H(b)==report['sha256']and len(b)==report['bytes'];assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
 assert bodies[prefix+'day.bin']==bodies[prefix+'cold.bin']and bodies[prefix+'day.bin-checkpoint.bin']==bodies[prefix+'cold.bin-initial.bin']
assert sets['O0']==sets['O2']and json.loads(bodies['O0-run001/result.json'])['qualification']=='PENDING'and json.loads(bodies['O2-run001/result.json'])['qualification']=='LOCAL_NEXT_ORIGINAL_DAY_AND_OWN_COLD_PASS'
report=dict(status='ACTUAL_GIT_NEXTDAY13_ALL_ORIGINAL_RAW_BODIES_AND_NATIVE_CUSTODY_PASS',source_commit=source_commit,verifier_control_sha256=H(Path(__file__).read_bytes()),raw_archive_sha256=H(raw),all_manifest_members_verified=len(rows),all_O0_O2_native_files_exact=True,same_platform_own_cold_full_native_exact=True,original_O0_observer_failure_retained=True,actual_native_build_source=q['actual_native_build_source_head'],seconds=seconds,next_own_state=sets['O0']['day.bin'],native_executions=0,Ubuntu='NOT_EXECUTED',canonically_admitted=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
