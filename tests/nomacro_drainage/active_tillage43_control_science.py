"""Independent portable compiled refusals, exact source inverses and complete public endpoints."""
from contextlib import ExitStack
import hashlib,io,json,struct,zipfile
from analytical_hydraulic_archives import Archive
from active_tillage43_host_science import crc64
from active_tillage43 import immutable_reader_checks
SHA=lambda b:hashlib.sha256(b).hexdigest()

def controls(proof,opt):
 with ExitStack() as stack:
  current=Archive(proof,'TILLAGE43_UBUNTU_'+opt+'_CURRENT_CONTROLS_ORIGINAL_V1',stack);old=Archive(proof,'TILLAGE43_UBUNTU_'+opt+('_RECOVERY_ORIGINAL_V1' if opt=='O0' else '_FIRST_ORIGINAL_V1'),stack)
  assert current.record['actual_source']=='26f39b35c175b6de36c5763e13ea70a0426ce8b2'
  q=json.loads(current.get('controls/RESULT.json'));assert q['status']=='CURRENT_COMPILED_DEEP_NATIVE_REFUSALS_GENUINE_TRANSITIONS_AND_SOURCE_INVERSE_PASS' and q['compiled_reader_physical_model_days']==0
  assert q['full_qualified_periods_reexecuted']==0 and q['original_accepted_streams_rewritten'] is False
  results=[]
  for item in q['contexts']:
   case=item['case'];prefix='controls/'+opt+'-'+case;build='controls/builds/'+case+'/bundle/';before='builds/'+case+'/bundle/';meta=json.loads(current.get(build+'BUILD.json'));previous=json.loads(old.get(before+'BUILD.json'))
   assert SHA(current.get(build+'BUILD.json'))==item['actual_reader_BUILD_sha256'] and SHA(old.get(before+'BUILD.json'))==item['actual_original_BUILD_sha256']
   for role,digest in meta['executable_sha256'].items():assert SHA(current.get(build+'day_'+role))==digest
   changed=[]
   for name,digest in meta['identity']['donor_generated'].items():
    a,b=old.get(before+name),current.get(build+name);assert SHA(b)==digest
    if a==b:continue
    assert name=='hybrid_tillage_process_state.f90';after=b.decode().replace('::state,configured','::state')
    inserted=" call hybrid_tillage_capture_coupled(binding,configured,ok)\n if(.not.ok.or.configured%phase/=1)error stop 'Missing original immutable tillage reader context'\n"+immutable_reader_checks()+'\n'
    assert inserted in after and after.replace(inserted,'').encode()==a;changed.append(name)
   assert changed==(['hybrid_tillage_process_state.f90'] if opt=='O2' else [])
   checkpoint=old.get('observations/'+case+'-runtime/trajectory/accepted-column-1-day-'+str(item['day'])+'.zip');assert SHA(checkpoint)==item['actual_original_checkpoint_sha256']
   with zipfile.ZipFile(io.BytesIO(checkpoint)) as z:genuine=z.read('macro.bin')
   for control in item['controls']:
    root=prefix+'/'+control['role'];raw=current.get(root+'/origin/macro.bin');assert SHA(raw)==control['sha256'];stdout=current.get(root+'/donor.stdout');stderr=current.get(root+'/donor.stderr');positive=control['role'].startswith('genuine')
    assert positive==control['compiled_ready'] and b'HYBRID_DAY_RETURN' not in stdout
    total,=struct.unpack_from('<q',raw,len(raw)-8);part=raw[-total:];assert crc64(part[:-16])==struct.unpack_from('<Q',part,len(part)-16)[0]
    payload=part[160:-32];assert crc64(payload[136:-8])==struct.unpack_from('<Q',payload,len(payload)-8)[0]
    if positive:assert raw==genuine and b'HYBRID_READY' in stdout and control['returncode']==100 and not stderr and control['receipt_refusal'] is None
    else:assert raw!=genuine and b'HYBRID_READY' not in stdout and b'ERROR STOP' in stderr and control['returncode'] not in (0,100) and control['receipt_refusal']
   public=json.loads(current.get(prefix+'-public/RESULT.json'));assert public['status']=='CURRENT_TILLAGE_PUBLIC_DISCARD_EXACT_REPLAY_ACCEPT_AND_DISK_RECOVERY_PASS' and public['actual_current_reader_BUILD_sha256']==item['actual_reader_BUILD_sha256']
   endpoints=[]
   for member,day in [(prefix+'-public/external/accepted-column-1-day-1.zip',1),(prefix+'-public/recovered/trial-1/accepted-column-1-day-2.zip',2)]:
    raw=current.get(member);expected=old.get('observations/'+case+'-runtime/trajectory/accepted-column-1-day-'+str(day)+'.zip')
    with zipfile.ZipFile(io.BytesIO(raw)) as a,zipfile.ZipFile(io.BytesIO(expected)) as b:
     for name in ('macro.bin','result.end'):assert a.read(name)==b.read(name)
    endpoints.append(dict(day=day,complete_native_and_result_bytes_exact_to_original_host=True))
   assert all(public[k] for k in ('discard_no_state_advance','replay_exact','accept_exact','recovered_following_day_exact'))
   results.append(dict(case=case,actual_original_native_producer=item['actual_original_native_producer'],reader_source_inverse=True,compiled_positive_controls=2,compiled_native_refusals=len(item['controls'])-2,public_endpoints=4,complete_native_endpoints=endpoints))
  assert len(results)==3 and sum(v['compiled_native_refusals'] for v in results)==31
  return dict(status='ORIGINAL_PORTABLE_READER_SOURCE_INVERSES_DEEP_REFUSALS_AND_COMPLETE_PUBLIC_ENDPOINTS_INDEPENDENT_PASS',optimization=opt,contexts=results,compiled_native_refusals=31,compiled_genuine_transitions=6,public_endpoints=12,model_executions=0,compiler_executions=0,original_reader_source=current.record['actual_source'],early_current_public_preflight_is_separate=True)
