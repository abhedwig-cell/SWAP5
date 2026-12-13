"""Independent actual native bodies, private rollback, source and full energy books."""
import io,itertools,json,pathlib,struct,subprocess,sys,zipfile
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science102.evidence import LogicalPath
from tests.nomacro_science104.ledger import audit
from tests.nomacro_science105.current_public import LOCAL104
from app.soil_energy08.protocol import frames
from app.soil_energy08.water_acceptance import render as water_render
from app.soil_energy105 import private_source,bridge_source,backend
NATIVE_SOURCE='1ed9bc83adddc8a1b36a9b840efde5e9700f0422'

def previous104(pins):
 """Verify actual accepted signatures/roles once; return compact custody locators."""
 import copy,hashlib
 code=RetainedArchive(pins['unchanged_science104_code_admission']);meta=RetainedArchive(pins['unchanged_science104_metadata_admission']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['PR']==2078 and ca['M']==ma['P']=='17665a003f2aec40d836c4d6539832f02e91fced' and ca['canonical_admitted'] is True and ca['hard_guard_observed_tool_chunk']=='84b96c' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert ma['PR']==2079 and ma['M']=='3a0420f465d29ef5642459925303239aa8b5434c' and ma['hard_guard_observed_tool_chunk']=='acd449' and not ma['sealed_code_or_science_owner_executed']
 normalized=[];reports={};scopes={};rows={}
 def commit(raw,sha,tree):assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()
 for actor in ['C','S','M']:
  raw=code.read(actor+'104.json');r=json.loads(raw);assert r['actual_head']==r['scope']['actual_head']==ca[actor] and r['actual_tree']==ca['actual_tree'];commit(code.read(actor+'_RAW_COMMIT104.bin'),ca[actor],ca['actual_tree'])
  c=json.loads(code.read(actor+'_CONTROLS104.json'));assert c['count']==89 and c['compiler_executions']==c['model_executions']==0
  report=copy.deepcopy(r);report.pop('actual_head');report['scope'].pop('actual_head');normalized.append(report);reports[actor]=r
  scope_raw=meta.read('METADATA_'+actor+'_SCOPE104_V1.json');s=json.loads(scope_raw);assert s['actual_metadata_head']==ma[actor] and s['code_M']==ca['M'] and not s['sealed_code_or_science_owner_executed'] and s['all_other_source_application_input_evidence_and_closed_owners_literal']
  commit(meta.read('METADATA_'+actor+'_RAW_COMMIT104.bin'),ma[actor],ma['actual_tree']);assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS104_V1.json'))['count']==10;scopes[actor]=s
  rows[actor]=dict(code_source_report=dict(pin=pins['unchanged_science104_code_admission'],member=actor+'104.json',bytes=len(raw),sha256=H(raw)),metadata_scope_report=dict(pin=pins['unchanged_science104_metadata_admission'],member='METADATA_'+actor+'_SCOPE104_V1.json',bytes=len(scope_raw),sha256=H(scope_raw)),code_actual_commit=ca[actor],metadata_actual_commit=ma[actor],coherent_source_controls=89,metadata_controls=10)
 assert normalized[0]==normalized[1]==normalized[2]
 science=reports['M']['current_selected104'];assert science['native_four_qualified'] and science['independent_read_controls']==42 and science['native_unequal_pairs']==16 and science['unequal_frame_pairs']==2560 and science['unpaired_frames']==0
 assert reports['M']['actual_retained_canonical103']['unchanged102_thermal_callback_words']==15250
 assert ca['original_PR_HTTP_equals_genuine_S'] and ca['original_canonical_HTTP_equals_actual_M'] and ca['original104_code_main_preview_roles'] and ca['original_early_draft_contexts'] and ca['original_source_control_harness_failure_preserved']
 source_HTTP=[]
 for phase,pin in code.manifest['source_HTTP_custody'].items():
  raw=git('cat-file','blob',pin['data']+':'+pin['path']);assert len(raw)==pin['bytes'] and H(raw)==pin['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for info in z.infolist():
   if not info.is_dir():z.read(info)
  source_HTTP.append(dict(phase=phase,pin=pin,all_original_capsule_member_CRCs_read=True))
 return dict(status='ACTUAL_CANONICAL104_CODE_METADATA_SIGNATURES_SOURCE_REPORTS_SCIENCE_AND_ORIGINAL_ROLES_REUSED',code_admission={k:ca[k] for k in ['PR','P','C','S','M','actual_tree','hard_guard_observed_tool_chunk','PR_selected_terminal_success','canonical_selected_terminal_success','canonical_admitted']},metadata_admission=ma,original_source_and_metadata_report_custody=rows,original_source_HTTP_custody_read=source_HTTP,unchanged102_public_thermal_callback_words=15250,prior104_energy_native_contexts=6,prior104_unequal_native_pairs=16,prior104_unequal_frame_pairs=2560,prior104_unpaired_frames=0,all_original_early_draft_source_harness_preview_failure_and_censor_roles_preserved=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False)

def selected(pins):
 actor=git('rev-parse','HEAD').decode().strip();HEAD=NATIVE_SOURCE;native_data=RetainedArchive(pins['native105']);assert not git('status','--porcelain')
 cut=native_data.manifest['original_HTTP_cut'];assert cut['actual_source']==HEAD and cut['run']==49128076580 and cut['original_run_conclusion']=='success' and len(cut['jobs'])==2 and all(j['conclusion']=='success' for j in cut['jobs'])
 run=json.loads(native_data.read('original-http/ORIGINAL_RUN_API.json'));jobs=json.loads(native_data.read('original-http/ORIGINAL_JOBS_API.json'));assert run['head_sha']==HEAD and run['head_branch']=='codex/nomacro-science105-private-b1-rollback' and run['event']=='push' and run['conclusion']=='success' and jobs['total_count']==2
 local=RetainedArchive(pins['local105']);old=RetainedArchive(LOCAL104);original=RetainedArchive(dict(data='5824f1ea69bb819bcd6a884cfe822306592f71c5',path='integration/nomacro-science102/RAW/SCIENCE102_LOCAL_PUBLIC_ENERGY_NATIVE_AND_REAL_CALLBACK_ROLLBACK_V1.zip',sha256='b4c1a9f539bdb44a448f843d84e688b08537906bcc071ef9191b04b81b6b319e'))
 definitions={};opened=[];original_members=0
 for opt in ['O0','O2']:
  definitions['local-'+opt]=dict(read=local.read,energy='local-'+opt+'/public/build/energy',parent=LogicalPath(old.read,'local-'+opt+'/build/parent'),provider=LogicalPath(original.read,'original-public-provider/provider'),case=LogicalPath(old.read,'qualified-inputs/bare-surface'),observation='local-'+opt+'/public/observation/public',callback='local-'+opt+'/callback',compiled='7086caf3a53409bf5974d71162457a52d294b2fb')
 for row in cut['artifacts']:
  body=native_data.read('original-http/'+str(row['id'])+'.zip');assert len(body)==row['bytes'] and H(body)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;opened.append(z);index=json.loads(native_data.read('original-http/'+str(row['id'])+'-MEMBERS.json'))
  meta=json.loads(native_data.read('original-http/'+str(row['id'])+'-ORIGINAL_API.json'));assert meta['workflow_run']['head_sha']==HEAD and meta['workflow_run']['id']==49128076580 and meta['digest']=='sha256:'+H(body)
  for name,pin in index.items():b=z.read(name);assert len(b)==pin['bytes'] and H(b)==pin['sha256'];original_members+=1
  q=json.loads(z.read('NATIVE105.json'));assert q['status']=='NATIVE105_TWO_CURRENT_HOST_PRIVATE_B1_RESTORE_LITERAL_CALLBACK_PRESERVATION_FULL_DECLARED_ENERGY_AND_COLD_PASS' and q['actual_source']==HEAD and q['actual_thermal_driver_processes']==16 and q['actual_public_model_child_processes']==8
  provider=json.loads(z.read('provider-build/provider/PREPARED.json'));assert provider['original_model_executions']==0 and provider['floating_point_profile']['id']=='gnu-x86_64-separate-ops-v1'
  for opt in ['O0','O2']:
   name=('windows-' if 'windows' in row['name'] else 'ubuntu-')+opt
   definitions[name]=dict(read=z.read,energy=opt+'/selected-build/energy',parent=LogicalPath(z.read,opt+'/parent-build/parent'),provider=LogicalPath(z.read,'provider-build/provider'),case=LogicalPath(z.read,'inputs/bare-surface'),observation=opt+'/observation/public',callback=opt+'/callback',compiled=HEAD,actual_host=row['actual_host'],compiler_sha256=q['compiler_sha256'],runtime_sha256=q['current_native_runtime_sha256'])
 assert len(definitions)==6
 generated,source_inverse=private_source.render();bridge,bridge_inverse=bridge_source.render();source_cache={};checksum_cache={}
 def opaque(body):
  assert len(body)>=104;h=struct.unpack_from('<13q',body);assert h[0]==int('4231505249563135',16) and h[1]>=1 and h[2:6]==(5000,3,-1,3) and h[10:12]==(8,8)
  assert h[6:10]==tuple(int.from_bytes(bytes.fromhex(private_source.MEMBER_SHA[i:i+16]),'big',signed=True) for i in range(0,64,16))
  assert len(body)==104+8*(8*h[2]+2+max(h[4],0)+max(h[5],0))
  sha=H(body)
  if sha not in checksum_cache:
   v=int('105B105B105B105B',16);mask=(1<<64)-1
   for x in body[104:]:v=(((v<<1)&mask)|(v>>63))^x
   checksum_cache[sha]=v
  assert checksum_cache[sha]==h[12]%(1<<64),'Private payload checksum differs'
  return h

 def bound(d):
  energy=LogicalPath(d['read'],d['energy']);parent=d['parent'];case=d['case'];provider=d['provider'];meta=json.loads((energy/'BUILD.json').read_bytes());p=(parent/'BUILD.json').read_bytes()
  assert meta['actual_source']==d['compiled'] and meta['parent_BUILD']==json.loads(p) and meta['parent_BUILD_sha256']==H(p)
  for name,pin in meta['parent_BUILD']['binding']['inputs'].items():assert H((case/name).read_bytes())==pin
  before=(parent/'headcalc.f90').read_bytes();after=(energy/'energy_water_headcalc.f90').read_bytes();assert water_render(before)==after
  numerical=meta['water_acceptance'];assert numerical['policy']=='energy-cell-stock-v1' and numerical['cell_and_column_Newton_limit_kg_m2']==1e-13 and numerical['physical_equations_changed'] is False and numerical['stock_or_port_adjustment'] is False and numerical['parent_headcalc_sha256']==H(before) and numerical['generated_headcalc_sha256']==H(after) and numerical['object_sha256']==H((energy/'energy_water_headcalc.o').read_bytes())
  record=meta['private_B1_rollback'];backend.validate(energy,record)
  assert (energy/'private_b1_temperature.f90').read_bytes()==generated and (energy/'selected_private_temperature.f90').read_bytes()==bridge
  assert record['legacy_flags']==backend.LEGACY_FLAGS and record['original_archive_or_provider_modified'] is False and record['all_private_water_crop_state_qualified'] is False
  assert H((provider/'build/swap-obj/temperature.o').read_bytes())==record['original_provider_temperature_object_sha256']==meta['original_temperature_object_sha256']
  assert meta['legacy_B1_sources_changed'] and meta['existing_legacy_objects_recompiled'] and meta['original_archive_or_provider_modified'] is False
  link=meta['commands'][-1];assert sum(pathlib.PurePath(p.replace('\\','/')).name=='private_b1_temperature.o' for p in link)==1 and not any(pathlib.PurePath(p.replace('\\','/')).name=='temperature.o' for p in link)
  for name,pin in meta['parent_BUILD']['identity']['donor_objects'].items():assert H((provider/('build/swap-obj/'+name)).read_bytes())==pin
  expected={**meta['sources'],**meta['runtime_sources']};key=(meta['actual_source'],tuple(sorted(expected)))
  if key not in source_cache:source_cache[key]=blobs(meta['actual_source'],sorted(expected))
  actual=source_cache[key];now=blobs(HEAD,sorted(expected))
  for path,pin in expected.items():
   body=actual[path];lf=body.replace(b'\r\n',b'\n');assert pin in {H(body),H(lf),H(lf.replace(b'\n',b'\r\n'))} and now[path].replace(b'\r\n',b'\n')==lf,('Unbound selected build',path)
  exe='energy08-donor.exe' if meta['parent_BUILD']['identity']['target'].startswith('x86_64-w64') else 'energy08-donor';assert H((energy/exe).read_bytes())==meta['donor_sha256']
  kernel='day_kernel.exe' if exe.endswith('.exe') else 'day_kernel';assert (energy/kernel).read_bytes()==(parent/kernel).read_bytes() and H((energy/kernel).read_bytes())==meta['kernel_sha256']
  return meta,dict(actual_compile_source=meta['actual_source'],compiled_and_runtime_source_files=len(expected),selected_B1_source_full_inverse_and_private_bridge_exact=True,all_original_input_and_provider_hashes_exact=True,generated_strict_water_owner_exact=True,actual_binary_hashes_exact=True)

 results={};images={};sequences={};controls={};private_contexts={}
 for name,d in definitions.items():
  meta,binding=bound(d);out=LogicalPath(d['read'],d['observation']);report=json.loads((out/'CURRENT104.json').read_bytes());assert report['status']=='CURRENT_PUBLIC_SURFACE104_COMPLETE_FIXED_ORIGIN_SOIL_SKIN_ENERGY_AND_NATIVE_COLD_PASS' and report['actual_model_child_processes']==4 and report['logical_model_calls']==2 and report['compiler_executions']==0
  actual=json.loads((out/'full/BINDING.json').read_bytes());assert actual==report['binding'] and actual['build']['private_B1_rollback']==meta['private_B1_rollback'] and actual['build']['water_acceptance']==meta['water_acceptance']
  def rows(kind):
   p=out/kind/'original';soil=list(frames(p/'energy08-trace.txt'));skin=(p/'energy16-surface.txt').read_text().splitlines();assert len(soil)==len(skin)>0;result=[]
   for f,s in zip(soil,skin):
    fields=s.split();assert fields[0]=='ENERGY16_SURFACE' and len(fields)==21;v=list(map(float,fields[1:]));assert v[:2]==list(f[:2]);result.append((f,v))
   return result
  full=rows('full');cold=rows('cold');assert [x for x in full if x[0][0]>=full[0][0][0]+1-1e-8]==cold
  def native(kind):
   with zipfile.ZipFile(io.BytesIO((out/kind/'accepted-column-1-day-2.zip').read_bytes())) as z:assert z.testzip() is None;return {k:z.read(k) for k in ['result.end','macro.bin']}
  a=native('full');assert a==native('cold');images[name]=a;sequences[name]=full
  fullbook=audit(full,keep=True);coldbook=audit(cold,keep=True);assert fullbook==report['independent_full'] and coldbook==report['independent_cold'];controls[name]={}
  for control in ['initial-stock','radiation-sign','omit-vapor','reverse-vapor','vapor-units','omit-gas','prefix-drift']:
   try:audit(full,control)
   except AssertionError as e:controls[name][control]=str(e)
   else:raise AssertionError(('Undiscriminating whole energy read',name,control))
  callback=LogicalPath(d['read'],d['callback']);c=json.loads((callback/'CALLBACK105.json').read_bytes());assert c['actual_thermal_driver_processes']==8 and c['legacy_flags']==backend.LEGACY_FLAGS
  private_contexts[name]={}
  for label in ['water-imbalance','cold-post-solve']:
   def raw(variant,file):return (callback/variant/label/file).read_bytes()
   comparisons=0
   for variant in ['old-compiled-caller-observed','private-observed','private-corrected']:
    for file in ['DIRECT_CONTROL_STATE.bin','CONTROL_VALUES.txt','REFUSAL_PHYSICAL_BEFORE.bin','REFUSAL_PHYSICAL_AFTER.bin','REFUSAL_INPUT_BEFORE.bin','REFUSAL_INPUT_AFTER.bin','UNWRAPPED_ORIGINAL_MUTATED.bin','RETRY_STATE.bin','energy08-trace.txt','energy10-boundary.txt','REFUSAL.txt']:
     assert raw(variant,file)==raw('literal-original',file);comparisons+=1
   def private(variant,stage):return raw(variant,'PRIVATE105_'+stage+'.bin')
   before=private('private-observed','BEFORE');after=private('private-observed','AFTER_REFUSAL');assert before!=after and private('private-observed','DIRECT')==private('private-observed','RETRY')
   first=private('private-corrected','BEFORE');last=private('private-corrected','AFTER_REFUSAL');direct=private('private-corrected','DIRECT');retry=private('private-corrected','RETRY')
   for body in [before,after,first,last,direct,retry]:opaque(body)
   assert first==last and direct==retry
   # Independent non-executing reader controls: a real original refused image
   # must fail equality; a changed payload must fail checksum validation.
   assert first!=after;bad=bytearray(retry);bad[-1]^=1
   try:opaque(bytes(bad))
   except AssertionError:pass
   else:raise AssertionError('Changed private payload passed independent checksum')
   status=list(map(int,raw('private-corrected','REFUSAL.txt').split()));assert status[0]==(2 if label=='water-imbalance' else 6) and status[1]==status[2]
   private_contexts[name][label]=dict(snapshot_bytes=len(first),payload_bytes=len(first)-104,actual_original_payload_changed_bytes=sum(a!=b for a,b in zip(before[104:],after[104:])),corrected_private_refusal_exact=True,corrected_complete_direct_retry_exact=True,public_literal_preservation_file_comparisons=comparisons,actual_refusal_status=status[0],producer_actual_private_import_controls=2,independent_private_controls=2)
  results[name]=dict(full={k:v for k,v in fullbook.items() if k!='prefixes'},cold={k:v for k,v in coldbook.items() if k!='prefixes'},actual_build_binding=binding,complete_native_own_cold_exact=True,all_raw_physical_cold_suffix_exact=True,actual_host=d.get('actual_host'),compiler_sha256=d.get('compiler_sha256'),runtime_sha256=d.get('runtime_sha256'))
 pairs=[];framepairs=[]
 for left,right in itertools.combinations(definitions,2):
  for part,b in images[left].items():other=images[right][part];pairs.append(dict(left=left,right=right,part=part,exact=b==other,left_bytes=len(b),right_bytes=len(other),left_sha256=H(b),right_sha256=H(other)))
  aa,bb=sequences[left],sequences[right];framepairs.append(dict(left=left,right=right,selected_pairs=min(len(aa),len(bb)),exact=sum(x==y for x,y in zip(aa,bb)),unequal=sum(x!=y for x,y in zip(aa,bb)),unpaired=abs(len(aa)-len(bb))))
 r=dict(status='SCIENCE105_SIX_CONTEXT_FRESH_PRIVATE_B1_RESTORE_LITERAL_PRESERVATION_FULL_DECLARED_ENERGY_NATIVE_COLD_AND_CONTROLS_PASS',actual_fresh_reader_source=HEAD,contexts=results,private_contexts=private_contexts,energy_controls=controls,independent_energy_controls=sum(map(len,controls.values())),independent_private_controls=24,public_literal_file_comparisons=396,original_HTTP_regular_members_read=original_members,native_pairs=pairs,native_selected_pairs=len(pairs),native_exact_pairs=sum(x['exact'] for x in pairs),native_unequal_pairs=sum(not x['exact'] for x in pairs),frame_pairs=framepairs,selected_frame_pairs=sum(x['selected_pairs'] for x in framepairs),exact_frame_pairs=sum(x['exact'] for x in framepairs),unequal_frame_pairs=sum(x['unequal'] for x in framepairs),unpaired_frames=sum(x['unpaired'] for x in framepairs),unequal_source_level_cause='NOT_ESTABLISHED',universal_cross_host_bitwise_qualified=False,native_four_qualified=True,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',all_private_water_crop_rollback_qualified=False,cold_process_private_memory_equality=False,model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0,root_task_active=True)
 assert r==native_data.manifest['independent_qualification'],'Retained original six-context observation changed'
 r.update(original_fresh_reader_source=HEAD,current_binding_rechecked_at=actor,old_closed_owners_executed=False)
 assert git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain');return r
