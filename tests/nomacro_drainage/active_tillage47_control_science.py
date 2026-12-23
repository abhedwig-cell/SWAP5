"""Independent retained-byte audit of original producers and corrected readers."""
from contextlib import ExitStack
import hashlib,io,json,struct,zipfile,subprocess
from pathlib import Path
from optional_selector33_archives import Archive
from active_tillage46_control_science import windows_path
from active_tillage47_host_science import crc64
SHA=lambda b:hashlib.sha256(b).hexdigest()
R=Path(__file__).resolve().parents[2]
_SOURCES={}

def source_identity(meta,source):
 identity=meta['identity'];assert meta['binding']['build']==identity
 fields=[(identity[key],'app/hybrid_water/'+name) for key,name in [('host','daily_host.py'),('driver','main.f90'),('adapter','donor_adapter.f90')]]
 fields += [(identity['active_tillage43']['source_sha256'],'app/hybrid_water/active_tillage43.py')]+[(digest,name) for name,digest in identity['kernel_sources']]
 for digest,name in fields:
  key=(source,name)
  if key not in _SOURCES:_SOURCES[key]=subprocess.check_output(['git','show',source+':'+name],cwd=R)
  raw=_SOURCES[key];assert digest in (SHA(raw),SHA(raw.replace(b'\n',b'\r\n'))),(source,name)

def checkpoint(raw):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None
  files={name:z.read(name) for name in z.namelist()};manifest=json.loads(files['checkpoint.json'])
  for name,digest in manifest['files'].items():assert SHA(files[name])==digest
 return files,manifest

def inverse(previous,current):
 if previous==current:return False
 lines=current.splitlines(keepends=True);count=0
 for i,line in enumerate(lines):
  if b"error stop 'Changed immutable tillage event dates'" in line:
   assert line.count(b'Ntill+1)')==2
   lines[i]=line.replace(b'Ntill+1)',b'Ntill)');count+=1
 assert count==2 and b''.join(lines)==previous
 return True

def reader(host,old_prefix,ctl,new_prefix):
 before_raw=host.get(old_prefix+'/BUILD.json');after_raw=ctl.get(new_prefix+'/BUILD.json');before=json.loads(before_raw);after=json.loads(after_raw)
 assert before['inputs']==after['inputs'] and before['binding']!=after['binding']
 changed=[]
 for name,digest in before['identity']['donor_generated'].items():
  original=host.get(old_prefix+'/'+name);current=ctl.get(new_prefix+'/'+name)
  assert SHA(original)==digest and SHA(current)==after['identity']['donor_generated'][name]
  if inverse(original,current):assert name=='hybrid_tillage_process_state.f90';changed.append(name)
 assert changed==['hybrid_tillage_process_state.f90']
 for role,digest in after['executable_sha256'].items():
  names=[new_prefix+'/day_'+role+suffix for suffix in ('','.exe')];names=[name for name in names if name in ctl.names]
  assert len(names)==1 and SHA(ctl.get(names[0]))==digest
 return before,after,SHA(before_raw),SHA(after_raw)

def discovery(proof):
 """Preserve the accepted pre-fix mutant and independently check the correction."""
 with ExitStack() as stack:
  failed=Archive(proof,'TILLAGE47_CALENDAR_GUARD_DISCOVERY_AND_FIRST_CORRECTED_READER_RAW_V1',stack)
  current=Archive(proof,'TILLAGE47_WINDOWS_CURRENT_READER_CONTROLS_RAW_V2',stack)
  host=Archive(proof,'TILLAGE47_WINDOWS_O0_HOST_COHORT_RAW_V1',stack)
  q=json.loads(failed.get('TILLAGE47_CALENDAR_SENTINEL_ACCEPTANCE_DISCOVERY_V1.json'))
  assert q['status']=='GENUINE_CHECKSUM_CONSISTENT_DERIVED_END_SENTINEL_MUTATION_ACCEPTED_BY_PRE_GUARD_READER' and q['actual_binary_producer']=='87160bca06cf45d8dfad686a2cb335b469120916' and q['physical_model_days']==0
  warm='evidence/tillage47-first-host-O0-full35-v1/trajectory/';files,_=checkpoint(host.get(warm+'accepted-column-1-day-6.zip'));genuine=files['macro.bin']
  base='tillage47-deep-native-controls-O0-v1/O0-model1-redist2-calendar-depths3-day6/immutable-end-of-calendar-sentinel';mutant=failed.get(base+'/origin/macro.bin');stdout=failed.get(base+'/donor.stdout');stderr=failed.get(base+'/donor.stderr')
  assert SHA(genuine)==q['original_native_sha256'] and SHA(mutant)==q['mutant_native_sha256'] and SHA(stdout)==q['actual_donor_stdout_sha256'] and SHA(stderr)==q['actual_donor_stderr_sha256']
  assert b'HYBRID_READY' in stdout and b'HYBRID_DAY_RETURN' not in stdout and not stderr
  footer=len(genuine)-struct.unpack_from('<q',genuine,len(genuine)-8)[0];payload=footer+160;_,phase,nl,nn,nc=struct.unpack_from('<5i',genuine,payload+136);assert phase==2;at=payload+164
  for kind,n in [('i',nn),('i',nl),('d',nn),('d',nn),('d',nn),('d',nl),('d',nc*nl),('d',nc*nn),('d',nn),('d',nn),('d',nn),('d',nn),('d',nl),('d',nl)]:at+=(4 if kind=='i' else 8)*n
  private=at+8;ntill,=struct.unpack_from('<i',genuine,private+140);ntypes,=struct.unpack_from('<i',genuine,private+148);assert ntill==7 and ntypes==9
  sentinel=private+176+4*(3*ntill+ntypes)+8*ntill;allowed=set(range(sentinel,sentinel+8))|set(range(len(genuine)-40,len(genuine)-32))|set(range(len(genuine)-16,len(genuine)-8));changes=[i for i,(a,b) in enumerate(zip(genuine,mutant,strict=True)) if a!=b]
  assert changes==q['changed_offsets'] and set(changes)<=allowed and struct.unpack_from('<d',mutant,sentinel)[0]==struct.unpack_from('<d',genuine,sentinel)[0]+1
  for raw in (genuine,mutant):
   part=raw[footer:];body=part[160:-32];assert crc64(part[:-16])==struct.unpack_from('<Q',part,len(part)-16)[0] and crc64(body[136:-8])==struct.unpack_from('<Q',body,len(body)-8)[0]
  probe=json.loads(failed.get('TILLAGE47_FIRST_CORRECTED_READER_PROBE_V1.json'));old,new,old_sha,new_sha=reader(host,'work/tillage47-first-host-O0-v1/bundle',current,'work/tillage47-first-corrected-reader-O0-v1/bundle');source_identity(new,'cb2c8f3c12d254566865b558014ad4abc9122a00')
  assert probe['actual_original_BUILD_sha256']==old_sha==q['actual_BUILD_sha256'] and probe['actual_reader_BUILD_sha256']==new_sha and len(probe['controls'])==3
  for c in probe['controls']:
   base='tillage47-first-corrected-reader-probe-v1/'+c['role'];raw=failed.get(base+'/origin/macro.bin');stdout,stderr=failed.get(base+'/donor.stdout'),failed.get(base+'/donor.stderr');positive=c['role'].startswith('genuine')
   assert raw==(genuine if positive else mutant) and SHA(raw)==c['native_sha256'] and c['ready']==positive and b'HYBRID_DAY_RETURN' not in stdout
   if positive:assert b'HYBRID_READY' in stdout and not stderr and c['returncode']==100
   else:assert b'HYBRID_READY' not in stdout and b'ERROR STOP' in stderr and c['returncode'] not in (0,100)
  refused=json.loads(failed.get('tillage47-corrected-public-O0-model1-redist2-calendar-depths3-day4-v1/RESULT.json'));assert refused['status']=='FAILED_CURRENT_GENERAL_CALENDAR_TILLAGE_PUBLIC_TRANSACTIONS_NOT_QUALIFIED' and 'Foreign source, build, project or coupling origin' in refused['error']
  seam=json.loads(failed.get('tillage47-current-reader-postimage-probe-v1/RESULT.json'));assert seam['status']=='GENUINE_CURRENT_READER_ONE_DAY_POSTIMAGE_AND_PUBLIC_ADOPTION_PASS' and seam['original_checkpoint_or_BUILD_rebound'] is False
  actual,binding=checkpoint(failed.get('tillage47-current-reader-postimage-probe-v1/one-current-reader-day/accepted-column-1-day-4.zip'));previous,_=checkpoint(host.get(warm+'accepted-column-1-day-4.zip'))
  assert binding['binding']==new['binding'] and binding['binding']!=old['binding']
  for name in ('macro.bin','result.end'):assert actual[name]==previous[name]
 return dict(status='ORIGINAL_SENTINEL_ACCEPTANCE_STRICT_FOREIGN_PUBLIC_REFUSAL_AND_GENUINE_CORRECTED_READER_SEAMS_INDEPENDENT_PASS',original_failure_role_reclassified=False,original_source_BUILD_or_native_rebound=False,compiler_executions=0,model_executions=0)

def audit(proof,selected=(('Windows','O0'),('Windows','O2'),('Ubuntu','O0'),('Ubuntu','O2'))):
 assert selected and len(set(selected))==len(selected) and all(v in [('Windows','O0'),('Windows','O2'),('Ubuntu','O0'),('Ubuntu','O2')] for v in selected)
 records=[];public_count=early_count=0;readers=set()
 with ExitStack() as stack:
  local=Archive(proof,'TILLAGE47_WINDOWS_CURRENT_READER_CONTROLS_RAW_V2',stack)
  for platform,opt in selected:
   host=Archive(proof,'TILLAGE47_'+('WINDOWS_'+opt+'_HOST_COHORT_RAW_V1' if platform=='Windows' else 'UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1'),stack)
   if platform=='Windows':
    ctl=local;root='evidence/tillage47-current-windows-controls-'+opt+'-v1';batch=json.loads(host.get('evidence/tillage47-host-cohort-'+opt+'-v1/BATCH.json'))
    resolve=lambda p:windows_path(host,p);resolve_ctl=lambda p:windows_path(ctl,p)
   else:
    ctl=Archive(proof,'TILLAGE47_UBUNTU_'+opt+'_CURRENT_READER_CONTROLS_ORIGINAL_V1',stack);root='';batch=json.loads(host.get('observations/BATCH.json'))
    def resolve(p):
     prefix='/home/runner/work/_temp/tillage47/';assert str(p).startswith(prefix);return str(p).removeprefix(prefix)
    def resolve_ctl(p):
     prefix='/home/runner/work/_temp/tillage47-controls/';assert str(p).startswith(prefix);return str(p).removeprefix(prefix)
   path=lambda p:(root+'/' if root else '')+p
   summary=json.loads(ctl.get(path('RESULT.json')));deep=json.loads(ctl.get(path('deep/RESULT.json')))
   assert len(summary['contexts'])==len(deep['contexts'])==15 and summary['build_driver_executions']==9 and len(summary['current_reader_builds'])==9
   for item in deep['contexts']:
    case,day=item['case'],item['day'];entry=next(v for v in batch['contexts'] if v['case']==case)
    old_prefix=resolve(entry['bundle']);runtime=resolve(entry['runtime']);original=json.loads(host.get(runtime+'/RESULT.json'));warm=resolve(original['reused_actual_warm_profile']['path']) if original.get('reused_actual_warm_profile') else runtime
    new_prefix=('work/tillage47-corrected-readers-'+opt+'-v1/contexts/' if platform=='Windows' else 'current-readers/')+case+'/bundle'
    before,after,old_sha,new_sha=reader(host,old_prefix,ctl,new_prefix);readers.add((platform,opt,case))
    assert old_sha==entry['actual_BUILD_sha256']==item['guard_inverse']['original_BUILD_sha256'] and new_sha==item['actual_reader_BUILD_sha256']==item['guard_inverse']['reader_BUILD_sha256']
    assert item['actual_original_binary_producer']==entry['actual_binary_producer'] and item['actual_reader_source']==summary.get('actual_source',summary.get('actual_observer'))
    source_identity(before,entry['actual_binary_producer']);source_identity(after,item['actual_reader_source'])
    origin=host.get(warm+'/trajectory/accepted-column-1-day-'+str(day)+'.zip');genuine,_=checkpoint(origin);assert SHA(origin)==item['actual_original_checkpoint_sha256']
    roles={v['role'] for v in item['controls']};assert len(roles)==len(item['controls']) and {'genuine-before','genuine-after','immutable-end-of-calendar-sentinel'}<=roles
    assert len(roles)==(9 if item['phase']==1 else 15)
    for c in item['controls']:
     base=path('deep/'+opt+'-'+case+'-day'+str(day)+'/'+c['role']);raw=ctl.get(base+'/origin/macro.bin');assert SHA(raw)==c['sha256']
     stdout,stderr=ctl.get(base+'/donor.stdout'),ctl.get(base+'/donor.stderr');positive=c['role'].startswith('genuine')
     total,=struct.unpack_from('<q',raw,len(raw)-8);part=raw[-total:];payload=part[160:-32]
     assert crc64(part[:-16])==struct.unpack_from('<Q',part,len(part)-16)[0] and crc64(payload[136:-8])==struct.unpack_from('<Q',payload,len(payload)-8)[0]
     assert b'HYBRID_DAY_RETURN' not in stdout and c['ready']==positive
     if positive:assert raw==genuine['macro.bin'] and b'HYBRID_READY' in stdout and c['returncode']==100 and not stderr and c['receipt_refusal'] is None
     else:assert raw!=genuine['macro.bin'] and b'HYBRID_READY' not in stdout and b'ERROR STOP' in stderr and c['returncode'] not in (0,100) and c['receipt_refusal']
    records.append(dict(platform=platform,optimization=opt,case=case,day=day,compiled_native_refusals=len(roles)-2))
   for item in summary['contexts']:
    case,day=item['case'],item['origin_day'];entry=next(v for v in batch['contexts'] if v['case']==case);runtime=resolve(entry['runtime']);original=json.loads(host.get(runtime+'/RESULT.json'));warm=resolve(original['reused_actual_warm_profile']['path']) if original.get('reused_actual_warm_profile') else runtime
    base=path(case+'-day'+str(day)+'-public');q=json.loads(ctl.get(base+'/RESULT.json'));seam=q['actual_current_reader_origin'];old_prefix=resolve(entry['bundle']);new_prefix=('work/tillage47-corrected-readers-'+opt+'-v1/contexts/' if platform=='Windows' else 'current-readers/')+case+'/bundle'
    before,after,old_sha,new_sha=reader(host,old_prefix,ctl,new_prefix)
    source_identity(after,q['actual_observer'])
    assert q['status']=='CURRENT_GENERAL_CALENDAR_TILLAGE_PUBLIC_DISCARD_EXACT_REPLAY_ACCEPT_AND_DISK_RECOVERY_PASS' and q['origin_day']==day and q['public_endpoints']==4
    assert q['actual_current_reader_BUILD_sha256']==new_sha==seam['reader_BUILD_sha256'] and q['actual_original_comparison_BUILD_sha256']==old_sha==seam['original_BUILD_sha256']
    assert q['original_checkpoint_or_BUILD_rebound'] is False and q['full_qualified_periods_reexecuted']==q['compiler_executions']==0 and seam['accepted_reader_days']==1 and seam['original_checkpoint_or_BUILD_rebound'] is False
    assert all(q[k] for k in ('discard_no_state_advance','replay_exact','accept_exact','recovered_following_day_exact'))
    assert seam['original_origin_sha256']==SHA(host.get(warm+'/trajectory/accepted-column-1-day-'+str(day-1)+'.zip')) and q['original_origin_sha256']==SHA(host.get(warm+'/trajectory/accepted-column-1-day-'+str(day)+'.zip'))
    generated=ctl.get(base+'/current-reader-origin/current-reader-day/accepted-column-1-day-'+str(day)+'.zip');files,manifest=checkpoint(generated)
    assert SHA(generated)==seam['actual_current_origin_sha256']==q['actual_public_origin_sha256'] and manifest['binding']==after['binding'] and manifest['binding']!=before['binding']
    previous,_=checkpoint(host.get(warm+'/trajectory/accepted-column-1-day-'+str(day)+'.zip'))
    for name in ('macro.bin','result.end'):assert files[name]==previous[name]
    for folder,target_day in [('external/trial-1',day+1),('external/trial-2',day+1),('external',day+1),('recovered/trial-1',day+2)]:
     name='accepted-column-1-day-'+str(target_day)+'.zip';actual,binding=checkpoint(ctl.get(base+'/'+folder+'/'+name));expected,_=checkpoint(host.get(warm+'/trajectory/'+name))
     for key in ('macro.bin','result.end'):assert actual[key]==expected[key]
     assert binding['binding']['build']==after['binding']['build']
    badbase=path(case+'-day'+str(day+1)+'-preflight');bad=json.loads(ctl.get(badbase+'/RESULT.json'));accepted=ctl.get(resolve_ctl(q['actual_current_reader_checkpoint']))
    assert bad['model_process_attempts']==[] and bad['physical_model_days']==0 and bad['genuine_initial_reader_accepted'] and bad['adopt_native'] is False and len(bad['controls'])==3 and bad['actual_origin_sha256']==SHA(accepted)
    for c in bad['controls']:
     value=ctl.get(badbase+'/'+c['role']+'.zip');assert SHA(value)==c['forged_zip_sha256'] and c['error'];files,_=checkpoint(value);assert SHA(files['macro.bin'])==c['mutant_native_sha256']
    public_count+=4;early_count+=3
  bridge=json.loads(local.get('TILLAGE47_SEVENTY_PRIOR_HORIZON_GUARD_SOURCE_BRIDGES_V2.json'));assert len(bridge['contexts'])==70 and bridge['compiler_executions']==bridge['model_executions']==0
  stores={};batches={}
  for c in bridge['contexts']:
   prior,opt,case=c['prior_batch'],c['optimization'],c['case'];key=(prior,opt)
   if key not in stores:
    stores[key]=Archive(proof,'TILLAGE'+str(prior)+'_WINDOWS_'+opt+'_HOST_COHORT_RAW_V1',stack);batches[key]=json.loads(stores[key].get('evidence/tillage'+str(prior)+'-host-cohort-'+opt+'-v1/BATCH.json'))
   old=stores[key];entry=next(v for v in batches[key]['contexts'] if v['case']==case);prefix=windows_path(old,entry['bundle']);meta=json.loads(old.get(prefix+'/BUILD.json'));emission=c['actual_emission'];assert c['actual_original_BUILD_sha256']==SHA(old.get(prefix+'/BUILD.json')) and c['actual_qualified_reader_source']==entry['actual_binary_producer']
   changed=[]
   for name,digest in emission['generated'].items():
    raw=local.get('work/tillage47-prior-horizon-guard-source-bridge-v2/'+str(prior)+'-'+case+'-'+opt+'/'+name);assert SHA(raw)==digest
    if inverse(old.get(prefix+'/'+name),raw):assert name=='hybrid_tillage_process_state.f90';changed.append(name)
   assert changed==['hybrid_tillage_process_state.f90']
   for current,previous in [('donor_flags','donor_flags'),('unchanged_donor_objects','donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library')]:assert emission[current]==meta['identity'][previous]
 assert len(records)==15*len(selected) and len(readers)==9*len(selected) and sum(v['compiled_native_refusals'] for v in records)==177*len(selected)
 return dict(status='SELECTED_GENERAL_CALENDAR_ORIGINAL_PRODUCER_CURRENT_READER_NATIVE_PUBLIC_AND_SEVENTY_PRIOR_GUARD_INVERSES_PASS',selected=[list(v) for v in selected],compiled_native_refusals=177*len(selected),public_interface_endpoints=public_count,early_whole_public_refusals=early_count,one_day_current_reader_origins=15*len(selected),unchanged_prior_horizon_guard_inverses=70,compiler_executions=0,model_executions=0,full_qualified_periods_reexecuted=0)
