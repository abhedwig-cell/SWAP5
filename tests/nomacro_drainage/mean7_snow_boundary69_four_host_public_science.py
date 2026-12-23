"""Inherit exact Windows controls and read original Ubuntu refusals/HTTP custody."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,io,json,math,struct,subprocess,zipfile
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_snow_boundary69_archive_science import ArchivePath
from mean7_snow_boundary69_public_archive_science import controls,caches
from mean7_snow_boundary69_four_host_science import inherited_windows
R=Path(__file__).resolve().parents[2]
P='integration/f-ci/nomacro-complete01/'
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCE='9678b479d51e6a29ea1636414c777b532f100448'
HTTP='SWKMEAN69_ORIGINAL_UBUNTU_HTTP_CUSTODY_WINDOWS_INDEPENDENT_READS_AND_OPERATIONAL_SOURCE_ROLES_RAW_V3'

def crop_fields(a,root,profile,build,witness):
 from mean7_snow_boundary69_crop_native_controls import actual_wofost_slots
 original=a.get(profile+'/trajectory/accepted-column-1-day-3.zip')
 with zipfile.ZipFile(io.BytesIO(original)) as z:initial={n:z.read(n) for n in z.namelist()}
 original_manifest=json.loads(initial['checkpoint.json']);meta=json.loads(a.get(build+'/BUILD.json'))
 wrt,lai=struct.unpack('<2d',a.get(witness+'/day-3/original/native-crop-root-temperature-witness.bin')[-16:]);assert wrt>0 and lai>0
 slots,identity=actual_wofost_slots(initial['result.end'],ArchivePath(a,build),meta['identity'],wrt,lai)
 q=json.loads(a.get(root+'/RESULT.json'));assert q['physical_model_days']==q['compiler_executions']==0 and q['actual_native_field_identity']==identity
 assert q['actual_consumer_executable_sha256']==H(a.get(build+'/day_donor'))==meta['executable_sha256']['donor']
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
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert not a.output.exists()
 methods=['tests/nomacro_drainage/'+n for n in ('mean7_snow_boundary69_public_archive_science.py','mean7_snow_boundary69_archive_science.py','mean7_snow_boundary69_native_science.py','mean7_snow_boundary69_crop_native_controls.py','mean7_snow67_temperature_law.py','coefficient55_checkpoint_science.py')]
 win,inheritance=inherited_windows(a.data,'SWKMEAN69_WINDOWS_INDEPENDENT_ACTUAL_GIT_PUBLIC_CONTROLS_V1.json',methods)
 records=list(win['controls']);assert len(records)==24 and len(win['transactions'])==12
 with ExitStack() as stack:
  proof=GitArchiveSource(R,a.data);http=Archive(proof,HTTP,stack)
  for opt in ('O0','O2'):
   arc=Archive(proof,'SWKMEAN69_UBUNTU_'+opt+'_ORIGINAL_EVENT_CACHE_C_ARTIFACT_V3',stack)
   manifest=json.loads(arc.get('inputs/INPUTS.json'));assert len(manifest['cases'])==12
   for i,item in enumerate(manifest['cases']):
    kind='water' if item['kind']=='water' else 'cde';crop=item['crop'];stem=kind+'-'+crop+'-b'+str(item['bottom'])
    profile=stem+'-profile';build='builds/'+stem+'/bundle';witness=stem+'-native'
    with zipfile.ZipFile(io.BytesIO(arc.get(profile+'/trajectory/accepted-column-1-day-2.zip'))) as z:good=z.read('macro.bin')
    row=dict(host='Ubuntu-'+opt,index=i,bottom=item['bottom'],kind=kind,crop=crop,**controls(arc,stem+'-footer-controls',good),**caches(arc,stem+'-cache-controls',good,kind))
    if crop=='wofost':row.update(crop_fields(arc,stem+'-crop-field-controls',profile,build,witness))
    records.append(row)
    print('INDEPENDENT_ORIGINAL_UBUNTU69_REFUSAL_CONTEXT',opt,i,kind,crop,flush=True)
   api=json.loads(http.get('original-HTTP-and-operational-records/SWKMEAN69_RUN_47603902298_ARTIFACTS_ORIGINAL_HTTP_API_V3.json'))
   matches=[v for v in api['artifacts'] if v['id']==arc.record['original_artifact_id']];assert len(matches)==1;item=matches[0]
   assert item['digest']=='sha256:'+arc.record['sha256'] and item['size_in_bytes']==arc.record['bytes'] and item['workflow_run']['head_sha']==SOURCE
   for name in arc.names:arc.get(name)
  run=json.loads(http.get('original-HTTP-and-operational-records/SWKMEAN69_RUN_47603902298_ORIGINAL_HTTP_API_V3.json'));assert run['id']==47603902298 and run['head_sha']==SOURCE and run['status']=='completed' and run['conclusion']=='success'
  jobs=json.loads(http.get('original-HTTP-and-operational-records/SWKMEAN69_RUN_47603902298_JOBS_ORIGINAL_HTTP_API_V3.json'))['jobs'];assert len(jobs)==2
  role=json.loads(http.get('ACTUAL_ORIGINAL_UBUNTU_C_SOURCE_ARTIFACT_AND_HTTP_ROLES_V3.json'));assert role['actual_original_source']==SOURCE and len(role['original_HTTP_logs'])==2
  for job in jobs:
   assert job['head_sha']==SOURCE and job['conclusion']=='success' and job['status']=='completed'
   record=next(v for v in role['original_HTTP_logs'] if v['job_id']==job['id']);raw=http.get('original-HTTP-and-operational-records/'+record['original_HTTP_log'])
   assert H(raw)==record['sha256'] and len(raw)==record['bytes'] and record['original_HTTP_bytes'] and record['normalized'] is False
   assert SOURCE.encode() in raw and b'TWELVE_SELECTED_UBUNTU_SNOW_BOUNDARY69_JOINT_NATIVE_COLD_AND_CURRENT_REFUSALS_PASS_ARCHIVE_SCIENCE_PENDING' in raw
  for name in http.names:http.get(name)
 assert len(records)==48 and sum(v['compiled_footer_refusals'] for v in records)==1392
 assert sum(v['compiled_cache_or_root_refusals'] for v in records)==384 and sum(v.get('compiled_WOFOST_private_field_refusals',0) for v in records)==48
 q=dict(status='FOUR_HOST69_ORIGINAL_COMPILED_PUBLIC_FOOTER_SNOW_CACHE_ROOT_CROP_REFUSALS_AND_WINDOWS_TRANSACTIONS_PASS',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),actual_data=a.data,actual_reader_sha256=H(Path(__file__).read_bytes()),inherited_independent_Windows_B=inheritance,controls=records,transactions=win['transactions'],compiled_footer_refusals=1392,public_early_refusals=1392,compiled_cache_or_root_refusals=384,compiled_WOFOST_private_field_refusals=48,Windows_public_endpoints=96,Windows_one_day_public_interface_trials=48,Windows_accepted_public_days=24,original_successful_Ubuntu_HTTP_logs=2,compiler_executions=0,model_executions=0,old_qualified_periods_reexecuted=0,original_roles_or_payloads_rewritten=False,canonical_admission=False)
 a.output.write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],flush=True)


if __name__=='__main__':main()
