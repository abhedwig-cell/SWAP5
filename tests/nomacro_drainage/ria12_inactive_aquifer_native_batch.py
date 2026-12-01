"""Fresh current two-day programs/checkpoints; compare untouched admitted prefixes."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,io,json,subprocess,sys,time,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_inactive_aquifer_inputs import PARENT,EXPECTED
from ria12_inactive_aquifer_preflight import archive_identity,locations
from ria12_inactive_aquifer_accepted_prefixes import capsule,original as original_archive
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for name in ['inputs','reference-work','build-root','output','oracle','preflight']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--platform',choices=['Windows','Ubuntu'],required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--baseline-source');a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 manifest_raw=(a.inputs/'SOURCE.json').read_bytes();manifest=json.loads(manifest_raw)
 assert manifest['actual_admitted_parent']==PARENT and len(manifest['records'])==24
 selected=[v for v in manifest['records'] if v['selected_short_native_discriminator']];assert len(selected)==12
 preflight_raw=(a.preflight/'RESULT.json').read_bytes();preflight=json.loads(preflight_raw)
 assert preflight['status'] in ['TWENTY_FOUR_LITERAL_INACTIVE_CARD_DOMAINS_AND48_CURRENT_PROGRAM_SDK_CLOSURES_PASS_ACTIVE_CDE_STILL_REFUSED','TWENTY_FOUR_LITERAL_INACTIVE_CARD_DOMAINS_CURRENT_PROGRAM_SDK_CLOSURES_PASS_ACTIVE_CDE_STILL_REFUSED']
 assert preflight.get('platform','Windows')==a.platform and preflight['actual_input_SOURCE_sha256']==SHA(manifest_raw)
 assert not git('diff','--name-only',preflight['actual_source'],head,'--','app','src','tools','reference')
 emissions={(v['case'],v['variant'],v['optimization']):v for v in preflight['contexts']}
 assert a.build_root.is_dir() and not any(a.build_root.iterdir());a.output.mkdir()
 q=dict(status='RUNNING_FRESH_CURRENT_INACTIVE_AQUIFER_CARD_NATIVE_QUALIFICATION',actual_source=head,platform=a.platform,optimization=a.optimization,actual_controller_sha256=SHA(Path(__file__).read_bytes()),actual_input_SOURCE_sha256=SHA(manifest_raw),actual_source_preflight_sha256=SHA(preflight_raw),contexts=[],selected_primary_days=24,old_full35_periods_selected=0,old_BUILD_or_checkpoint_envelope_rebound=False,canonical_admission=False)
 save=lambda:(a.output/'BATCH.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());save();started=time.perf_counter()
 def run(script,args,label):
  command=[sys.executable,'-B',str(R/'tests/nomacro_drainage'/script),*map(str,args)]
  with (a.output/(label+'.stdout.txt')).open('xb') as stdout,(a.output/(label+'.stderr.txt')).open('xb') as stderr:
   child=subprocess.run(command,cwd=R,stdout=stdout,stderr=stderr,timeout=420)
  child.check_returncode()
 transport_stack=ExitStack()
 try:
  proof=GitArchiveSource(R,PARENT)
  transport=capsule(a.baseline_source,transport_stack)
  for stem in EXPECTED:
   with ExitStack() as stack:
    actual_stem,digest=archive_identity(stem,a.platform,a.optimization)
    old=original_archive(proof,actual_stem,stack,transport);assert old.record['sha256']==digest;addresses=locations(old,a.platform)
    for item in selected:
     if item['actual_immutable_input_archive']!=stem:continue
     case=item['case'];variant=item['variant'];inputs=a.inputs/variant/case;profile=a.output/case;build=a.build_root/case/'bundle';address=addresses[case]
     for name,record in item['files'].items():assert SHA((inputs/name).read_bytes())==record['actual_sha256']
     old_raw=old.get(address['archive_profile']+'/RESULT.json');accepted=json.loads(old_raw)
     assert accepted['days']==35 and accepted['case']==case
     assert dict(accepted['input_inventory'])=={name:record['original_sha256'] for name,record in item['files'].items()}
     run('implicit_ria12_runtime.py',['--input',inputs,'--reference-work',a.reference_work,'--build-root',a.build_root/case,'--output',profile,'--optimization',a.optimization,'--days',2,'--time-step-policy',item['declared_time_policy']],case+'-runtime')
     raw=(profile/'RESULT.json').read_bytes();fresh=json.loads(raw)
     assert fresh['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
     assert fresh['days']==2 and len(fresh['cold'])==1 and fresh['selected']==accepted['selected']
     assert fresh['actual_source']==fresh['actual_binary_producer_source']==head
     assert dict(fresh['input_inventory'])=={name:record['actual_sha256'] for name,record in item['files'].items()}
     build_raw=(build/'BUILD.json').read_bytes();assert SHA(build_raw)==fresh['actual_BUILD_sha256'];meta=json.loads(build_raw)
     emission=emissions[(case,variant,a.optimization)]['actual_emission']
     assert meta['identity']['donor_generated']==emission['generated']
     for name,digest in emission['generated'].items():assert SHA((build/name).read_bytes())==digest
     for field,before in [('donor_flags','donor_flags'),('donor_objects','unchanged_donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library')]:assert meta['identity'][field]==emission[before]
     daily=(profile/'trajectory/daily.jsonl').read_bytes();old_daily=old.get(address['archive_profile']+'/trajectory/daily.jsonl')
     assert len(daily.splitlines())==2 and len(old_daily.splitlines())==35 and daily.splitlines()==old_daily.splitlines()[:2]
     native={}
     with zipfile.ZipFile(profile/'trajectory/accepted-column-1-day-2.zip') as current,zipfile.ZipFile(io.BytesIO(old.get(address['archive_profile']+'/trajectory/accepted-column-1-day-2.zip'))) as original:
      for name in ['macro.bin','result.end']:
       value=current.read(name);assert value==original.read(name),'Changed original whole native payload: '+case+' '+name
       native[name]=dict(bytes=len(value),sha256=SHA(value))
     controls=a.output/('native-'+case)
     run('ria12_temperature_routes_native_controls.py',['--profile',profile,'--reference-work',a.reference_work,'--oracle',a.oracle,'--output',controls,'--checkpoint-day',2],case+'-native')
     controlled=json.loads((controls/'RESULT.json').read_bytes())
     assert controlled['status']=='ACTUAL_ACTIVE_RIA_NATIVE_OWN_POSITIVE_ORIGINAL_READER_AND_REFUSALS_PASS_ZERO_MODEL_DAYS'
     assert controlled['actual_binary_producer_source']==head and controlled['actual_BUILD_sha256']==SHA(build_raw)
     original_reader=(controls/'original-reader/original-parameters-and-fixed-cache.bin').read_bytes()
     assert original_reader==old.get(address['archive_native']+'/original-reader/original-parameters-and-fixed-cache.bin')
     q['contexts'].append(dict(case=case,variant=variant,actual_current_binary_producer=head,actual_original_binary_producer=accepted['actual_binary_producer_source'],actual_current_profile_sha256=SHA(raw),actual_original_profile_sha256=SHA(old_raw),actual_current_BUILD_sha256=SHA(build_raw),actual_accepted_archive=actual_stem,actual_accepted_archive_sha256=old.record['sha256'],whole_original_two_day_ledger_exact=True,complete_native_payload_exact=native,current_compiled_native_refusals=len(controlled['refusals']),independent_original_RIA_parameter_and_fixed_cache_dump_exact=True,old_BUILD_or_checkpoint_envelope_rebound=False));save()
     assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
     print('ACTUAL_INACTIVE_CARD_TWO_DAY_COLD_NATIVE_ORIGINAL_PREFIX_PASS',a.platform,a.optimization,variant,case,len(q['contexts']),flush=True)
  assert len(q['contexts'])==12
  q.update(status='TWELVE_FRESH_CURRENT_INACTIVE_AQUIFER_CARD_TWO_DAY_COLD_WHOLE_ORIGINAL_LEDGER_NATIVE_AND_REFUSALS_PASS',actual_primary_days=24,actual_exact_cold_windows=12,actual_native_own_positives=12,actual_compiled_native_refusals=sum(v['current_compiled_native_refusals'] for v in q['contexts']))
 except Exception as error:q.update(status='FAILED_ACTUAL_CURRENT_INACTIVE_AQUIFER_NATIVE_QUALIFICATION_NOT_ADMITTED',error=repr(error));raise
 finally:transport_stack.close();q['seconds']=time.perf_counter()-started;save()
 print(q['status'],a.platform,a.optimization,q['seconds'],flush=True)


if __name__=='__main__':main()
