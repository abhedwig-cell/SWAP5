"""Read exact Windows current reader, physical endpoints and whole public refusal bytes."""
from contextlib import ExitStack
import hashlib,io,json,struct,zipfile
from analytical_hydraulic_archives import Archive
from active_tillage43_host_science import crc64
from active_tillage43 import immutable_reader_checks
SHA=lambda b:hashlib.sha256(b).hexdigest()

def controls(proof):
 with ExitStack() as stack:
  reader=Archive(proof,'TILLAGE43_CURRENT_READER_CONTROLS_AND_ORIGINAL_GAP_RAW_V1',stack);public=Archive(proof,'TILLAGE43_PUBLIC_TRANSACTIONS_SOURCE_BRIDGES_AND_PREFLIGHT_DISCOVERY_RAW_V1',stack)
  report=json.loads(reader.get('evidence/tillage43-deep-current-readers-v1/RESULT.json'));assert report['status']=='CURRENT_COMPILED_DEEP_NATIVE_REFUSALS_GENUINE_TRANSITIONS_AND_SOURCE_INVERSE_PASS';assert len(report['contexts'])==6
  results=[]
  for opt in ('O0','O2'):
   old=Archive(proof,'TILLAGE43_WINDOWS_'+opt+'_HOST_COHORT_RAW_V1',stack)
   roots=sorted([(k.replace('\\','/'),v) for k,v in old.record['origins'].items()],key=lambda v:len(v[0]),reverse=True)
   def mapped(path):
    value=str(path).replace('\\','/')
    for a,b in roots:
     if value==a or value.startswith(a+'/'):return b+value[len(a):]
    raise ValueError('Unmapped retained original Windows path')
   batch=json.loads(old.get('evidence/tillage43-host-cohort-'+opt+'-v1/BATCH.json'))
   for case in ('mild-single','mild-future-event','model3-redist1-repeat'):
    item=next(v for v in report['contexts'] if v['optimization']==opt and v['case']==case);base='evidence/tillage43-deep-current-readers-v1/'+opt+'-'+case;assert item['generated_physical_source_inverse_exact'] and item['changed_generated_files']==['hybrid_tillage_process_state.f90']
    build='work/tillage43-guard-cohort-'+opt+'-v1/'+case+'/bundle/';meta=json.loads(reader.get(build+'BUILD.json'));assert SHA(reader.get(build+'BUILD.json'))==item['actual_reader_BUILD_sha256']
    for role,digest in meta['executable_sha256'].items():assert SHA(reader.get(build+'day_'+role+'.exe'))==digest
    for control in item['controls']:
     root=base+'/'+control['role'];raw=reader.get(root+'/origin/macro.bin');assert SHA(raw)==control['sha256'];stdout=reader.get(root+'/donor.stdout');stderr=reader.get(root+'/donor.stderr');positive=control['role'].startswith('genuine');assert positive==control['compiled_ready'] and b'HYBRID_DAY_RETURN' not in stdout
     total,=struct.unpack_from('<q',raw,len(raw)-8);part=raw[-total:];assert crc64(part[:-16])==struct.unpack_from('<Q',part,len(part)-16)[0];payload=part[160:-32];assert crc64(payload[136:-8])==struct.unpack_from('<Q',payload,len(payload)-8)[0]
     if positive:assert b'HYBRID_READY' in stdout and control['returncode']==100 and not stderr and control['receipt_refusal'] is None
     else:assert b'HYBRID_READY' not in stdout and b'ERROR STOP' in stderr and control['returncode'] not in (0,100) and control['receipt_refusal']
    native_before=reader.get(base+'/genuine-before/origin/macro.bin');assert reader.get(base+'/genuine-after/origin/macro.bin')==native_before
    bitem=next(v for v in batch['contexts'] if v['case']==case)
    original_build=mapped(bitem['bundle'])+'/'
    changed=[]
    for name,digest in meta['identity']['donor_generated'].items():
     before=old.get(original_build+name);after=reader.get(build+name);assert SHA(after)==digest
     if before==after:continue
     assert name=='hybrid_tillage_process_state.f90'
     value=after.decode().replace('::state,configured','::state')
     inserted=" call hybrid_tillage_capture_coupled(binding,configured,ok)\n if(.not.ok.or.configured%phase/=1)error stop 'Missing original immutable tillage reader context'\n"+immutable_reader_checks()+'\n'
     inserted=inserted.replace('\n','\r\n');assert inserted in value and value.replace(inserted,'').encode()==before;changed.append(name)
    assert changed==['hybrid_tillage_process_state.f90']
    runtime=json.loads(old.get(mapped(bitem['runtime'])+'/RESULT.json'));warm=mapped(runtime['reused_actual_warm_profile']['path']) if runtime.get('reused_actual_warm_profile') else mapped(bitem['runtime'])
    with zipfile.ZipFile(io.BytesIO(old.get(warm+'/trajectory/accepted-column-1-day-'+str(item['day'])+'.zip'))) as z:assert z.read('macro.bin')==native_before
    prefix='evidence/tillage43-current-public-'+opt+'-'+case+'-v2';q=json.loads(public.get(prefix+'/RESULT.json'));assert q['status']=='CURRENT_TILLAGE_PUBLIC_DISCARD_EXACT_REPLAY_ACCEPT_AND_DISK_RECOVERY_PASS' and q['actual_current_reader_BUILD_sha256']==item['actual_reader_BUILD_sha256']
    assert all(q[k] for k in ('discard_no_state_advance','replay_exact','accept_exact','recovered_following_day_exact'))
    for member,day in [(prefix+'/external/accepted-column-1-day-1.zip',1),(prefix+'/recovered/trial-1/accepted-column-1-day-2.zip',2)]:
     with zipfile.ZipFile(io.BytesIO(public.get(member))) as a,zipfile.ZipFile(io.BytesIO(old.get(warm+'/trajectory/accepted-column-1-day-'+str(day)+'.zip'))) as b:
      for name in ('macro.bin','result.end'):assert a.read(name)==b.read(name)
    refusal='evidence/tillage43-whole-public-refusals-'+opt+'-'+case+'-v2';bad=json.loads(public.get(refusal+'/RESULT.json'));assert bad['status']=='WHOLE_PUBLIC_RECOVERY_REFUSES_SELF_CONSISTENT_NATIVE_FORGERIES_BEFORE_MODEL_LAUNCH' and bad['model_process_attempts']==[] and bad['physical_model_days']==0
    assert bad['actual_origin_sha256']==SHA(public.get(prefix+'/external/accepted-column-1-day-1.zip')) and len(bad['controls'])==3
    for c in bad['controls']:
     raw=public.get(refusal+'/'+c['role']+'.zip');assert SHA(raw)==c['forged_zip_sha256']
     with zipfile.ZipFile(io.BytesIO(raw)) as z:
      manifest=json.loads(z.read('checkpoint.json'));value=z.read('macro.bin');assert SHA(value)==manifest['files']['macro.bin']==c['mutant_native_sha256']
     assert c['error']
    results.append(dict(optimization=opt,case=case,compiled_genuine_transitions=2,compiled_native_refusals=len(item['controls'])-2,complete_public_native_endpoints=2,public_interface_endpoints=4,whole_public_refusals_before_model_processes=3,original_native_producer=runtime['actual_binary_producer_source'],actual_reader_producer=item['actual_reader_source']))
  assert sum(v['compiled_native_refusals'] for v in results)==62
  return dict(status='SIX_WINDOWS_CURRENT_READERS_EXACT_NATIVE_PUBLIC_ENDPOINTS_AND_EARLY_WHOLE_ORIGIN_REFUSALS_INDEPENDENT_PASS',contexts=results,compiled_native_refusals=62,public_endpoints=24,whole_public_refusals=18,compiler_executions=0,model_executions=0)
