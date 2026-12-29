"""Independent genuine old-native adoption and current early public refusal evidence."""
from contextlib import ExitStack
import hashlib,io,json,struct,zipfile
from analytical_hydraulic_archives import Archive
from active_tillage43_host_science import crc64
SHA=lambda b:hashlib.sha256(b).hexdigest()

def audit(proof,opt):
 with ExitStack() as stack:
  current=Archive(proof,'TILLAGE43_UBUNTU_'+opt+'_EARLY_PREFLIGHT_ORIGINAL_V1',stack);old=Archive(proof,'TILLAGE43_UBUNTU_'+opt+'_CURRENT_CONTROLS_ORIGINAL_V1',stack)
  q=json.loads(current.get('RESULT.json'));assert q['status']=='THREE_GENUINE_NATIVE_ADOPTIONS_AND_NINE_WHOLE_PUBLIC_REFUSALS_BEFORE_ANY_MODEL_PROCESS_PASS'
  assert q['physical_model_days']==q['model_processes_started']==q['qualified_model_periods_reexecuted']==0 and q['old_SOURCE_BUILD_or_native_rebound'] is False
  results=[]
  for item in q['contexts']:
   case=item['case'];r=item['result'];assert item['actual_original_archive_sha256']==old.record['sha256'] and item['actual_original_reader_source']=='26f39b35c175b6de36c5763e13ea70a0426ce8b2'
   assert r['status']=='WHOLE_PUBLIC_RECOVERY_REFUSES_SELF_CONSISTENT_NATIVE_FORGERIES_BEFORE_MODEL_LAUNCH' and r['genuine_initial_reader_accepted'] and r['adopt_native']
   assert r['physical_model_days']==0 and not r['model_process_attempts'] and r['original_accepted_stream_unchanged']
   original=old.get('controls/'+opt+'-'+case+'-public/external/trial-2/accepted-column-1-day-1.zip');assert SHA(original)==r['actual_origin_sha256']
   with zipfile.ZipFile(io.BytesIO(original)) as z:
    macro=z.read('macro.bin');end=z.read('result.end');manifest=json.loads(z.read('checkpoint.json'))
   assert current.get(case+'/genuine-initial-reader/verified-initial-origin/macro.bin')==macro and current.get(case+'/genuine-initial-reader/verified-initial-origin/result.end')==end
   assert {v['role'] for v in r['controls']}=={'forcing-memory','stale-clock','truncated-native'}
   for c in r['controls']:
    raw=current.get(case+'/'+c['role']+'.zip');assert SHA(raw)==c['forged_zip_sha256'] and c['error']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
     m=json.loads(z.read('checkpoint.json'));value=z.read('macro.bin');assert m['binding']==manifest['binding'] and m['receipt']==manifest['receipt'] and z.read('result.end')==end
     assert SHA(value)==m['files']['macro.bin']==c['mutant_native_sha256'] and value!=macro
    if c['role']=='truncated-native':assert value==macro[:-1]
    else:
     total,=struct.unpack_from('<q',value,len(value)-8);part=value[-total:];assert crc64(part[:-16])==struct.unpack_from('<Q',part,len(part)-16)[0]
   results.append(dict(case=case,genuine_original_native_accepted_before_any_model_process=True,whole_self_consistent_public_forgeries_refused=3,original_reader_source=item['actual_original_reader_source']))
  assert len(results)==3
  return dict(status='THREE_ORIGINAL_NATIVE_ADOPTIONS_AND_NINE_EARLY_PUBLIC_NATIVE_REFUSALS_INDEPENDENT_PASS',optimization=opt,contexts=results,refusals=9,model_processes=0,model_executions=0,compiler_executions=0,original_reader_source='26f39b35c175b6de36c5763e13ea70a0426ce8b2',actual_current_preflight_source=q['actual_observer'])
