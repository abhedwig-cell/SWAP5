"""Read retained original compiled/public refusals and public endpoint bytes."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,io,json,subprocess,zipfile
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_snow67_archive_science import WIN,PUBLIC,checkpoint,NORMAL
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()


def controls(a,root,good):
 q=json.loads(a.get(root+'/RESULT.json'));assert q['compiled_refusals']==q['public_early_refusals']==29 and q['physical_model_days']==q['Fortran_compiler_executions']==0 and len(q['controls'])==31
 count=0
 for item in q['controls']:
  role=item['role'];prefix=root+'/'+role+'/';stdout=a.get(prefix+'donor.stdout');stderr=a.get(prefix+'donor.stderr');raw=a.get(prefix+'origin/macro.bin');genuine=role.startswith('genuine')
  assert H(raw)==item['native_sha256'] and (b'HYBRID_READY' in stdout)==genuine and b'HYBRID_DAY_RETURN' not in stdout
  if genuine:assert raw==good and item['returncode']==100 and not stderr
  else:
   assert raw!=good and item['returncode']!=0 and stderr and item['python_structural_refusal'] and item['public_constructor_refusal'] and not item['public_model_process_attempts'];count+=1
   forged=a.get(prefix+'coherent-manifest-forgery.zip');assert H(forged)==item['forged_zip_sha256']
   with zipfile.ZipFile(io.BytesIO(forged)) as z:
    m=json.loads(z.read('checkpoint.json'));assert z.read('macro.bin')==raw and m['files']['macro.bin']==H(raw)
 assert count==29
 return dict(compiled_footer_refusals=count,public_early_refusals=count,genuine_compiled_initializations=2)


def caches(a,root,good):
 q=json.loads(a.get(root+'/RESULT.json'));assert q['status']=='ACTUAL_SNOW67_COMPILED_CACHE_REFUSALS_AND_FOOTER_RELATIVE_ROOT_READER_PASS_ZERO_MODEL_DAYS' and q['physical_model_days']==q['compiler_executions']==0
 expected=8 if 'water' in root else 6;assert q['compiled_refusals']==expected and len(q['controls'])==expected+1
 for item in q['controls']:
  prefix=root+'/'+item['role']+'/';raw=a.get(prefix+'origin/macro.bin');stdout=a.get(prefix+'donor.stdout');stderr=a.get(prefix+'donor.stderr');genuine=item['role']=='genuine'
  assert H(raw)==item['native_sha256'] and (b'HYBRID_READY' in stdout)==genuine and b'HYBRID_DAY_RETURN' not in stdout
  if genuine:assert raw==good and item['returncode']==100 and not stderr
  else:assert raw!=good and item['returncode']!=0 and stderr
  if item['role'].startswith('root-'):assert item['root_python_refusal']
 return dict(compiled_cache_or_root_refusals=expected,genuine_cache_initializations=1)


def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert not a.output.exists();records=[];transactions=[]
 with ExitStack() as stack:
  proof=GitArchiveSource(R,a.data);win=Archive(proof,WIN,stack);pub=Archive(proof,PUBLIC,stack)
  for opt,kind,version in [('O0','water','v2'),('O2','cde','v1')]:
   profile=f'actual-Windows-primary-and-cold/m67-snow-event-B-{opt}-{kind}-{version}';raw=win.get(profile+'/trajectory/accepted-column-1-day-2.zip')
   with zipfile.ZipFile(io.BytesIO(raw)) as z:good=z.read('macro.bin')
   root='actual-registered-work/SWKMEAN67_NATIVE_CONTROLS_ALLOCATION_V1/'+opt+'-'+kind;records.append(dict(host='Windows-'+opt,kind=kind,**controls(win,root,good),**caches(win,root+'-cache',good)))
   root='actual-Windows-public/'+opt+'-'+kind;qraw=pub.get(root+'/RESULT.json');q=json.loads(qraw);assert q['status']=='PUBLIC_SNOW67_MEAN7_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS' and q['physical_Fortran_compiler_executions']==0 and q['one_day_physical_trials']==4 and q['public_endpoints']==8 and q['accepted_public_days']==2
   assert q['discard_no_state_advance'] and q['replay_exact'] and q['disk_recovery_following_day_exact'] and q['complete_native_endpoint_exact'] and q['actual_origin_sha256']==H(raw)
   assert q['method_sha256']==H(pub.get('actual-methods/working-bytes/mean7_snow67_public_transactions.py'))
   relative=NORMAL(q['actual_public_checkpoint']).split('/'+opt+'-'+kind+'-public/',1)[1];endpoint=pub.get(root+'/'+relative);warm=win.get(profile+'/trajectory/accepted-column-1-day-4.zip')
   with zipfile.ZipFile(io.BytesIO(endpoint)) as z,zipfile.ZipFile(io.BytesIO(warm)) as other:
    for name in ('macro.bin','result.end'):assert z.read(name)==other.read(name)
    actual=json.loads(z.read('checkpoint.json'));old=json.loads(other.read('checkpoint.json'));external=actual['binding']['external_daily'];assert {k:v for k,v in actual['binding'].items() if k!='external_daily'}==old['binding'] and actual['receipt']['coupling']['revision']==2
    assert {k:v for k,v in external.items() if k!='source_sha256'}==dict(version=1,coupling_id='mean7-snow67',forcing='original-project')
    source=subprocess.check_output(['git','cat-file','blob',q['actual_observer']+':app/hybrid_water/daily_coupling.py'],cwd=R);assert external['source_sha256'] in {H(source),H(source.replace(b'\n',b'\r\n'))}
    assert all(actual['receipt'][key]==value for key,value in old['receipt'].items() if key not in ('revision','coupling'))
   transactions.append(dict(host='Windows-'+opt,kind=kind,actual_model_producer=q['actual_model_producer'],actual_public_observer=q['actual_observer'],actual_BUILD_sha256=q['actual_BUILD_sha256'],original_public_result_sha256=H(qraw),exact_complete_native_endpoint=True,public_endpoints=8,one_day_interface_trials=4,accepted_public_days=2))
  for opt,kind in [('O0','water'),('O2','cde')]:
   arc=Archive(proof,f'SWKMEAN67_UBUNTU_{opt}_ORIGINAL_EVENT_CACHE_C_ARTIFACT_V3',stack)
   with zipfile.ZipFile(io.BytesIO(arc.get(kind+'-profile/trajectory/accepted-column-1-day-2.zip'))) as z:good=z.read('macro.bin')
   records.append(dict(host='Ubuntu-'+opt,kind=kind,**controls(arc,kind+'-footer-controls',good),**caches(arc,kind+'-cache-controls',good)))
   for name in arc.names:arc.get(name)
  jobs=[n for n in pub.names if n.startswith('original-HTTP-and-operational-records/SWKMEAN67_JOB_') and n.endswith('.log')];assert len(jobs)==2
  for name in jobs:assert b'TWO_SELECTED_UBUNTU_SNOW67_EVENT_CACHE_NATIVE_COLD_AND_PUBLIC_ENDPOINT_INTERFACES_PASS_NOT_ADMITTED' in pub.get(name)
 q=dict(status='INDEPENDENT_ORIGINAL_SNOW67_FOUR_HOST_COMPILED_PUBLIC_FOOTER_CACHE_ROOT_AND_WINDOWS_TRANSACTIONS_PASS',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),actual_data=a.data,actual_reader_sha256=H(Path(__file__).read_bytes()),controls=records,transactions=transactions,compiled_footer_refusals=116,public_early_footer_refusals=116,compiled_cache_or_root_refusals=28,public_endpoints=16,one_day_public_interface_trials=8,accepted_public_days=4,original_successful_Ubuntu_HTTP_logs=2,compiler_executions=0,model_executions=0,original_roles_or_payloads_rewritten=False,canonical_admission=False);a.output.write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],flush=True)


if __name__=='__main__':main()
