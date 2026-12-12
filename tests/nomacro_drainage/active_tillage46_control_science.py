"""Read compiled/public controls independently from literal retained raw bytes."""
from contextlib import ExitStack
import hashlib,io,json,struct,zipfile
from optional_selector33_archives import Archive
from active_tillage46_host_science import crc64
SHA=lambda b:hashlib.sha256(b).hexdigest()

def windows_path(store,path):
 value=str(path).replace('\\','/').rstrip('/')
 roots=sorted([(k.replace('\\','/').rstrip('/'),v) for k,v in store.record['origins'].items()],key=lambda v:len(v[0]),reverse=True)
 for original,target in roots:
  if value==original or value.startswith(original+'/'):return target+value[len(original):]
 raise ValueError('Unmapped retained Windows path: '+value)

def audit(proof,platforms=('Windows','Ubuntu')):
 assert platforms in [('Windows',),('Windows','Ubuntu')]
 records=[]
 with ExitStack() as stack:
  local=Archive(proof,'TILLAGE46_WINDOWS_TARGETED_CONTROLS_RAW_V1',stack)
  for platform in platforms:
   for opt in ('O0','O2'):
    host=Archive(proof,'TILLAGE46_'+('WINDOWS_'+opt+'_HOST_COHORT_RAW_V1' if platform=='Windows' else 'UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1'),stack)
    if platform=='Windows':
     ctl=local;deep='evidence/tillage46-deep-native-controls-'+opt+'-v1';resolve=lambda p:windows_path(host,p)
     batch=json.loads(host.get('evidence/tillage46-host-cohort-'+opt+'-v1/BATCH.json'))
     public=json.loads(local.get('evidence/TILLAGE46_TWENTY_FOUR_WINDOWS_PUBLIC_TRANSITIONS_V1.json'))['contexts']
     early=json.loads(local.get('evidence/TILLAGE46_TWENTY_FOUR_WINDOWS_WHOLE_PUBLIC_REFUSALS_V1.json'))['contexts']
    else:
     ctl=Archive(proof,'TILLAGE46_UBUNTU_'+opt+'_CONTROLS_ORIGINAL_V1',stack);deep='deep';prefix='/home/runner/work/_temp/tillage46/'
     def resolve(p):
      assert str(p).startswith(prefix);return str(p).removeprefix(prefix)
     batch=json.loads(host.get('observations/BATCH.json'));public=early=None
    native=json.loads(ctl.get(deep+'/RESULT.json'));cases=[v for v in native['contexts'] if v['optimization']==opt];assert len(cases)==12
    for item in cases:
     case,day=item['case'],item['day'];entry=next(v for v in batch['contexts'] if v['case']==case)
     build=resolve(entry['bundle']);runtime=resolve(entry['runtime']);original=json.loads(host.get(runtime+'/RESULT.json'));warm=resolve(original['reused_actual_warm_profile']['path']) if original.get('reused_actual_warm_profile') else runtime
     assert item['actual_binary_producer']==entry['actual_binary_producer']
     assert item['actual_BUILD_sha256']==SHA(host.get(build+'/BUILD.json'))==entry['actual_BUILD_sha256']
     original_zip=host.get(warm+'/trajectory/accepted-column-1-day-'+str(day)+'.zip');assert SHA(original_zip)==item['actual_original_checkpoint_sha256']
     with zipfile.ZipFile(io.BytesIO(original_zip)) as z:genuine=z.read('macro.bin')
     base=deep+'/'+opt+'-'+case+'-day'+str(day)
     for c in item['controls']:
      root=base+'/'+c['role'];raw=ctl.get(root+'/origin/macro.bin');assert SHA(raw)==c['sha256']
      stdout,stderr=ctl.get(root+'/donor.stdout'),ctl.get(root+'/donor.stderr');positive=c['role'].startswith('genuine')
      total,=struct.unpack_from('<q',raw,len(raw)-8);part=raw[-total:];payload=part[160:-32]
      assert crc64(part[:-16])==struct.unpack_from('<Q',part,len(part)-16)[0] and crc64(payload[136:-8])==struct.unpack_from('<Q',payload,len(payload)-8)[0]
      assert b'HYBRID_DAY_RETURN' not in stdout and c['ready']==positive
      if positive:assert raw==genuine and b'HYBRID_READY' in stdout and c['returncode']==100 and not stderr and c['receipt_refusal'] is None
      else:assert raw!=genuine and b'HYBRID_READY' not in stdout and b'ERROR STOP' in stderr and c['returncode'] not in (0,100) and c['receipt_refusal']
     records.append(dict(platform=platform,optimization=opt,case=case,day=day,compiled_native_refusals=len(item['controls'])-2))
    for case,origin_day in [(f'model{m}-redist{r}-horizons{h}'+('-future' if future else ''),d) for h in (3,4,5) for m,r,future,d in [(1,2,False,14),(3,1,False,14),(3,1,False,28),(3,2,True,5)]]:
     entry=next(v for v in batch['contexts'] if v['case']==case);runtime=resolve(entry['runtime']);original=json.loads(host.get(runtime+'/RESULT.json'));warm=resolve(original['reused_actual_warm_profile']['path']) if original.get('reused_actual_warm_profile') else runtime
     if platform=='Windows':
      p=next(v for v in public if v['optimization']==opt and v['case']==case and v['origin_day']==origin_day);base=windows_path(ctl,p['actual_output'])
      badbase='evidence/tillage46-public-refusals-'+opt+'-'+case+'-day'+str(origin_day+1)+'-v1'
     else:base=case+'-day'+str(origin_day)+'-public';badbase=case+'-day'+str(origin_day+1)+'-preflight'
     q=json.loads(ctl.get(base+'/RESULT.json'));assert q['status']=='CURRENT_UNIFORM_HORIZON_TILLAGE_PUBLIC_DISCARD_EXACT_REPLAY_ACCEPT_AND_DISK_RECOVERY_PASS'
     assert q['public_endpoints']==4 and q['origin_day']==origin_day and q['full_qualified_periods_reexecuted']==q['compiler_executions']==0 and q['original_checkpoint_or_BUILD_rebound'] is False
     assert q['actual_current_reader_BUILD_sha256']==entry['actual_BUILD_sha256']==q['actual_original_comparison_BUILD_sha256']
     assert all(q[k] for k in ('discard_no_state_advance','replay_exact','accept_exact','recovered_following_day_exact'))
     assert q['original_origin_sha256']==SHA(host.get(warm+'/trajectory/accepted-column-1-day-'+str(origin_day)+'.zip'))
     for folder,day in [('external/trial-1',origin_day+1),('external/trial-2',origin_day+1),('external',origin_day+1),('recovered/trial-1',origin_day+2)]:
      name='accepted-column-1-day-'+str(day)+'.zip'
      with zipfile.ZipFile(io.BytesIO(ctl.get(base+'/'+folder+'/'+name))) as a,zipfile.ZipFile(io.BytesIO(host.get(warm+'/trajectory/'+name))) as b:
       for key in ('macro.bin','result.end'):assert a.read(key)==b.read(key)
     bad=json.loads(ctl.get(badbase+'/RESULT.json'));assert bad['model_process_attempts']==[] and bad['physical_model_days']==0 and bad['genuine_initial_reader_accepted'] and bad['adopt_native']
     assert bad['actual_origin_sha256']==SHA(host.get(warm+'/trajectory/accepted-column-1-day-'+str(origin_day+1)+'.zip')) and len(bad['controls'])==3
     for c in bad['controls']:
      raw=ctl.get(badbase+'/'+c['role']+'.zip');assert SHA(raw)==c['forged_zip_sha256'] and c['error']
      with zipfile.ZipFile(io.BytesIO(raw)) as z:
       value=z.read('macro.bin');manifest=json.loads(z.read('checkpoint.json'));assert SHA(value)==manifest['files']['macro.bin']==c['mutant_native_sha256']
  bridge=json.loads(local.get('evidence/TILLAGE46_TWENTY_EIGHT_PRIOR_HORIZON_SOURCE_BRIDGES_V1.json'));assert len(bridge['contexts'])==28 and bridge['compiler_executions']==bridge['model_executions']==0
  prior_stores={};prior_batches={}
  for c in bridge['contexts']:
   opt,case=c['optimization'],c['case'];prior=c['prior_batch'];key=(prior,opt);emission=c['actual_emission']
   if key not in prior_stores:
    prior_stores[key]=Archive(proof,'TILLAGE'+str(prior)+'_WINDOWS_'+opt+'_HOST_COHORT_RAW_V1',stack)
    prior_batches[key]=json.loads(prior_stores[key].get('evidence/tillage'+str(prior)+'-host-cohort-'+opt+'-v1/BATCH.json'))
   prior_store=prior_stores[key];entry=next(v for v in prior_batches[key]['contexts'] if v['case']==case);prefix=windows_path(prior_store,entry['bundle'])+'/'
   meta=json.loads(prior_store.get(prefix+'BUILD.json'));assert c['actual_qualified_reader_source']==entry['actual_binary_producer']
   assert c['actual_original_BUILD_sha256']==SHA(prior_store.get(prefix+'BUILD.json')) and emission['generated']==meta['identity']['donor_generated'] and emission['actual_head']==c['actual_current_source']
   for name,digest in emission['generated'].items():
    raw=local.get('work/tillage46-prior-horizon-source-bridge-v1/'+str(prior)+'-'+case+'-'+opt+'/'+name);assert SHA(raw)==digest and raw==prior_store.get(prefix+name)
   for current,old in [('donor_flags','donor_flags'),('unchanged_donor_objects','donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library')]:assert emission[current]==meta['identity'][old]
 assert len(records)==24*len(platforms) and sum(v['compiled_native_refusals'] for v in records)==252*len(platforms)
 return dict(status='GENUINE_UNIFORM_HORIZON_NATIVE_PUBLIC_PREFLIGHT_AND_TWENTY_EIGHT_UNCHANGED_PRIOR_HORIZON_PROGRAMS_PASS',platforms=list(platforms),native_contexts=records,compiled_native_refusals=252*len(platforms),public_interface_endpoints=96*len(platforms),early_whole_public_refusals=72*len(platforms),unchanged_prior_horizon_programs=28,compiler_executions=0,model_executions=0,full_qualified_periods_reexecuted=0)
