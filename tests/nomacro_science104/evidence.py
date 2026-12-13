"""Independent actual-source/binary/native and complete system books, six contexts."""
import io,itertools,json,pathlib,subprocess,sys,zipfile
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science102.evidence import LogicalPath,build_binding
from tests.nomacro_science104.ledger import audit
from app.soil_energy08.protocol import frames
NATIVE_SOURCE='c4f4a087a18bcd911dd623e16fe95d1e3138618d'
def previous103(pins):
 """Original accepted code/metadata reports and raw commits; no closed owners."""
 import hashlib,copy
 meta=RetainedArchive(pins['unchanged_science103_metadata_admission']);code=RetainedArchive(meta.manifest['code_admission_custody']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['M']=='c18e41821c69154976b0726ca382fa2e3164951d' and ca['PR']==2076 and ca['hard_guard_observed_tool_chunk']=='f311ea' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4 and ca['canonical_admitted'] is True
 assert ma['P']==ca['M'] and ma['M']=='bdff1dcb05c07c869a5801c271e8ae3a2645151e' and ma['PR']==2077 and ma['hard_guard_observed_tool_chunk']=='393aac' and ma['sealed_code_or_science_owner_executed'] is False
 reports={};scopes={};normalized=[]
 def commit(raw,sha,tree):assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()
 for actor in ['C','S','M']:
  r=json.loads(code.read(actor+'103.json'));assert r['actual_head']==r['scope']['actual_head']==ca[actor] and r['actual_tree']==ca['actual_tree'];commit(code.read(actor+'_RAW_COMMIT103.bin'),ca[actor],ca['actual_tree'])
  c=json.loads(code.read(actor+'_CONTROLS103.json'));assert c['count']==85 and c['model_executions']==c['compiler_executions']==0
  report=copy.deepcopy(r);report.pop('actual_head');report['scope'].pop('actual_head');normalized.append(report);reports[actor]=r
  s=json.loads(meta.read('METADATA_'+actor+'_SCOPE103_V1.json'));assert s['actual_metadata_head']==ma[actor] and s['code_M']==ca['M'] and s['all_other_source_application_input_evidence_and_closed_owners_literal'] and not s['sealed_code_or_science_owner_executed']
  commit(meta.read('METADATA_'+actor+'_RAW_COMMIT103.bin'),ma[actor],ma['actual_tree']);assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS103_V1.json'))['count']==10;scopes[actor]=s
 assert normalized[0]==normalized[1]==normalized[2]
 old=reports['M']['actual_retained_canonical102']['reused_bounded_public102'];assert old['full_declared_image_words']==15250 and old['real_water_refusals']==old['real_missing_heat_refusals']==6
 selected=reports['M']['current_selected103']['retained_independent_qualification'];assert selected['native_four_qualified'] and selected['producer_control_observations']==36 and selected['independent_native_control_rechecks']==24 and selected['native_unequal_pairs']==16 and selected['unequal_frame_pairs']==2896 and selected['unpaired_frames']==400
 assert ca['original_PR_HTTP_equals_genuine_S'] and ca['original_canonical_HTTP_equals_actual_M'] and ca['original103_code_main_preview_roles'] and ca['original_storage_path_attempt_preserved']
 source_HTTP=[]
 for phase,pin in code.manifest['source_HTTP_custody'].items():
  raw=git('cat-file','blob',pin['data']+':'+pin['path']);assert len(raw)==pin['bytes'] and H(raw)==pin['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for info in z.infolist():
   if not info.is_dir():z.read(info)
  source_HTTP.append(dict(phase=phase,pin=pin,all_original_capsule_member_CRCs_read=True))
 return dict(status='ACTUAL_CANONICAL103_CODE_AND_FOUR_FILE_METADATA_SIGNATURES_ORIGINAL_REPORTS_AND_ROLES_REUSED',code_admission=ca,metadata_admission=ma,original_source_reports=reports,original_metadata_scopes=scopes,original_source_HTTP_custody_read=source_HTTP,unchanged102_thermal_callback_words=15250,old_closed_owners_executed=False,old_owner_HEAD_projected=False,model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False)
def selected(pins):
 actor=git('rev-parse','HEAD').decode().strip();HEAD=NATIVE_SOURCE;native_data=RetainedArchive(pins['native104']);assert not git('status','--porcelain')
 cut=native_data.manifest['original_HTTP_cut'];assert cut['actual_source']==HEAD and cut['run']==49117024154 and cut['original_run_conclusion']=='success' and len(cut['jobs'])==2 and all(j['conclusion']=='success' for j in cut['jobs'])
 run=json.loads(native_data.read('original-http/ORIGINAL_RUN_API.json'));jobs=json.loads(native_data.read('original-http/ORIGINAL_JOBS_API.json'));assert run['head_sha']==HEAD and run['head_branch']=='codex/nomacro-science104-soil-surface-energy' and run['event']=='push' and run['conclusion']=='success' and jobs['total_count']==2
 local=RetainedArchive(pins['local104']);definitions={};opened=[];original_members=0
 for opt in ['O0','O2']:definitions['local-'+opt]=dict(read=local.read,root='local-'+opt,case='qualified-inputs/bare-surface',compiled='205dd5729d7881bc875dbfc807fcbb4e867ce818')
 for row in cut['artifacts']:
  body=native_data.read('original-http/'+str(row['id'])+'.zip');assert len(body)==row['bytes'] and H(body)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;opened.append(z);index=json.loads(native_data.read('original-http/'+str(row['id'])+'-MEMBERS.json'))
  meta=json.loads(native_data.read('original-http/'+str(row['id'])+'-ORIGINAL_API.json'));assert meta['workflow_run']['head_sha']==HEAD and meta['workflow_run']['id']==49117024154 and meta['digest']=='sha256:'+H(body)
  for name,pin in index.items():b=z.read(name);assert len(b)==pin['bytes'] and H(b)==pin['sha256'];original_members+=1
  q=json.loads(z.read('NATIVE104.json'));assert q['status']=='NATIVE104_TWO_CURRENT_HOST_PUBLIC_SOIL_SURFACE_FIXED_ORIGIN_ENERGY_AND_NATIVE_COLD_PASS' and q['actual_source']==HEAD and q['actual_model_child_processes']==8 and q['logical_model_calls']==4
  provider=json.loads(z.read('provider-build/provider/PREPARED.json'));assert provider['original_model_executions']==0 and provider['floating_point_profile']['id']=='gnu-x86_64-separate-ops-v1'
  for opt in ['O0','O2']:
   name=('windows-' if 'windows' in row['name'] else 'ubuntu-')+opt
   definitions[name]=dict(read=z.read,root=opt,case='inputs/bare-surface',compiled=HEAD,actual_host=row['actual_host'],compiler_sha256=q['compiler_sha256'],runtime_sha256=q['current_native_runtime_sha256'])
 assert len(definitions)==6
 results={};images={};sequences={};controls={}
 for name,d in definitions.items():
  root=LogicalPath(d['read']);build=root/d['root']/'build';case=root/d['case'];out=root/d['root']/'observation';binding=build_binding(build,case);assert binding['actual_compile_source']==d['compiled']
  b=json.loads((build/'energy/BUILD.json').read_bytes());report=json.loads((out/'CURRENT104.json').read_bytes());assert report['status']=='CURRENT_PUBLIC_SURFACE104_COMPLETE_FIXED_ORIGIN_SOIL_SKIN_ENERGY_AND_NATIVE_COLD_PASS' and report['actual_model_child_processes']==4 and report['logical_model_calls']==2 and report['compiler_executions']==0
  actual=json.loads((out/'full/BINDING.json').read_bytes());assert actual==report['binding'] and actual['energy_model']['contract']=='original-daily-bare-surface-energy16-v1' and actual['build']['water_acceptance']==b['water_acceptance']
  def rows(kind):
   path=out/kind/'original';soil=list(frames(path/'energy08-trace.txt'));skin=(path/'energy16-surface.txt').read_text().splitlines();assert len(soil)==len(skin)>0;result=[]
   for f,s in zip(soil,skin):
    p=s.split();assert p[0]=='ENERGY16_SURFACE' and len(p)==21;v=list(map(float,p[1:]));assert v[:2]==list(f[:2]);result.append((f,v))
   return result
  full=rows('full');cold=rows('cold');assert [x for x in full if x[0][0]>=full[0][0][0]+1-1e-8]==cold
  def native(kind):
   with zipfile.ZipFile(io.BytesIO((out/kind/'accepted-column-1-day-2.zip').read_bytes())) as z:assert z.testzip() is None;return {k:z.read(k) for k in ['result.end','macro.bin']}
  a=native('full');assert a==native('cold');images[name]=a;sequences[name]=full
  fullbook=audit(full,keep=True);coldbook=audit(cold,keep=True);assert fullbook==report['independent_full'] and coldbook==report['independent_cold']
  controls[name]={}
  for control in ['initial-stock','radiation-sign','omit-vapor','reverse-vapor','vapor-units','omit-gas','prefix-drift']:
   try:audit(full,control)
   except AssertionError as e:controls[name][control]=str(e)
   else:raise AssertionError(('Undiscriminating read control',name,control))
  results[name]=dict(full={k:v for k,v in fullbook.items() if k!='prefixes'},cold={k:v for k,v in coldbook.items() if k!='prefixes'},actual_build_binding=binding,complete_native_own_cold_exact=True,all_raw_physical_cold_suffix_exact=True,actual_host=d.get('actual_host'),compiler_sha256=d.get('compiler_sha256'),runtime_sha256=d.get('runtime_sha256'))
 pairs=[];framepairs=[]
 for left,right in itertools.combinations(definitions,2):
  for part,b in images[left].items():other=images[right][part];pairs.append(dict(left=left,right=right,part=part,exact=b==other,left_bytes=len(b),right_bytes=len(other),left_sha256=H(b),right_sha256=H(other)))
  a,b=sequences[left],sequences[right];framepairs.append(dict(left=left,right=right,selected_pairs=min(len(a),len(b)),exact=sum(x==y for x,y in zip(a,b)),unequal=sum(x!=y for x,y in zip(a,b)),unpaired=abs(len(a)-len(b))))
 r=dict(status='SCIENCE104_SIX_CONTEXT_FRESH_FULL_DECLARED_SYSTEM_ENERGY_SOURCE_NATIVE_COLD_AND_READ_CONTROLS_PASS',actual_fresh_reader_source=HEAD,contexts=results,controls=controls,independent_read_controls=sum(map(len,controls.values())),original_HTTP_regular_members_read=original_members,native_pairs=pairs,native_selected_pairs=len(pairs),native_exact_pairs=sum(x['exact'] for x in pairs),native_unequal_pairs=sum(not x['exact'] for x in pairs),frame_pairs=framepairs,selected_frame_pairs=sum(x['selected_pairs'] for x in framepairs),exact_frame_pairs=sum(x['exact'] for x in framepairs),unequal_frame_pairs=sum(x['unequal'] for x in framepairs),unpaired_frames=sum(x['unpaired'] for x in framepairs),unequal_source_level_cause='NOT_ESTABLISHED',universal_cross_host_bitwise_qualified=False,native_four_qualified=True,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0,root_task_active=True)
 assert r==native_data.manifest['independent_qualification'],'Retained original six-context observation changed'
 r.update(original_fresh_reader_source=HEAD,current_binding_rechecked_at=actor,old_closed_owners_executed=False)
 assert git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain');return r
