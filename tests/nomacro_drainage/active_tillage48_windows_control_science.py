"""Independent retained-byte Windows current and inherited base reader controls."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,struct,subprocess
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from active_tillage48_host_archives import PREVIOUS,Layers
from active_tillage47_control_science import checkpoint,source_identity
from active_tillage48_host_science import crc64
from frost_history_state_publisher import publisher_equivalence
R=Path(__file__).resolve().parents[2]
DATA='f61667cefbb814c1ff91da037c9be78ce0b4e765'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def windows_controls(proof=None):
 proof=proof or GitArchiveSource(R,DATA);official=['O0','O2']
 report=dict(status='RUNNING_GENUINE_ACTUAL_GIT_CURRENT_NATIVE_PUBLIC_CONTROLS',actual_data=proof.revision,actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),cohorts=[],model_executions=0,compiler_executions=0,original_SOURCE_BUILD_or_native_rebound=False)
 def save():pass
 for artifact in official:
  with ExitStack() as stack:
   opt=artifact;ctl=Archive(proof,'TILLAGE48_WINDOWS_CURRENT34_COMPILED_PUBLIC_EARLY_CONTROLS_RAW_V1',stack);summary=json.loads(ctl.get(f'evidence/tillage48-current-windows-controls-{opt}-v1/RESULT.json'));assert summary['status']=='CURRENT48_WINDOWS_SELECTED_COMPILED_PUBLIC_AND_EARLY_PREFLIGHT_CONTEXTS_PASS' and summary['actual_observer_source']=='445d3a59ff20546517d84fe47d2e7b47caf35bf5' and summary['full_qualified_periods_reexecuted']==0
   lookup={}
   for seed in ('MODEL1_REDIST1','MODEL2_REDIST1','MODEL2_REDIST2','MODEL3_REDIST1','MODEL3_REDIST2','MODEL3_REDIST2_FUTURE'):
    h=Archive(proof,f'TILLAGE48_WINDOWS_{opt}_{seed}_COHERENT_HOSTS_RAW_V1',stack);label=('tillage48-coherent-' if seed=='MODEL2_REDIST2' else 'tillage48-remaining-')+seed.lower().replace('_','-')+'-'+opt+'-v1';batch=json.loads(h.get('evidence/'+label+'/RESULT.json'));assert batch['passed']==15 and batch['refused_or_censored']==0
    for entry in batch['contexts']:assert entry['case'] not in lookup;lookup[entry['case']]=(h,entry)
   def resolved(store,path):
    p=str(path).replace('\\','/').rstrip('/')
    for origin,target in sorted(store.record['origins'].items(),key=lambda v:len(v[0]),reverse=True):
     origin=origin.replace('\\','/').rstrip('/')
     if p==origin or p.startswith(origin+'/'):return target+p[len(origin):]
    raise AssertionError('Unmapped original path '+p)
   old=lambda p:resolved(host,p);new=lambda p:resolved(ctl,p)
   cohort=dict(optimization=opt,contexts=[]);report['cohorts'].append(cohort)
   for index,c in enumerate(summary['contexts']):
    case=c['case'];day=c['origin_day'];host,entry=lookup[case];runtime=old(entry['profiles'][-1]['actual_profile']);prior=json.loads(host.get(runtime+'/RESULT.json'));before_raw=host.get(old(prior['build_root'])+'/BUILD.json');after_raw=ctl.get('work/tillage48-current-windows-controls-'+opt+'-v1/'+case+'/bundle/BUILD.json');before=json.loads(before_raw);after=json.loads(after_raw)
    source_identity(before,prior['actual_binary_producer_source']);source_identity(after,summary['actual_observer_source']);assert {k:v for k,v in before['identity'].items() if k!='restart_publisher'}=={k:v for k,v in after['identity'].items() if k!='restart_publisher'} and before['project']==after['project'] and before['inputs']==after['inputs']; assert {k:v for k,v in before['binding'].items() if k!='build'}=={k:v for k,v in after['binding'].items() if k!='build'}; assert before['binding']['build']==before['identity'] and after['binding']['build']==after['identity']
    oldlib=host.view(old(prior['build_root'])+'/restart_publish.dll');newlib=ctl.view('work/tillage48-current-windows-controls-'+opt+'-v1/'+case+'/bundle/restart_publish.dll'); assert SHA(oldlib.read_bytes())==before['identity']['restart_publisher']['library_sha256'] and SHA(newlib.read_bytes())==after['identity']['restart_publisher']['library_sha256']; assert {k:v for k,v in before['identity']['restart_publisher'].items() if k!='library_sha256'}=={k:v for k,v in after['identity']['restart_publisher'].items() if k!='library_sha256'}; pe=publisher_equivalence(oldlib,newlib)
    for name,digest in before['identity']['donor_generated'].items():assert SHA(host.get(old(prior['build_root'])+'/'+name))==digest and ctl.get('work/tillage48-current-windows-controls-'+opt+'-v1/'+case+'/bundle/'+name)==host.get(old(prior['build_root'])+'/'+name)
    for role,digest in after['executable_sha256'].items():assert SHA(ctl.get('work/tillage48-current-windows-controls-'+opt+'-v1/'+case+'/bundle/day_'+role+'.exe'))==digest
    warm=runtime+'/trajectory/';original_zip=host.get(warm+f'accepted-column-1-day-{day}.zip');genuine,_=checkpoint(original_zip)
    root=f'evidence/tillage48-current-windows-controls-{opt}-v1/{index:02d}-b{c["bottom"]}-d{day}';native=json.loads(ctl.get(root+'-native/RESULT.json'));assert native==c['compiled'];assert native['actual_original_checkpoint_sha256']==SHA(original_zip) and native['physical_model_days']==0
    assert len(native['controls'])==(9 if native['phase']==1 else 15)
    for v in native['controls']:
     p=root+'-native/'+v['role'];raw=ctl.get(p+'/origin/macro.bin');stdout=ctl.get(p+'/donor.stdout');stderr=ctl.get(p+'/donor.stderr');positive=v['role'].startswith('genuine');assert SHA(raw)==v['sha256'] and v['ready']==positive and b'HYBRID_DAY_RETURN' not in stdout
     footer=len(raw)-struct.unpack_from('<q',raw,len(raw)-8)[0];payload=footer+160;assert crc64(raw[footer:-16])==struct.unpack_from('<Q',raw,len(raw)-16)[0] and crc64(raw[payload+136:-40])==struct.unpack_from('<Q',raw,len(raw)-40)[0]
     if positive:assert raw==genuine['macro.bin'] and b'HYBRID_READY' in stdout and not stderr and v['returncode']==100 and v['receipt_refusal'] is None
     else:assert raw!=genuine['macro.bin'] and b'HYBRID_READY' not in stdout and b'ERROR STOP' in stderr and v['returncode'] not in (0,100) and v['receipt_refusal']
    public=json.loads(ctl.get(root+'-public/RESULT.json'));assert public==c['public'];assert public['actual_current_reader_BUILD_sha256']==SHA(after_raw) and public['actual_original_comparison_BUILD_sha256']==SHA(before_raw) and public['original_origin_sha256']==SHA(original_zip)
    if before['binding']==after['binding']:assert public['actual_public_origin_sha256']==SHA(original_zip)
    else:
     seam=public['actual_current_reader_origin']; current_raw=ctl.get(root+'-public/current-reader-origin/current-reader-day/'+f'accepted-column-1-day-{day}.zip');current_files,current_manifest=checkpoint(current_raw); assert current_manifest['binding']==after['binding'] and seam['accepted_reader_days']==1 and seam['full_qualified_periods_reexecuted']==0 and seam['original_checkpoint_or_BUILD_rebound'] is False; assert SHA(current_raw)==seam['actual_current_origin_sha256']==public['actual_public_origin_sha256'] and seam['original_origin_sha256']==SHA(host.get(warm+f'accepted-column-1-day-{day-1}.zip'))
     for key in ('macro.bin','result.end'):assert current_files[key]==genuine[key]
    assert all(public[k] for k in ('discard_no_state_advance','replay_exact','accept_exact','recovered_following_day_exact')) and public['full_qualified_periods_reexecuted']==0 and public['public_endpoints']==4
    for folder,target_day in [('external/trial-1',day+1),('external/trial-2',day+1),('external',day+1),('recovered/trial-1',day+2)]:
     n=f'accepted-column-1-day-{target_day}.zip';actual,manifest=checkpoint(ctl.get(root+'-public/'+folder+'/'+n));expected,_=checkpoint(host.get(warm+n));assert {k:v for k,v in manifest['binding'].items() if k!='external_daily'}==after['binding']; coupling=manifest['binding'].get('external_daily'); body=subprocess.check_output(['git','show',summary['actual_observer_source']+':app/hybrid_water/daily_coupling.py'],cwd=R); assert (({k:v for k,v in coupling.items() if k!='source_sha256'}==dict(version=1,coupling_id='tillage48-original-output',forcing='original-project') and coupling['source_sha256'] in (SHA(body),SHA(body.replace(b'\n',b'\r\n')))) if folder=='external' else coupling is None)
     for key in ('macro.bin','result.end'):assert actual[key]==expected[key],(case,folder,key)
    early=json.loads(ctl.get(root+'-preflight/RESULT.json'));assert early==c['preflight'];assert early['model_process_attempts']==early['model_prepare_attempts']==[] and early['physical_model_days']==0 and early['genuine_initial_reader_accepted'] and len(early['controls'])==3
    accepted=ctl.get(new(public['actual_current_reader_checkpoint']));assert SHA(accepted)==early['actual_origin_sha256']
    for v in early['controls']:
     forged=ctl.get(root+'-preflight/'+v['role']+'.zip');files,_=checkpoint(forged);assert SHA(forged)==v['forged_zip_sha256'] and SHA(files['macro.bin'])==v['mutant_native_sha256'] and v['error']
    cohort['contexts'].append(dict(case=case,day=day,phase=native['phase'],compiled_refusals=len(native['controls'])-2,genuine_compiled=2,public_endpoints=4,early_refusals=3,original_and_current_PE_publisher=pe));save()
   print('INDEPENDENT_ACTUAL_GIT_CURRENT_WINDOWS_NATIVE_PUBLIC_CONTROLS_PASS',opt,len(cohort['contexts']),flush=True)
 contexts=[c for cohort in report['cohorts'] for c in cohort['contexts']];assert len(contexts)==34
 counts={k:sum(c[k] for c in contexts) for k in ('compiled_refusals','genuine_compiled','public_endpoints','early_refusals')};assert counts==dict(compiled_refusals=418,genuine_compiled=68,public_endpoints=136,early_refusals=102)
 report.update(status='ALL34_GENUINE_WINDOWS_CURRENT_COMPILED_NATIVE_PUBLIC_AND_EARLY_REFUSALS_INDEPENDENT_ACTUAL_GIT_PASS',contexts=34,counts=counts);save()
 return report

def previous_windows_controls(proof=None):
 proof=proof or GitArchiveSource(R,DATA);head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
 report=dict(status='RUNNING_EIGHT_LITERAL_PRIOR_WINDOWS_CURRENT_CONTROLS',actual_data=proof.revision,actual_observer=head,contexts=[],compiler_executions=0,model_executions=0,qualified_full_periods_reexecuted=0)
 def save():pass
 with ExitStack() as stack:
  old=[Archive(proof,stem,stack) for stem in PREVIOUS];public=old[-1];native=Archive(proof,'TILLAGE48_COMPILED_NATIVE_GUARDS_GIT_SCIENCE_IDENTITIES_AND_CLOSED_COPY_CLEANUP_RAW_V1',stack);compiled=json.loads(native.get('evidence/c48-base-native-v2/RESULT.json'));assert compiled['physical_model_days']==0 and len(compiled['contexts'])==8
  for opt in ('O0','O2'):
   host=Archive(proof,f'TILLAGE48_WINDOWS_{opt}_MODEL1_REDIST2_COHERENT_HOSTS_RAW_V1',stack);layers=Layers([host,*old]);origins=sorted(host.record['origins'].items(),key=lambda v:len(v[0]),reverse=True)
   def path(p):
    p=str(p).replace('\\','/').rstrip('/')
    for origin,target in origins:
     origin=origin.replace('\\','/').rstrip('/')
     if p==origin or p.startswith(origin+'/'):return target+p[len(origin):]
    raise AssertionError('Unmapped literal original path '+p)
   batch=json.loads(host.get(f'evidence/tillage48-coherent-model1-redist2-{opt}-v1/RESULT.json'));summary=json.loads(public.get(f'evidence/tillage48-current-base-public-{opt}-v1/RESULT.json'));assert len(summary['contexts'])==4 and not subprocess.check_output(['git','diff','--name-only',summary['actual_source'],head,'--','app','src','tools','reference'],cwd=R)
   for c in summary['contexts']:
    bottom=c['bottom'];entry=next(v for v in batch['contexts'] if v['selection']['drainage']==0 and v['selection']['bottom']==bottom);selected=entry['profiles'][-1];runtime=path(selected['actual_profile']);assert SHA(layers.get(runtime+'/RESULT.json'))==selected['actual_RESULT_sha256'];prior=json.loads(layers.get(runtime+'/RESULT.json'));oldroot=path(prior['build_root']);newroot=path(c['actual_reader_bundle']);before_raw=layers.get(oldroot+'/BUILD.json');after_raw=layers.get(newroot+'/BUILD.json');before=json.loads(before_raw);after=json.loads(after_raw);assert SHA(before_raw)==c['actual_original_BUILD_sha256'] and SHA(after_raw)==c['actual_reader_BUILD_sha256'];source_identity(before,prior['actual_binary_producer_source']);source_identity(after,summary['actual_source'])
    for key in ('compiler_sha256','target','donor_flags','kernel_flags','donor_generated','donor_objects','donor_modules','ttutil_modules','ttutil_library','kernel_sources','adapter','driver','budget_source','floating_point_profile','time_step_policy','water_polish_policy'):assert before['identity'][key]==after['identity'][key],key
    for name,digest in before['identity']['donor_generated'].items():assert SHA(layers.get(oldroot+'/'+name))==digest and layers.get(oldroot+'/'+name)==layers.get(newroot+'/'+name)
    for root,meta in ((oldroot,before),(newroot,after)):
     for role,digest in meta['executable_sha256'].items():assert SHA(layers.get(root+'/day_'+role+'.exe'))==digest
     assert SHA(layers.get(root+'/restart_publish.dll'))==meta['identity']['restart_publisher']['library_sha256']
    pe=publisher_equivalence(layers.view(oldroot+'/restart_publish.dll'),layers.view(newroot+'/restart_publish.dll'));pub=c['transactions'];day=pub['origin_day'];warm=runtime+'/trajectory/';original=layers.get(warm+f'accepted-column-1-day-{day}.zip');genuine,_=checkpoint(original);row=next(v for v in compiled['contexts'] if v['optimization']==opt and v['bottom']==bottom);assert row['actual_reader_BUILD_sha256']==SHA(after_raw) and row['actual_original_checkpoint_sha256']==SHA(original) and row['day']==day and len(row['controls'])==15
    for v in row['controls']:
     root=f'evidence/c48-base-native-v2/{opt}-b{bottom}-d{day}/'+v['role'];raw=native.get(root+'/origin/macro.bin');stdout=native.get(root+'/donor.stdout');stderr=native.get(root+'/donor.stderr');positive=v['role'].startswith('genuine');assert SHA(raw)==v['sha256'] and v['ready']==positive and b'HYBRID_DAY_RETURN' not in stdout;footer=len(raw)-struct.unpack_from('<q',raw,len(raw)-8)[0];payload=footer+160;assert crc64(raw[footer:-16])==struct.unpack_from('<Q',raw,len(raw)-16)[0] and crc64(raw[payload+136:-40])==struct.unpack_from('<Q',raw,len(raw)-40)[0]
     if positive:assert raw==genuine['macro.bin'] and b'HYBRID_READY' in stdout and not stderr and v['returncode']==100 and v['receipt_refusal'] is None
     else:assert raw!=genuine['macro.bin'] and b'HYBRID_READY' not in stdout and b'ERROR STOP' in stderr and v['returncode'] not in (0,100) and v['receipt_refusal']
    root=f'evidence/tillage48-current-base-public-{opt}-v1/bottom{bottom}-transactions';assert json.loads(public.get(root+'/RESULT.json'))==pub;assert pub['actual_current_reader_BUILD_sha256']==SHA(after_raw) and pub['actual_original_comparison_BUILD_sha256']==SHA(before_raw) and pub['original_origin_sha256']==SHA(original) and pub['public_endpoints']==4 and pub['full_qualified_periods_reexecuted']==0
    assert all(pub[k] for k in ('discard_no_state_advance','replay_exact','accept_exact','recovered_following_day_exact'))
    if before['binding']!=after['binding']:
     seam=pub['actual_current_reader_origin'];raw=public.get(root+f'/current-reader-origin/current-reader-day/accepted-column-1-day-{day}.zip');files,manifest=checkpoint(raw);assert manifest['binding']==after['binding'] and SHA(raw)==seam['actual_current_origin_sha256']==pub['actual_public_origin_sha256'] and seam['original_origin_sha256']==SHA(layers.get(warm+f'accepted-column-1-day-{day-1}.zip')) and seam['accepted_reader_days']==1 and seam['original_checkpoint_or_BUILD_rebound'] is False
     for key in ('macro.bin','result.end'):assert files[key]==genuine[key]
    for folder,target_day in [('external/trial-1',day+1),('external/trial-2',day+1),('external',day+1),('recovered/trial-1',day+2)]:
     name=f'accepted-column-1-day-{target_day}.zip';actual,manifest=checkpoint(public.get(root+'/'+folder+'/'+name));expected,_=checkpoint(layers.get(warm+name));assert {k:v for k,v in manifest['binding'].items() if k!='external_daily'}==after['binding']
     for key in ('macro.bin','result.end'):assert actual[key]==expected[key]
    early=c['refusals'];badroot=f'evidence/tillage48-current-base-public-{opt}-v1/bottom{bottom}-refusals';assert json.loads(public.get(badroot+'/RESULT.json'))==early and early['model_process_attempts']==early['model_prepare_attempts']==[] and early['physical_model_days']==0 and early['genuine_initial_reader_accepted'] and len(early['controls'])==3;assert SHA(public.get(path(pub['actual_current_reader_checkpoint'])))==early['actual_origin_sha256']
    for v in early['controls']:
     value=public.get(badroot+'/'+v['role']+'.zip');files,_=checkpoint(value);assert SHA(value)==v['forged_zip_sha256'] and SHA(files['macro.bin'])==v['mutant_native_sha256'] and v['error']
    report['contexts'].append(dict(optimization=opt,bottom=bottom,day=day,compiled_refusals=13,genuine_compiled=2,public_endpoints=4,early_refusals=3,original_and_current_PE_publisher=pe,original_producer=prior['actual_binary_producer_source'],actual_public_observer=summary['actual_source'],actual_compiled_observer=compiled['actual_source']));save();print('EIGHT_PRIOR_WINDOWS_BASE_NATIVE_PUBLIC_GIT_BYTE_AUDIT_PASS',opt,bottom,flush=True)
 assert len(report['contexts'])==8;report.update(status='EIGHT_PRIOR_WINDOWS_CURRENT_NATIVE_PUBLIC_AND_EARLY_CONTROL_CONTEXTS_INDEPENDENT_GIT_PASS',counts=dict(compiled_refusals=104,genuine_compiled=16,public_endpoints=32,early_refusals=24));save()
 return report
