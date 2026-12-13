"""Read retained actual95 negatives,96 corrections and genuine prior admission."""
import io,itertools,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science94.evidence import selected94,selected92,unchanged_energy90,diagnostic93
from tests.nomacro_science95.read_actual95 import audit as audit95,controls as controls95,frames,NAMES
from tests.nomacro_science96.read_actual96 import audit as audit96,controls as controls96,verify_bindings
from tests.nomacro_science96.current_scope import BASE,expected_custody
def load(a,n):return json.loads(a.read(n))
def canonical94():
 p=expected_custody();code,meta,ops=[RetainedArchive(p[k]) for k in ['code94','metadata94','operations94']]
 ca,ma=code.manifest['actual_admission'],meta.manifest['actual_metadata_actors'];assert ca['PR']==2064 and ma['PR']==2065 and ca['M']==ma['P']=='63f7dceea21c3720fbdb7157446b7a1a9611dae3' and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='3fd3f2' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4 and meta.manifest['hard_guard_observed_exit0_tool_chunk']=='ffe935'
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT94.bin'),ca[label],ca['actual_tree']);r=load(code,label+'94.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);r=load(meta,'METADATA_'+label+'_SCOPE94_V1.json');assert r.pop('actual_metadata_head')==ma[label] and not r['sealed_code_or_science_owner_executed'];scopes.append(r)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 for name in ['CODE_PREVIEW_M_pull_request_LATEST_CONTROL.json','METADATA_C_pull_request_LATEST_CONTROL.json','METADATA_C_push_LATEST_CONTROL.json','METADATA_M_push_LATEST_CONTROL.json','METADATA_M_pull_request_LATEST_CONTROL.json']:
  cut=load(ops,name);assert cut['all_observed_terminal'] and all(row['status_before']=='completed' for row in cut['runs'])
 for name in ['CODE_PREVIEW_M_pull_request_LATEST_CONTROL.json','METADATA_M_pull_request_LATEST_CONTROL.json']:assert len(load(ops,name)['runs'])==143
 # Every retained whole code/metadata member is reread, including source HTTP
 # and complete original failed-job logs. No old owner is executed at this HEAD.
 for a in [code,meta]:
  for name in a.manifest['files']:a.read(name)
 return dict(actual_code_admission={k:ca[k] for k in ['P','C','S','M','actual_tree','PR','hard_guard_observed_tool_chunk']},actual_metadata_admission={k:ma[k] for k in ['P','C','S','M','actual_tree','PR']},all_actual_C_genuineS_M_reports_and_raw_commits_read=True,PR_selected_terminal_success=11,canonical_selected_terminal_success=4,original_failure_and_unresolved_roles=ca['prior_failure_and_unresolved_roles'],original94_unselected_contexts=ca['original94_unselected_canonical_contexts'],original94_PR_FCI107_selection_drift_failure=ca['original94_PR_FCI107_selection_drift_failure'],original94_metadata_M_FSI35_source_pin_failure=dict(run=49057205979,job=150900070588,original_failure_preserved=True,actual_model_executions='NOT_INFERRED'),closed_source_or_science_owners_executed=False,old_owner_HEAD_projected=False)
def read_all(a):
 for name in a.manifest['files']:a.read(name)
def original_http(a,number):
 custody=load(a,'audit/ORIGINAL_HTTP_CUSTODY'+str(number)+'_V1.json');out={};count=0
 for aid,row in custody['original_artifacts'].items():
  raw=a.read('native-http/'+aid+'.zip');assert 'sha256:'+H(raw)==row['original_artifact']['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  for name,p in row['original_HTTP_members'].items():b=z.read(name);assert len(b)==p['bytes'] and H(b)==p['sha256'];count+=1
  out[row['actual_model_context']]=z
 return out,count
def selected95():
 p=expected_custody();local,native=[RetainedArchive(p[k]) for k in ['local95','native95']]
 for a in [local,native]:read_all(a)
 assert local.manifest['counts']['actual_model_processes']==15 and local.manifest['counts']['failed_original_attempts']==3 and local.manifest['counts']['original_strict_inventory_energy_failure_frames']==244
 assert native.manifest['native_counts']['original_strict_inventory_failure_frames']==488 and native.manifest['native_counts']['actual_compiles']==868
 jobs=load(native,'audit/ORIGINAL_JOBS95.json')['jobs'];assert len(jobs)==4 and all(j['run_id']==49060833178 and j['head_sha']=='3535c4308ddc5cb4e557b2067f6d2e0193dacfe5' and j['conclusion']=='success' for j in jobs)
 zips,members=original_http(native,95);assert members==4052;images={};reports={};physical_controls=0
 for opt in ['O0','O2']:
  ctx='local-'+opt;images[ctx]={str(c):local.read('results/'+ctx+'/case'+str(c)+'-trace1/accepted-water-heat95.bin') for c in range(3)}
 for ctx,z in zips.items():
  images[ctx]={str(c):z.read('results/case'+str(c)+'-trace1/accepted-water-heat95.bin') for c in range(3)};r=json.loads(z.read('PRODUCER_BALANCE_READ95_V1.json'));assert r==load(native,'independent-local-fresh/'+ctx+'/FRESH_BALANCE_READ95_V1.json') and r['count']==8;reports[ctx]=r
 cache={};strict_local=strict_native=0
 for ctx,values in images.items():
  checks=[]
  for c,raw in values.items():
   key=(int(c),H(raw))
   if key not in cache:cache[key]=audit95(raw,int(c))
   checks.append(cache[key])
  if ctx in reports:assert checks==reports[ctx]['cases']
  count=sum(r['original_strict_inventory_energy_limit_failure_frames'] for r in checks)
  if ctx.startswith('local-'):strict_local+=count
  else:strict_native+=count
  physical_controls+=len(controls95(values['0']))
 assert strict_local==244 and strict_native==488 and physical_controls==48
 total=exact=frames_total=frames_exact=0;decoded={H(b):frames(b) for v in images.values() for b in v.values()}
 for a,b in itertools.combinations(sorted(images),2):
  for c in ['0','1','2']:
   left,right=images[a][c],images[b][c];total+=1;exact+=int(left==right);fa,fb=decoded[H(left)],decoded[H(right)];assert len(fa)==len(fb)==57
   for ra,rb in zip(fa,fb):
    n=ra['header'][1];size=144+136*n;frames_total+=1;frames_exact+=int(left[ra['offset']:ra['offset']+size]==right[rb['offset']:rb['offset']+size])
 comparison=load(native,'audit/FRESH_NATIVE_AND_SIX_CONTEXT_COMPARISON95_V1.json');assert total==comparison['total_whole_trace_pairs']==45 and exact==comparison['exact_whole_trace_pairs']==21 and frames_total==2565 and frames_exact==1701 and comparison['unequal_frame_pairs']==864
 assert comparison['original_native_source_level_difference_cause']=='NOT_ESTABLISHED'
 return dict(actual_native_source='3535c4308ddc5cb4e557b2067f6d2e0193dacfe5',actual_native_run=49060833178,original_jobs_terminal_success=4,original_HTTP_members_read=members,actual_local_counts=local.manifest['counts'],actual_native_counts=native.manifest['native_counts'],all_six_context_actual_original_frames_reaudited=True,current_readonly_physical_controls_refused=physical_controls,strict_inventory_failure_frames_local=strict_local,strict_inventory_failure_frames_native=strict_native,whole_trace_pairs=45,exact_whole_trace_pairs=21,frame_pairs=frames_total,exact_frame_pairs=frames_exact,unequal_frame_pairs=864,different_fields=comparison['different_fields'],difference_source_level_cause='NOT_ESTABLISHED',original_input_CSV_annual_output_and_duration_failure_roles_preserved=True,original_full_sensible_energy_qualified=False,strict_prescribed_boundary_water_balance_qualified=False,default_B1_patch_selected=False,whole_SWAP_energy_qualified=False,compiler_executions=0,model_executions=0)
class MemoryFile:
 def __init__(self,value):self.value=value
 def read_bytes(self):return self.value
class MemoryRequests:
 def __init__(self,values):self.values=values
 def __truediv__(self,name):return MemoryFile(self.values[name])
def selected96():
 p=expected_custody();local,native=[RetainedArchive(p[k]) for k in ['local96','native96']]
 for a in [local,native]:read_all(a)
 zips,members=original_http(native,96);assert members==188
 mf=load(local,'requests/REQUESTS96.json');requests={r['file']:local.read('requests/'+r['file']) for r in mf['requests']};assert verify_bindings(mf,MemoryRequests(requests))==36
 images={};reports={}
 for opt in ['O0','O2']:images['local-'+opt]={r['file']:local.read('local-'+opt+'/results/'+r['file']) for r in mf['requests']}
 jobs=load(native,'audit/ORIGINAL_JOBS96.json')['jobs'];assert len(jobs)==4 and all(j['run_id']==49063793178 and j['head_sha']=='e43cc40c2ed08dcd47c372b926d35e34285aacb9' and j['conclusion']=='success' for j in jobs)
 for ctx,z in zips.items():
  assert z.read('build/requests/REQUESTS96.json')==local.read('requests/REQUESTS96.json')
  for name,b in requests.items():assert z.read('build/requests/'+name)==b
  images[ctx]={name:z.read('build/results/'+name) for name in requests};r=json.loads(z.read('PRODUCER_BALANCE_READ96_V1.json'));assert r==load(native,'independent-local-fresh/'+ctx+'/FRESH_BALANCE_READ96_V1.json') and r['count']==8 and r['source_bindings_actually_rederived']==36;reports[ctx]=r
 total=exact=0
 for a,b in itertools.combinations(sorted(images),2):
  for name in requests:total+=1;exact+=int(images[a][name]==images[b][name])
 assert total==exact==90
 cases=[audit96(requests[r['file']],images['local-O0'][r['file']]) for r in mf['requests']]
 for r in reports.values():assert r['cases']==cases
 pos=next(r['file'] for r in mf['requests'] if r['kind']==0);neg=next(r['file'] for r in mf['requests'] if r['kind']==1);ctrl=controls96(requests[pos],images['local-O0'][pos],requests[neg],images['local-O0'][neg]);assert len(ctrl)==8
 assert sum(r['produced'] for r in cases)==3 and sum(not r['produced'] for r in cases)==3
 return dict(actual_native_source='e43cc40c2ed08dcd47c372b926d35e34285aacb9',actual_native_run=49063793178,original_jobs_terminal_success=4,original_HTTP_members_read=188,actual_local_counts=local.manifest['counts'],actual_native_counts=native.manifest['native_counts'],all36_original_source_bindings_rederived=True,all90_six_context_selected_result_pairs_exact=True,all_original_and_fresh_report_fields_and_bodies_preserved=True,complete_declared_sensible_correction_cases=18,actual_real_water_refusals_preserved=18,maximum_cell_energy_residual_J_cm2=max(r['maximum_independent_cell_energy_residual_J_cm2'] for r in cases if r['kind']==0),maximum_column_energy_residual_J_cm2=max(abs(r['independent_column_inventory_change_J_cm2']) for r in cases if r['kind']==0),maximum_rational_temperature_difference_C=max(r['maximum_rational_temperature_difference_C'] for r in cases if r['kind']==0),current_readonly_controls_refused=8,declared_fixed_pore_gas_not_historical_airflow_calibration=True,mechanical_pressure_work_Darcy_dissipation_kinetic_gravitational_energy_outside_declared_sensible_model=True,original_hydraulic_thermal_or_project_periods_reexecuted=0,full_original_project_energy_corrected=False,production_default_B1_patch_selected=False,whole_SWAP_energy_qualified=False,compiler_executions=0,model_executions=0)
