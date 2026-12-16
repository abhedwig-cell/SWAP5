"""Independent six-context reread over exact Git/local and original native HTTP bytes; no model replay."""
import io,itertools,json,pathlib,subprocess,sys,zipfile
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive,blobs
from tests.nomacro_science102.evidence import LogicalPath,build_binding,normalize
from tests.nomacro_science102.application import native
from tests.nomacro_science103.read_application import physical,crop_native,SOURCE
from app.soil_energy08.protocol import frames

NATIVE_SOURCE='aee90fa7015e0b0c5e0d5a613884e1ecae47437c'
def metadata(a,cut):
 run=json.loads(a.read('original-http/ORIGINAL_RUN_API.json'));jobs=json.loads(a.read('original-http/ORIGINAL_JOBS_API.json'));artifacts=json.loads(a.read('original-http/ORIGINAL_ARTIFACTS_API.json'))
 assert run['id']==cut['run']==49109469749 and run['head_sha']==NATIVE_SOURCE and run['head_branch']=='codex/nomacro-science103-active-root-energy' and run['repository']['id']==1357193305 and run['event']=='push' and run['status']=='completed' and run['conclusion']=='success'
 assert jobs['total_count']==len(jobs['jobs'])==2 and all(j['head_sha']==NATIVE_SOURCE and j['status']=='completed' and j['conclusion']=='success' for j in jobs['jobs'])
 assert artifacts['total_count']==len(artifacts['artifacts'])==2 and {q['id'] for q in artifacts['artifacts']}=={q['id'] for q in cut['artifacts']}
 for q in artifacts['artifacts']:
  raw=json.loads(a.read('original-http/'+str(q['id'])+'-ORIGINAL_API.json'));assert raw==q and not q['expired'];w=q['workflow_run'];assert w['head_sha']==NATIVE_SOURCE and w['id']==run['id'] and w['repository_id']==w['head_repository_id']==1357193305
  b=a.read('original-http/'+str(q['id'])+'.zip');assert len(b)==q['size_in_bytes'] and 'sha256:'+H(b)==q['digest']
 return dict(actual_native_source=NATIVE_SOURCE,original_run=run['id'],original_run_conclusion='success',original_jobs=[j['id'] for j in jobs['jobs']],original_artifacts=[q['id'] for q in artifacts['artifacts']],all_original_API_source_size_and_digest_bound=True)

def selected(pins):
 """Reconstruct original facts with current literal physical bodies; caller owns its current HEAD."""
 current_head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');actor=NATIVE_SOURCE;native_ar=RetainedArchive(pins['native103']);cut=json.loads(native_ar.read('audit/ORIGINAL_NATIVE103_HTTP_CUSTODY_V1.json'));original_API_custody=metadata(native_ar,cut);assert cut['original_run_conclusion']=='success' and all(j['conclusion']=='success' for j in cut['jobs']);definitions={};opened=[];original_members=0
 localpin=pins['local103'];local=RetainedArchive(localpin);first=RetainedArchive(local.manifest['first_local_O0_custody']);q=local.manifest['local_qualification']
 definitions['local-O0']=dict(read=first.read,first='first-O0',follow='followup-O0',cold='original-cold-lineage-observation/cold',case='inputs-v4/active-root',build='build-O0-qualified-root',controls='controls-O0',expected=q['contexts']['O0']['independent'],compiled=q['contexts']['O0']['actual_compile_source'])
 definitions['local-O2']=dict(read=local.read,first='local-O2/first',follow='local-O2/followup',cold='local-O2/followup/cold',case='unused',build='local-O2/build',controls='local-O2/controls',expected=q['contexts']['O2']['independent'],compiled=q['contexts']['O2']['actual_compile_source'])
 for row in cut['artifacts']:
  body=native_ar.read('original-http/'+str(row['id'])+'.zip');assert len(body)==row['bytes'] and H(body)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;opened.append(z);index=json.loads(native_ar.read('original-http/'+str(row['id'])+'-MEMBERS.json'))
  for name,r in index.items():b=z.read(name);assert len(b)==r['bytes'] and H(b)==r['sha256'];original_members+=1
  report=json.loads(z.read('NATIVE103.json'));assert report['status']=='NATIVE103_TWO_CURRENT_HOST_ACTIVE_ROOT_OPTIMIZATION_CONTEXTS_PASS' and report['actual_source']==actor and report['actual_host']==row['actual_host']
  provider=json.loads(z.read('provider-build/provider/PREPARED.json'));assert provider['original_model_executions']==0 and provider['floating_point_profile']['id']=='gnu-x86_64-separate-ops-v1'
  for path,sha in provider['provider_files'].items():assert H(z.read('provider-build/provider/'+path))==sha
  for opt,context in report['contexts'].items():
   assert opt in ['O0','O2'] and context['status']=='NATIVE103_ACTUAL_ACTIVE_ROOT_SOIL_SENSIBLE_NATIVE_COLD_AND_OUTER_TRANSACTIONS_PASS' and type(context['actual_model_child_processes']) is int and context['actual_model_child_processes']==8 and context['logical_public_model_calls']==4 and context['controls']['count']==6
   name=('Windows' if report['actual_host']['RUNNER_OS']=='Windows' else 'Ubuntu')+'-'+opt;definitions[name]=dict(read=z.read,first=opt+'/first',follow=opt+'/followup',cold=opt+'/followup/cold',case='inputs/active-root',build=opt+'/build',controls=opt+'/independent-controls',expected=context['independent'],compiled=actor,host=report['actual_host'],compiler_sha256=report['compiler_sha256'],runtime_sha256=report['current_native_runtime_sha256'])
 assert len(definitions)==6 and original_members==2892;results={};images={};sequences={};producer_controls=independent_native_controls=0
 def controls(negative,trace,case,daily):
  q=json.loads((negative/'CONTROLS103.json').read_bytes());assert q['count']==6 and q['compiler_executions']==q['model_executions']==0 and q['original_trace_sha256']==H(trace.read_bytes());refused=[]
  for row in q['refused']:
   name=row['name']
   try:
    if name in ['zero-native-LAI','foreign-native-crop-type']:crop_native((negative/(name+'.end')).read_bytes())
    elif name=='wrong-original-daily-root-receipt':physical(trace,case,negative/(name+'.jsonl'))
    else:physical(negative/(name+'.txt'),case,daily)
   except (AssertionError,ValueError) as e:assert type(e).__name__==row['exception'] and str(e)==row['reason'];refused.append(name)
   else:raise AssertionError(('Accepted original synthetic root forgery',name))
  assert len(refused)==6;return refused
 for name,d in definitions.items():
  root=LogicalPath(d['read']);application=root/d['first'];follow=root/d['follow'];cold=root/d['cold'];case=LogicalPath(first.read,'inputs-v4/active-root') if name=='local-O2' else root/d['case'];build=root/d['build'];negative=root/d['controls'];trace=application/'full/original/energy08-trace.txt';daily=application/'full/daily.jsonl'
  a=json.loads((application/'FIRST103.json').read_bytes());assert a['positive_actual_root_export_observed'] and a['actual_model_child_processes']==2 and a['compiler_executions']==0;binding=build_binding(build,case);assert binding['actual_compile_source']==d['compiled'];assert H((build/'parent/swapoutput.f90').read_bytes().replace(b'\r\n',b'\n'))==SOURCE
  meta=json.loads((build/'energy/BUILD.json').read_bytes());kernel='day_kernel.exe' if meta['parent_BUILD']['identity']['target'].startswith('x86_64-w64') else 'day_kernel';assert H((build/('energy/'+kernel)).read_bytes())==meta['kernel_sha256'] and a['binding']['inputs']==meta['parent_BUILD']['binding']['inputs']
  p=physical(trace,case,daily);assert normalize(p)==normalize(d['expected']['physical']);parsed={}
  for day in [1,2]:
   b=native(application/('full/accepted-column-1-day-'+str(day)+'.zip'))['result.end'];n=crop_native(b);assert n==d['expected']['native_crop'][str(day)];parsed[str(day)]={k:n['fields'][k] for k in ['LAI','WRT','WLV','RD','TSUM']}
  hot=list(frames(trace));c=list(frames(cold/'original/energy08-trace.txt'));start=hot[0][0];assert [v for v in hot if v[0]>=start+1-1e-8]==c;assert native(application/'full/accepted-column-1-day-2.zip')==native(cold/'accepted-column-1-day-2.zip');assert parsed['2']['LAI']>0 and p['actual_root_export_cm']>0
  end=crop_native(native(application/'full/accepted-column-1-day-2.zip')['result.end']);assert end['fields']['TSOIL']==hot[-1][3]['temperature'];last=json.loads(daily.read_text().splitlines()[-1]);assert end['fields']['H']==last['pressure_head_cm']
  full_daily=[json.loads(line) for line in daily.read_text().splitlines()];cold_daily=[json.loads(line) for line in (cold/'daily.jsonl').read_text().splitlines()];assert len(cold_daily)==1 and cold_daily[0]['revision']==1 and full_daily[1]['revision']==2;old=dict(full_daily[1]);new=dict(cold_daily[0]);old.pop('revision');new.pop('revision');assert old==new
  combined=physical(follow/'HOT_COLD_FIXED_ORIGINAL_TRACE.txt',case,daily);f=json.loads((follow/'FOLLOW103.json').read_bytes());assert normalize(combined)==normalize(f['fixed_origin_cold_books']) and f['outer_transaction_discard_direct_retry_and_durable_accept_exact']
  origin=(application/'full/accepted-column-1-day-1.zip').read_bytes();trial_images=[];trial_traces=[]
  for attempt in [1,2]:
   trial=follow/('transaction/trial-'+str(attempt));trial_images.append(native(trial/'accepted-column-1-day-2.zip'));trial_traces.append(list(frames(trial/'original/energy08-trace.txt')))
  assert trial_images[0]==trial_images[1]==native(application/'full/accepted-column-1-day-2.zip') and trial_traces[0]==trial_traces[1]==c
  refused=controls(negative,trace,case,daily);producer_controls+=6
  if not name.startswith('local-'):independent_native_controls+=6
  results[name]=dict(full=normalize(p),fixed_original_hot_cold_origin=normalize(combined),actual_source_binding=binding,actual_native_crop_fields=parsed,whole_native_every_request_and_result_own_cold_exact=True,all_daily_physical_fields_exact_only_transaction_revision_role_distinct=True,outer_discard_direct_retry_native_and_trace_exact=True,independently_refused_controls=refused,host=d.get('host'),compiler_sha256=d.get('compiler_sha256'),runtime_sha256=d.get('runtime_sha256'));images[name]=native(application/'full/accepted-column-1-day-2.zip');sequences[name]=hot
 pairs=[];frame_pairs=[]
 for left,right in itertools.combinations(definitions,2):
  for part,b in images[left].items():other=images[right][part];pairs.append(dict(left=left,right=right,part=part,exact=b==other,left_bytes=len(b),right_bytes=len(other),left_sha256=H(b),right_sha256=H(other),different_bytes=sum(a!=b for a,b in zip(b,other))+abs(len(b)-len(other))))
  a,b=sequences[left],sequences[right];frame_pairs.append(dict(left=left,right=right,selected_pairs=min(len(a),len(b)),exact=sum(x==y for x,y in zip(a,b)),unequal=sum(x!=y for x,y in zip(a,b)),unpaired=abs(len(a)-len(b))))
 result=dict(status='SCIENCE103_SIX_CONTEXT_FRESH_PHYSICAL_SOURCE_NATIVE_COLD_ROOT_RECEIPTS_AND_NEGATIVE_READ_PASS',actual_fresh_reader_source=actor,contexts=results,original_HTTP_regular_members_read=original_members,producer_control_observations=producer_controls,independent_native_control_rechecks=independent_native_controls,native_pairs=pairs,native_selected_pairs=len(pairs),native_exact_pairs=sum(x['exact'] for x in pairs),native_unequal_pairs=sum(not x['exact'] for x in pairs),frame_pairs=frame_pairs,selected_frame_pairs=sum(x['selected_pairs'] for x in frame_pairs),exact_frame_pairs=sum(x['exact'] for x in frame_pairs),unequal_frame_pairs=sum(x['unequal'] for x in frame_pairs),unpaired_frames=sum(x['unpaired'] for x in frame_pairs),unequal_source_level_cause='NOT_ESTABLISHED',universal_cross_host_bitwise_qualified=False,native_four_qualified=True,canonical_admitted=False,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',production_default_B1_patch_selected=False,model_executions=0,compiler_executions=0,completed_models_reexecuted=0,excluded_pair_actual_selections=0,root_task_active=True)
 assert current_head==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 original=json.loads(native_ar.read('audit/INDEPENDENT_NATIVE103_SIX_CONTEXT_READ_V1.json'));assert result==original,'Changed reconstructed original native facts or roles'
 return dict(status='CURRENT103_SOURCE_BOUND_RETAINED_SIX_CONTEXT_PHYSICAL_NATIVE_AND_NEGATIVE_RECHECK_PASS',actual_retained_native_source=NATIVE_SOURCE,original_independent_reader_source=original['actual_fresh_reader_source'],original_API_custody=original_API_custody,retained_independent_qualification=result,current_source_bindings_rechecked=True,old_closed_source_or_science_owners_executed=False,compiler_executions=0,model_executions=0)

def previous102(pins):
 """Read actual original admitted reports and signatures; never rerun the closed owner."""
 import hashlib
 code=RetainedArchive(pins['code102']);meta=RetainedArchive(pins['metadata102']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors'];assert ca['M']=='34580a55db3305e30b538bb22d8f7153e4729fde' and ca['PR']==2074 and ca['hard_guard_observed_tool_chunk']=='c5eaff' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4 and ca['canonical_admitted'];assert ma['P']==ca['M'] and ma['M']=='be4eb8dd0beb8acf436974ef876ff854835d732d' and ma['PR']==2075 and ma['hard_guard_observed_tool_chunk']=='c6f8a4'
 def commit(raw,sha,tree):assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()
 reports=[]
 for label in ['C','S','M']:
  commit(code.read(label+'_RAW_COMMIT102.bin'),ca[label],ca['actual_tree']);q=json.loads(code.read(label+'102.json'));assert q.pop('actual_head')==ca[label] and q['scope'].pop('actual_head')==ca[label] and q['actual_tree']==ca['actual_tree'] and q['scope']['default_application_compile_closure_files']==290 and not q['old_closed_owners_executed'] and not q['old_owner_HEAD_projected'];reports.append(q)
  controls=json.loads(code.read(label+'_CONTROLS102.json'));assert controls['actual_head']==ca[label] and controls['count']==102
 assert reports[0]==reports[1]==reports[2];r=reports[2];science=r['current_selected102'];assert science['native_contexts']==4 and science['full_declared_image_words']==15250 and science['real_water_refusals']==science['real_missing_heat_refusals']==6 and science['unequal_native_pairs']==16 and science['unequal_trace_frame_pairs']==1248 and science['unpaired_trace_frames']==16
 scopes=[]
 for label in ['C','S','M']:
  commit(meta.read('METADATA_'+label+'_RAW_COMMIT102.bin'),ma[label],ma['actual_tree']);q=json.loads(meta.read('METADATA_'+label+'_SCOPE102_V1.json'));assert q.pop('actual_metadata_head')==ma[label] and q['code_M']==ca['M'] and not q['sealed_code_or_science_owner_executed'];scopes.append(q);c=json.loads(meta.read('METADATA_'+label+'_CONTROLS102_V1.json'));assert c['count']==10 and c['actual_metadata_head']==ma[label]
 assert scopes[0]==scopes[1]==scopes[2]
 own={'integration/nomacro-science102/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']};assert set(git('diff','--name-only',ca['M'],ma['M']).decode().splitlines())==own
 http_reports=0
 for phase in ['PR','M']:
  p=code.manifest['source_HTTP_custody'][phase];body=git('show',p['data']+':'+p['path']);assert len(body)==p['bytes'] and H(body)==p['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;head=ca['S'] if phase=='PR' else ca['M'];wanted=json.loads(code.read(('S' if phase=='PR' else 'M')+'102.json'))
  for name in z.namelist():
   if not name.endswith('.zip'):continue
   nested=zipfile.ZipFile(io.BytesIO(z.read(name)));assert nested.testzip() is None
   for name in nested.namelist():
    if pathlib.PurePosixPath(name).name not in ['RESULT.json','nomacro-science102.json']:continue
    observed=json.loads(nested.read(name));assert observed['actual_head']==head and observed==wanted;http_reports+=1
 assert http_reports==6
 for a in [code,meta]:
  for name in a.manifest['files']:a.read(name)
 return dict(actual_code_admission={k:ca[k] for k in ['P','C','S','M','actual_tree','PR','genuine_S_retained_ref','hard_guard_observed_tool_chunk']},actual_metadata_admission={k:ma[k] for k in ['P','C','S','M','actual_tree','PR','hard_guard_observed_tool_chunk']},all_actual_C_genuineS_M_reports_and_raw_commits_read=True,all_six_original_source_HTTP_reports_read=True,reused_bounded_public102=science,actual_retained_canonical101=r['actual_retained_canonical101'],original102_unselected_PR_contexts=ca['original102_unselected_PR_contexts'],original102_unselected_canonical_contexts=ca['original102_unselected_canonical_contexts'],original_first_C1_PR_failure_preserved=ca['original_first_C1_PR_failure_preserved'],original_C1_unselected_contexts=ca['original_C1_unselected_contexts'],original102_metadata_unselected_contexts=meta.manifest['automatic_context_cut'],current_immutable_physical_dependency_reuse_only=True,closed_source_or_science_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0)
