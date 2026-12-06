"""Read retained original compiled/public refusals and public endpoint bytes."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,io,json,math,struct,subprocess,zipfile
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_snow_boundary69_archive_science import WIN,checkpoint,NORMAL,ArchivePath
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


def caches(a,root,good,kind):
 q=json.loads(a.get(root+'/RESULT.json'));assert q['status']=='ACTUAL_SNOW_BOUNDARY69_COMPILED_CACHE_REFUSALS_AND_FOOTER_RELATIVE_ROOT_READER_PASS_ZERO_MODEL_DAYS' and q['physical_model_days']==q['compiler_executions']==0
 expected=8;assert q['compiled_refusals']==expected and len(q['controls'])==expected+1
 for item in q['controls']:
  prefix=root+'/'+item['role']+'/';raw=a.get(prefix+'origin/macro.bin');stdout=a.get(prefix+'donor.stdout');stderr=a.get(prefix+'donor.stderr');genuine=item['role']=='genuine'
  assert H(raw)==item['native_sha256'] and (b'HYBRID_READY' in stdout)==genuine and b'HYBRID_DAY_RETURN' not in stdout
  if genuine:assert raw==good and item['returncode']==100 and not stderr
  else:assert raw!=good and item['returncode']!=0 and stderr
  if item['role'].startswith('root-'):assert item['root_python_refusal']
 return dict(compiled_cache_or_root_refusals=expected,genuine_cache_initializations=1)


def crop_fields(a,root,profile,build,witness):
 from mean7_snow_boundary69_crop_native_controls import actual_wofost_slots
 original=a.get(profile+'/trajectory/accepted-column-1-day-3.zip')
 with zipfile.ZipFile(io.BytesIO(original)) as z:initial={n:z.read(n) for n in z.namelist()}
 original_manifest=json.loads(initial['checkpoint.json']);meta=json.loads(a.get(build+'/BUILD.json'))
 wrt,lai=struct.unpack('<2d',a.get(witness+'/day-3/original/native-crop-root-temperature-witness.bin')[-16:]);assert wrt>0 and lai>0
 slots,identity=actual_wofost_slots(initial['result.end'],ArchivePath(a,build),meta['identity'],wrt,lai)
 q=json.loads(a.get(root+'/RESULT.json'));assert q['physical_model_days']==q['compiler_executions']==0 and q['actual_native_field_identity']==identity
 assert q['actual_consumer_executable_sha256']==H(a.get(build+'/day_donor.exe'))==meta['executable_sha256']['donor']
 count=0
 for item in q['controls']:
  role=item['role'];prefix=root+'/'+role+'/';stdout=a.get(prefix+'consumer.stdout');stderr=a.get(prefix+'consumer.stderr')
  assert H(stdout)==item['stdout_sha256'] and H(stderr)==item['stderr_sha256'] and b'HYBRID_DAY_RETURN' not in stdout
  raw=a.get(prefix+'actual-consumer-envelope.zip');assert H(raw)==item['actual_envelope_sha256']
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   assert z.testzip() is None;end=z.read('result.end');native=z.read('macro.bin');manifest=json.loads(z.read('checkpoint.json'))
   assert native==initial['macro.bin'] and manifest['binding']==original_manifest['binding'] and manifest['receipt']==original_manifest['receipt']
   assert manifest['files']['result.end']==H(end) and manifest['files']['macro.bin']==H(native)
  genuine=role.startswith('genuine')
  if genuine:assert end==initial['result.end'] and b'HYBRID_READY' in stdout and item['returncode']==100 and not stderr
  else:
   at=slots['WRT' if role=='NaN-WOFOST-WRT' else 'LAI'];assert end[:at]==initial['result.end'][:at] and end[at+8:]==initial['result.end'][at+8:] and math.isnan(struct.unpack_from('<d',end,at)[0])
   assert b'HYBRID_READY' not in stdout and item['returncode']!=0 and b'Nonfinite mean7 crop63 WOFOST state' in stderr;count+=1
 assert count==2 and len(q['controls'])==4
 return dict(compiled_WOFOST_private_field_refusals=count,genuine_private_field_initializations=2)


def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert not a.output.exists();records=[];transactions=[]
 with ExitStack() as stack:
  win=Archive(GitArchiveSource(R,a.data),WIN,stack);roots=json.loads(win.get('ACTUAL_ROOTS_V1.json'));mounts={NORMAL(v):k for k,v in roots.items()}
  def actual(path):
   value=NORMAL(path)
   for prefix,target in sorted(mounts.items(),key=lambda v:-len(v[0])):
    if value.startswith(prefix+'/'):return win.get(target+'/'+value[len(prefix)+1:])
   raise AssertionError('Outside actual immutable archive mounts: '+value)
  inputs=json.loads(win.get('actual-event-inputs/INPUTS.json'));assert len(inputs['cases'])==12
  selected=[(opt,i,'water' if item['kind']=='water' else 'cde',item['crop']) for opt in ('O0','O2') for i,item in enumerate(inputs['cases'])]
  for opt,i,kind,crop in selected:
   profile='actual-Windows-primary-and-native/'+opt+'/c'+str(i);build='actual-Windows-primary-builds/'+opt+'/c'+str(i)+'/bundle';witness=profile+'/native-witness-v1';root='actual-Windows-controls/'+opt+'/c'+str(i)
   raw=win.get(profile+'/trajectory/accepted-column-1-day-2.zip')
   with zipfile.ZipFile(io.BytesIO(raw)) as z:good=z.read('macro.bin')
   record=dict(host='Windows-'+opt,index=i,kind=kind,crop=crop,**controls(win,root+'/footer',good),**caches(win,root+'/cache',good,kind))
   if crop=='wofost':record.update(crop_fields(win,root+'/crop-fields',profile,build,witness))
   records.append(record)
   if opt=='O2':continue
   qraw=win.get(root+'/public/RESULT.json');q=json.loads(qraw)
   assert q['status']=='PUBLIC_SNOW_BOUNDARY69_MEAN7_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS' and q['physical_Fortran_compiler_executions']==0 and q['one_day_physical_trials']==4 and q['public_endpoints']==8 and q['accepted_public_days']==2
   assert q['discard_no_state_advance'] and q['replay_exact'] and q['disk_recovery_following_day_exact'] and q['complete_native_endpoint_exact'] and q['actual_origin_sha256']==H(raw)
   assert q['method_sha256']==H(win.get('actual-methods/working-bytes/mean7_snow_boundary69_public_transactions.py'))
   endpoint=actual(q['actual_public_checkpoint']);warm=win.get(profile+'/trajectory/accepted-column-1-day-4.zip')
   with zipfile.ZipFile(io.BytesIO(endpoint)) as z,zipfile.ZipFile(io.BytesIO(warm)) as other:
    for name in ('macro.bin','result.end'):assert z.read(name)==other.read(name)
    observed=json.loads(z.read('checkpoint.json'));original=json.loads(other.read('checkpoint.json'));external=observed['binding']['external_daily']
    assert {k:v for k,v in observed['binding'].items() if k!='external_daily'}==original['binding'] and observed['receipt']['coupling']['revision']==2
    assert {k:v for k,v in external.items() if k!='source_sha256'}==dict(version=1,coupling_id='mean7-snow-boundary69',forcing='original-project')
    source=subprocess.check_output(['git','cat-file','blob',q['actual_observer']+':app/hybrid_water/daily_coupling.py'],cwd=R)
    assert external['source_sha256'] in {H(source),H(source.replace(b'\n',b'\r\n'))}
    assert all(observed['receipt'][key]==value for key,value in original['receipt'].items() if key not in ('revision','coupling'))
   transactions.append(dict(host='Windows-'+opt,index=i,kind=kind,crop=crop,actual_model_producer=q['actual_model_producer'],actual_public_observer=q['actual_observer'],actual_BUILD_sha256=q['actual_BUILD_sha256'],original_public_result_sha256=H(qraw),exact_complete_native_endpoint=True,public_endpoints=8,one_day_interface_trials=4,accepted_public_days=2))
   print('INDEPENDENT_ACTUAL_CURRENT69_CONTROL_PUBLIC_CONTEXT',opt,i,flush=True)
  for name in win.names:win.get(name)
 assert len(records)==24 and len(transactions)==12
 assert sum(v['compiled_footer_refusals'] for v in records)==696 and sum(v['compiled_cache_or_root_refusals'] for v in records)==192
 assert sum(v.get('compiled_WOFOST_private_field_refusals',0) for v in records)==24
 q=dict(status='INDEPENDENT_ACTUAL_GIT_WINDOWS69_COMPILED_PUBLIC_FOOTER_SNOW_CACHE_ROOT_CROP_FIELDS_AND_PUBLIC_TRANSACTIONS_PASS',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),actual_data=a.data,actual_reader_sha256=H(Path(__file__).read_bytes()),controls=records,transactions=transactions,compiled_footer_refusals=696,public_early_refusals=696,compiled_cache_or_root_refusals=192,compiled_WOFOST_private_field_refusals=24,public_endpoints=96,one_day_public_interface_trials=48,accepted_public_days=24,compiler_executions=0,model_executions=0,original_roles_or_payloads_rewritten=False,canonical_admission=False)
 a.output.write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],flush=True)


if __name__=='__main__':main()
