"""Pure current readers over exact source-bound public-energy archives."""
import copy,hashlib,io,itertools,json,zipfile
from functools import lru_cache
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science102.application import physical,native
from tests.nomacro_science102.run_probe import read as callback_read
from app.soil_energy08.protocol import frames
from app.soil_energy08.original_project import inputs
from app.soil_energy08.water_acceptance import render

@lru_cache(maxsize=24)
def archive(data,path,sha):return RetainedArchive(dict(data=data,path=path,sha256=sha))
def ar(pin):return archive(pin['data'],pin['path'],pin['sha256'])
def member(a,name):
 if name in a.manifest['files']:return a.read(name)
 row=a.manifest['external_unchanged_member_locators'][name];body=member(ar(row['pin']),row['logical_member']);assert len(body)==row['bytes'] and H(body)==row['sha256'];return body
def load(a,name):return json.loads(member(a,name))
def raw_commit(raw,sha,tree):
 assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()
@lru_cache(maxsize=16)
def source_bytes(actor,paths):return blobs(actor,paths)
def build_binding(build,case):
 meta=json.loads((build/'energy/BUILD.json').read_bytes());parent=(build/'parent/BUILD.json').read_bytes();assert meta['parent_BUILD']==json.loads(parent) and meta['parent_BUILD_sha256']==H(parent)
 for name,sha in meta['parent_BUILD']['binding']['inputs'].items():assert H((case/name).read_bytes())==sha
 before=(build/'parent/headcalc.f90').read_bytes();generated=(build/'energy/energy_water_headcalc.f90').read_bytes();assert render(before)==generated
 n=meta['water_acceptance'];assert n['policy']=='energy-cell-stock-v1' and n['cell_and_column_Newton_limit_kg_m2']==1e-13 and n['physical_equations_changed'] is False and n['stock_or_port_adjustment'] is False
 assert n['parent_headcalc_sha256']==H(before) and n['generated_headcalc_sha256']==H(generated) and n['object_sha256']==H((build/'energy/energy_water_headcalc.o').read_bytes())
 expected={**meta['sources'],**meta['runtime_sources']};old=source_bytes(meta['actual_source'],tuple(sorted(expected)));current=source_bytes(git('rev-parse','HEAD').decode().strip(),tuple(sorted(expected)))
 for path,sha in expected.items():
  body=old[path];lf=body.replace(b'\r\n',b'\n');assert sha in {H(body),H(lf),H(lf.replace(b'\n',b'\r\n'))},('Unbound actual compile/runtime source',path)
  assert current[path].replace(b'\r\n',b'\n')==lf,('Changed qualified actual physical dependency',path)
 policy=old['app/soil_energy08/water_acceptance.py'].replace(b'\r\n',b'\n');assert n['source_sha256'] in {H(policy),H(policy.replace(b'\n',b'\r\n'))}
 executable='energy08-donor.exe' if (meta['parent_BUILD']['identity']['target'].startswith('x86_64-w64')) else 'energy08-donor'
 assert H((build/('energy/'+executable)).read_bytes())==meta['donor_sha256'] and meta['legacy_B1_sources_changed'] is False
 return dict(actual_compile_source=meta['actual_source'],compiled_and_runtime_source_files=len(expected),all_current_physical_bodies_identical_after_explicit_line_ending_decode=True,generated_water_owner_full_parent_inverse_and_policy_exact=True,all_original_input_hashes_exact=True)

class LogicalPath:
 def __init__(self,reader,path=''):self.reader,self.path=reader,path;self.buffer=None
 def __truediv__(self,name):return LogicalPath(self.reader,(self.path+'/'+str(name)).strip('/'))
 def __str__(self):return self.path
 def read_bytes(self):return self.reader(self.path)
 def read_text(self,encoding='utf8'):return self.read_bytes().decode(encoding).replace('\r\n','\n').replace('\r','\n')
 def stream(self):
  if self.buffer is None:self.buffer=io.BytesIO(self.read_bytes())
  return self.buffer
 def read(self,n=-1):return self.stream().read(n)
 def seek(self,*args):return self.stream().seek(*args)
 def tell(self):return self.stream().tell()
 def seekable(self):return True
 def readable(self):return True

def normalize(q):
 q=copy.deepcopy(q)
 def visit(v):
  if isinstance(v,dict):
   v.pop('actual_source_auditor',None)
   for child in v.values():visit(child)
  elif isinstance(v,list):
   for child in v:visit(child)
 visit(q);return q

def zip_body(body,sha):
 assert H(body)==sha;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;return z

def controls(path,case):
 c=json.loads((path/'CONTROLS102.json').read_bytes());assert c['count']==11 and c['locally_valid_drift_frames']==6 and c['model_executions']==c['compiler_executions']==0
 for row in c['controls']:
  p=path/(row['name']+'.txt');assert H(p.read_bytes())==row['sha256']
  try:physical(p,case)
  except (AssertionError,ValueError) as e:assert type(e).__name__==row['exception'] and str(e)==row['reason'],('Changed refusal mechanism',row['name'])
  else:raise AssertionError(('Accepted synthetic forged book',row['name']))
 for i in range(6):physical(path/('locally-valid-drift-'+str(i)+'.txt'),case)
 assert 'cumulative' in c['controls'][-1]['reason'].lower();return 11

def selected(pins):
 local,first,current=[ar(pins[k]) for k in ['local102','first_native102','native102']];mf=current.manifest;old=first.manifest
 assert mf['native_four_qualified'] and mf['bounded_public_energy_profile_qualified'] and not mf['whole_SWAP_energy_qualified'] and old['original_Ubuntu_job_FAILED'] and old['original_Windows_both_contexts_PASS']
 win=zip_body(member(first,'original-http/16668882333.zip'),'b160b9afdf2744cca379f621fa64efd477c23354cff9efa050522e73421500c6');ub=zip_body(member(first,'original-http/16668877480.zip'),'8e523683c1a03b6b38fb7219debb1459154c370547ff73dd400e5dacf3c8eb9e');corrected=zip_body(member(current,'corrected-native-http/16668814314.zip'),'563d6c6c043c354a73bff6da000d724933dab0e2c6451f8a9a82e4556e4386c7')
 first_run=load(first,'original-http/ORIGINAL_RUN_API.json');assert first_run['id']==49097025675 and first_run['head_sha']=='be0cc748adf1e4e3e7f5fb61307c7f2afa8c0010' and first_run['conclusion']=='failure'
 second_run=load(current,'corrected-native-http/ORIGINAL_CORRECTED_RUN_API.json');assert second_run['id']==49098464713 and second_run['head_sha']=='6eee9152b1b3ee8855b206e071d58ce5fa462b78' and second_run['conclusion']=='success'
 original_win=json.loads(win.read('NATIVE102.json'));original_ub=json.loads(ub.read('NATIVE102.json'));recovered=json.loads(corrected.read('CORRECTED_NATIVE102.json'))
 assert original_win['status']=='NATIVE102_TWO_CURRENT_PUBLIC_OPTIMIZATION_CONTEXTS_PASS' and original_ub['exception']=='PermissionError' and recovered['status']=='CORRECTED_UBUNTU102_REMAINING_GATES_PASS_UNCHANGED_WINDOWS_AND_UBUNTU_O0_APPLICATION_REUSED'
 assert recovered['new_compile_only_calls']==32 and recovered['new_link_calls']==5 and recovered['new_archive_calls']==1 and recovered['new_actual_model_child_processes']==12 and not recovered['Windows_reexecuted'] and not recovered['Ubuntu_O0_application_reexecuted']
 failed=json.loads(ub.read('O0/probe/PROBE_RESULT102.json'));assert failed['exception']=='PermissionError' and all('pid' not in x for x in failed['children']) and failed['actual_model_child_processes']==1
 assert ub.getinfo('O0/build/energy/day_kernel').external_attr>>16==0o100755 and ub.getinfo('O0/probe-build/bundle/day_kernel').external_attr>>16==0o100644
 body=ub.read('O0/build/energy/day_kernel');assert body==ub.read('O0/probe-build/bundle/day_kernel')==corrected.read('CORRECTED_O0_DAY_KERNEL')
 local_reader=lambda n:member(local,n);definitions={}
 for opt in ['O0','O2']:
  definitions['local-'+opt]=(LogicalPath(local_reader,'local-'+opt+'/application'),LogicalPath(local_reader,'local-'+opt+'/probe'),LogicalPath(local_reader,'input-cache-qualified/heat-reversal'),LogicalPath(local_reader,'local-'+opt+'/probe-build'),LogicalPath(local_reader,'audit/INDEPENDENT_CONTROLS_'+opt),LogicalPath(local_reader,'local-'+opt+'/build'))
  definitions['Windows-'+opt]=(LogicalPath(win.read,opt+'/application'),LogicalPath(win.read,opt+'/probe'),LogicalPath(win.read,'inputs/heat-reversal'),LogicalPath(win.read,opt+'/probe-build'),LogicalPath(win.read,opt+'/independent-controls'),LogicalPath(win.read,opt+'/build'))
 definitions['Ubuntu-O0']=(LogicalPath(ub.read,'O0/application'),LogicalPath(corrected.read,'O0-probe'),LogicalPath(ub.read,'inputs/heat-reversal'),LogicalPath(ub.read,'O0/probe-build'),LogicalPath(corrected.read,'O0-independent-controls'),LogicalPath(ub.read,'O0/build'))
 definitions['Ubuntu-O2']=(LogicalPath(corrected.read,'O2/application'),LogicalPath(corrected.read,'O2/probe'),LogicalPath(ub.read,'inputs/heat-reversal'),LogicalPath(corrected.read,'O2/probe-build'),LogicalPath(corrected.read,'O2/independent-controls'),LogicalPath(corrected.read,'O2/build'))
 original=load(current,'independent-fresh/INDEPENDENT_NATIVE102_FULL_READ_V1.json');reports={};natives={};traces={};producer_controls=fresh_controls=0
 for context,(app,probe,case,pb,negative,build) in definitions.items():
  s=inputs.switches((case/'swap.swp').read_text(encoding='cp1252'));assert all(s[k]==v for k,v in dict(SWTILL=0,SWMACRO=0,SWBOTB=6,SWDRA=0,SWFROST=0,SWSNOW=0,SWSOLU=0,SWHEA=1,SWCALT=2).items())
  full=physical(app/'full/original/energy08-trace.txt',case);combined=physical(app/'HOT_COLD_FIXED_ORIGINAL_TRACE.txt',case);state=callback_read(probe,app,case);before=original['contexts'][context]
  for actual,expected in [(full,before['full']),(combined,before['fixed_original_hot_cold_origin']),(state,before['real_callback'])]:assert normalize(actual)==normalize(expected)
  assert (pb/'E08_TEXT_before.bin').read_bytes()==(pb/'E08_TEXT_after.bin').read_bytes();producer_controls+=controls(negative,case)
  if not context.startswith('local-'):fresh_controls+=controls(LogicalPath(lambda n:member(current,n),'independent-fresh/'+context),case)
  binding=build_binding(build,case);reports[context]=dict(full=normalize(full),same_original_hot_cold_origin=normalize(combined),real_callback=normalize(state),actual_build_and_source_binding=binding);natives[context]=native(app/'full/accepted-column-1-day-2.zip');traces[context]=list(frames(app/'full/original/energy08-trace.txt'))
 npairs=nexact=fpairs=fexact=unpaired=0
 for a,b in itertools.combinations(definitions,2):
  assert natives[a].keys()==natives[b].keys()
  for name,body in natives[a].items():npairs+=1;nexact+=int(body==natives[b][name])
  aa,bb=traces[a],traces[b];fpairs+=min(len(aa),len(bb));fexact+=sum(x==y for x,y in zip(aa,bb));unpaired+=abs(len(aa)-len(bb))
 assert (npairs,nexact,fpairs,fexact,unpaired)==(30,14,2957,1709,16) and producer_controls==66 and fresh_controls==44
 nested=0
 for a,prefix,z,aid in [(first,'original-http/',win,16668882333),(first,'original-http/',ub,16668877480),(current,'corrected-native-http/',corrected,16668814314)]:
  index=load(a,prefix+str(aid)+'-MEMBERS.json')
  for name,row in index.items():body=z.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256'];nested+=1
 assert nested==3564
 return dict(status='CURRENT_PUBLIC102_SIX_CONTEXT_TRUE_STOCK_PRESCRIBED_HEAT_NATIVE_AND_REAL_CALLBACK_PROOFS_REAUDITED',contexts=reports,native_contexts=4,local_contexts=2,producer_control_observations=producer_controls,independent_native_control_rechecks=fresh_controls,real_water_refusals=6,real_missing_heat_refusals=6,full_declared_image_words=15250,actual_original_HTTP_members=nested,selected_native_pairs=npairs,exact_native_pairs=nexact,unequal_native_pairs=npairs-nexact,selected_trace_frame_pairs=fpairs,exact_trace_frame_pairs=fexact,unequal_trace_frame_pairs=fpairs-fexact,unpaired_trace_frames=unpaired,source_level_difference_cause='NOT_ESTABLISHED',original_first_failed_run_preserved=True,original_failed_probe_counter_is_prelaunch_attempt_not_start=True,unchanged_completed_models_not_reexecuted=True,universal_cross_host_bitwise_qualified=False,whole_coupled_water_step_rollback_qualified=False,universal_private_rollback_qualified=False,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0)

def previous101(pins):
 code,meta=[ar(pins[k]) for k in ['code101','metadata101']];ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors'];assert ca['PR']==2072 and ma['PR']==2073 and ca['M']==ma['P']=='8fe82aa1fd4ddfadd2db6d0412ee1392b9867c8c' and ma['M']=='5473e9a653f0f7c8e488c60721cc74c32f1d71a8';reports=[];scopes=[]
 assert ca['hard_guard_observed_tool_chunk']=='2a524e' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4 and meta.manifest['hard_guard_observed_exit0_tool_chunk']=='1be99e'
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT101.bin'),ca[label],ca['actual_tree']);q=load(code,label+'101.json');assert q.pop('actual_head')==ca[label] and q['scope'].pop('actual_head')==ca[label];reports.append(q)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);q=load(meta,'METADATA_'+label+'_SCOPE101_V1.json');assert q.pop('actual_metadata_head')==ma[label] and not q['sealed_code_or_science_owner_executed'];scopes.append(q);assert load(meta,'METADATA_'+label+'_CONTROLS101_V1.json')['count']==10
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2];r=reports[2];assert r['current_selected100']['accepted_callbacks']==r['current_selected101']['accepted_callbacks']==1368 and r['current_selected100']['unequal_binary_pairs']==2288 and r['current_selected101']['unequal_binary_pairs']==2320
 http_reports=0
 for phase,p in code.manifest['source_HTTP_custody'].items():
  raw=git('show',p['data']+':'+p['path']);assert len(raw)==p['bytes'] and H(raw)==p['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;head=ca['S'] if phase=='PR' else ca['M']
  for name in z.namelist():
   if not name.endswith('.zip'):continue
   nested=zipfile.ZipFile(io.BytesIO(z.read(name)));assert nested.testzip() is None
   for n in nested.namelist():
    if not n.endswith('.json'):continue
    try:q=json.loads(nested.read(n))
    except (ValueError,UnicodeDecodeError):continue
    if isinstance(q,dict) and q.get('actual_head')==head and 'current_selected101' in q:
     assert q['actual_tree']==ca['actual_tree'] and q.get('scope',q.get('source_scope'))['actual_head']==head
     for key in ['current_selected100','current_selected101','actual_retained_canonical99']:assert q[key]==r[key]
     http_reports+=1
 assert http_reports==6
 for a in [code,meta]:
  for name in a.manifest['files']:a.read(name)
 return dict(actual_code_admission={k:ca[k] for k in ['P','C','S','M','actual_tree','PR','hard_guard_observed_tool_chunk']},actual_metadata_admission={k:ma[k] for k in ['P','C','S','M','actual_tree','PR']},all_actual_C_genuineS_M_reports_and_raw_commits_read=True,all_six_original_source_HTTP_reports_read=True,reused_bounded_science100=r['current_selected100'],reused_bounded_science101=r['current_selected101'],actual_retained_canonical99=r['actual_retained_canonical99'],prior_failure_censor_and_unresolved_roles=r['prior_failure_censor_and_unresolved_roles'],original101_code_unselected_contexts={k:v for k,v in ca.items() if 'unselected' in k.lower()},original101_metadata_unselected_contexts=meta.manifest['automatic_context_cut'],current_immutable_physical_dependency_reuse_only=True,closed_source_or_science_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0)
