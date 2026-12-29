"""Reuse actual original native62 and admitted61 custody without model replay."""
import hashlib,io,json,subprocess,zipfile
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()

def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(data,path,sha):
 raw=git('show',data+':'+path);assert H(raw)==sha;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'))
 for name,row in mf['files'].items():
  b=z.read(row.get('member',name));assert len(b)==row['bytes']and H(b)==row['sha256']
 return z,mf
def predecessor():
 code,cm=archive('203cbf5bf2904c45e9997d81d8067624c600aeda','integration/nomacro-science61/AUDIT/SCIENCE61_CODE_ADMISSION_RAW_V1.zip','0a65740f00c73d1417a63dfaab2a6877e0e1c12a2d7e84654851d9cb3ec69301')
 meta,mm=archive('ba80f697e49bd7580cb79d5842229a59edbd895f','integration/nomacro-science61/AUDIT/SCIENCE61_METADATA_SCOPE_V1.zip','0793c872f7c1a7bf5cfd2f10f91e10c02bea5377a6e71645c1e321feb8408f37')
 a=cm['actual_admission'];m=mm['actual_metadata'];assert m['P']==a['M']=='69dd934545a5a702419ccd04e66dfbfce385172a'and m['M']=='45b71f7f7ffe7f12920e04806c07364903d6f6bd'
 assert a['PR_selected_terminal_success']==11 and a['canonical_selected_terminal_success']==5 and a['premerge_guard_observed_zero_exit_before_separate_merge_call']and m['premerge_guard_observed_zero_exit_before_separate_merge_call']and a['original_PR_HTTP_equals_genuine_S']and a['original_canonical_HTTP_equals_actual_M']
 def cb(name):return code.read(cm['files'][name]['member'])
 def mb(name):return meta.read(mm['files'][name]['member'])
 reports=[];mrs=[]
 for label in('C','S','M'):
  assert cb(label+'_RAW_COMMIT.bin')==git('cat-file','commit',a[label]);assert git('rev-parse',a[label]+'^{tree}').decode().strip()==a['actual_tree']
  r=json.loads(cb(label+'.json'));assert r.pop('actual_head')==a[label]and r['scope'].pop('actual_head')==a[label];reports.append(r)
  assert mb('METADATA_'+label+'_RAW_COMMIT.bin')==git('cat-file','commit',m[label]);r=json.loads(mb('METADATA_'+label+'.json'));assert r.pop('actual_metadata_head')==m[label];mrs.append(r)
  assert git('rev-parse',m[label]+'^{tree}').decode().strip()==m['actual_tree']
 assert reports[0]==reports[1]==reports[2]and mrs[0]==mrs[1]==mrs[2]
 for actors in(a,m):
  for label in('S','M'):assert git('show','-s','--format=%P',actors[label]).decode().split()==[actors['P'],actors['C']]
 retained=json.loads(cb('M.json'));native=retained['bounded_native_variable_profile_every_leaf_thermal_and_atomic_state_science']
 assert not retained['whole_SWAP_energy_qualified']and not retained['actual_original_B1_heat_defect_established']and not native['whole_SWAP_energy_qualified']
 assert native['original_run_id']==48654881899 and native['actual_scientific_actor']=='239c0794df5416cddab0acaf079f47140507a768'
 return dict(status='ACTUAL_SCIENCE61_CODE_FOUR_METADATA_C_S_M_ORIGINAL_CUSTODY_PRESERVED',code_data='203cbf5bf2904c45e9997d81d8067624c600aeda',metadata_data='ba80f697e49bd7580cb79d5842229a59edbd895f',actual_original_M_report_sha256=H(cb('M.json')),all_old_energy_local_residual_rollback_macro_and_practical_source_entries_literal_after_two_declared_queries=True,old_closed_owner_executed=False,old_owner_HEAD_projected=False)
def native_science():
 z,mf=archive('7adc30be0d83d30844d035bf2ff2f65221338951','integration/nomacro-science62/RAW/SCIENCE62_NATIVE_FORMAL_CLOSURE_V1.zip','5eb771ea55d418f90a796f23872a05bd6c75eadd6c861026ff41ea6f22d2585a')
 def read(name):return z.read(mf['files'][name].get('member',name))
 q=json.loads(read('QUALIFICATION.json'));assert q==mf['qualification'] and q['bounded_native_four_qualified'] and q['actual_read_gate_all_four_jobs_terminal_success']
 assert q['original_scientific_actor']=='f0f12d7eb4abd82b5513d3187f11a45aa16a562f' and q['original_native_run']==48672592430 and q['original_workflow_and_all_four_job_conclusions']=='failure'
 assert q['actual_read_gate_actor']=='48d3394cd27c21ef7ee18c8202fdba0483a5934a' and q['actual_read_gate_run']==48675432581
 assert q['actual_original_profile_intervals']==36 and q['actual_original_direct_retry_leaf_packets']==888 and not q['whole_SWAP_energy_qualified'] and not q['general_pressure_driven_soil_freezing_qualified'] and q['excluded_pair_actual_selections']==0
 rz,rm=archive(q['independent_native_read_data'],q['independent_native_read_path'],q['independent_native_read_sha256'])
 def rr(name):return rz.read(rm['files'][name].get('member',name))
 r=json.loads(rr('INDEPENDENT_ORIGINAL_NATIVE_READ_V3.json'));assert r['status']=='ORIGINAL_NATIVE_COMPONENT_CONTEXT_AND_INDEPENDENT_THREE_SPECIES_PHYSICS_READ_PASS' and r['actual_reader_source']=='3c3ed3645ea0a343ff6ac1c5bef7c61718f647d3'
 assert r['actual_raw_counts']==q['actual_raw_counts'] and r['original_workflow_and_jobs_failed'] and r['original_failed_jobs_not_relabelled_PASS'] and not r['native_four_qualified']
 raw,rawm=archive(q['native_raw_data'],q['native_raw_path'],q['native_raw_sha256'])
 jobs=json.loads(raw.read('ORIGINAL_JOBS_API.json'));assert len(jobs)==4 and all(j['status']=='completed' and j['conclusion']=='failure' for j in jobs)
 gates=json.loads(read('ORIGINAL_READ_GATE_JOBS_API.json'));assert len(gates)==4 and all(j['run_id']==48675432581 and j['status']=='completed' and j['conclusion']=='success' for j in gates)
 api=json.loads(read('ORIGINAL_READ_GATE_ARTIFACTS_API.json'));assert len(api)==4
 metadata={'integration/nomacro-science62/STATUS.json','integration/nomacro-science62/RECOVERY.json'}
 for name,pin in r['source_dependency_sha256'].items():
  original=git('show',q['original_scientific_actor']+':'+name);assert H(original)==pin
  if name in metadata:continue
  current=git('show','HEAD:'+name)
  if name=='tests/nomacro_science62/portable.py':
   after=b"component=output/'component';component.mkdir();run(component,opt);r=json.loads((component/'RESULT.json').read_bytes())";before=b"component=output/'component';component.mkdir();r=run(component,opt)";assert current.count(after)==1 and current.replace(after,before,1)==original
  else:assert current==original,('Changed original physical dependency',name)
 for name in mf['files']:
  if name.startswith('actual-read-gate-source/'):
   path=name.removeprefix('actual-read-gate-source/')
   assert read(name)==git('show',q['actual_read_gate_actor']+':'+path)
   if path not in metadata:assert read(name)==git('show','HEAD:'+path),('Changed qualified reader/source',path)
 limits=dict(local_energy=D.from_float(1e-5),global_energy=D.from_float(1e-5),water_mass=D.from_float(1e-12),gas_mass=D.from_float(1e-12),phase=D.from_float(1e-12),temperature=D('1e-10'),interface=D.from_float(1e-5)/64)
 contexts=set()
 for c in q['contexts']:
  v=next(v for v in r['variants'] if v['original_HTTP_id']==c['original_HTTP_id']);body=raw.read('original-http/'+str(c['original_HTTP_id'])+'.zip');assert H(body)==v['original_HTTP_sha256'] and len(body)==v['original_HTTP_bytes']
  zz=zipfile.ZipFile(io.BytesIO(body));assert zz.testzip() is None and set(zz.namelist())==set(v['original_members'])
  for name,pin in v['original_members'].items():
   b=zz.read(name);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
  build=json.loads(zz.read('component/BUILD.json'));assert build['actual_source']==q['original_scientific_actor'] and build['compiler_sha256']==c['compiler_sha256'] and build['optimization']==c['optimization']
  execution=json.loads(zz.read('component/EXECUTION.json'));assert len(execution)==6 and all(e['returncode']==0 for e in execution)
  a=next(a for a in api if a['id']==c['actual_read_gate_HTTP_id']);b=read('original-read-gate-http/'+str(a['id'])+'.zip');assert len(b)==a['size_in_bytes'] and H(b)==a['digest'][7:] and a['workflow_run']['head_sha']==q['actual_read_gate_actor'] and a['workflow_run']['id']==48675432581
  zz=zipfile.ZipFile(io.BytesIO(b));assert zz.testzip() is None and zz.namelist()==['RESULT.json'];gate=json.loads(zz.read('RESULT.json'));assert gate['actual_reader_source']==q['actual_read_gate_actor'] and gate['variants']==[v] and gate['original_failed_jobs_not_relabelled_PASS'] and not gate['native_four_qualified'] and gate['compiler_executions']==gate['model_executions']==0
  assert c['original_producer_job_conclusion']=='failure' and c['read_gate_job_conclusion']=='success' and c['actual_read_gate_job_id'] in {j['id'] for j in gates}
  assert v['counts']['accepted_intervals']==9 and v['counts']['actual_leaf_packets']==222 and v['counts']['parent_observations']==72
  assert {w['cells'] for w in v['witness']}=={1,2,34}
  for key,limit in limits.items():assert D(v['maximum'][key])<=limit
  assert all(t['equal_opposite_local_energy_errors_with_unchanged_column_sum_refused'] and t['gas_inventory_and_ports_omission_refused'] and t['one_K_wrong_actual_gas_donor_refused'] for t in v['independent_counterexamples'])
  contexts.add((c['compiler_sha256'],c['optimization']))
 assert contexts=={(c,o) for c in ('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e') for o in ('O0','O2')}
 assert {k:sum(v['counts'][k] for v in r['variants']) for k in q['actual_raw_counts']}==q['actual_raw_counts']
 return dict(status=q['status'],actual_scientific_actor=q['original_scientific_actor'],original_run_id=q['original_native_run'],original_workflow_and_jobs_failed=True,original_failed_jobs_not_relabelled_PASS=True,actual_successful_readonly_actor=q['actual_read_gate_actor'],actual_successful_readonly_run=q['actual_read_gate_run'],actual_readonly_jobs_success=4,bounded_native_four_qualified=True,actual_accepted_profile_intervals=36,actual_accepted_direct_and_retry_leaf_packets=888,actual_raw_counts=q['actual_raw_counts'],qualification=q,maximum_by_context=[v['maximum'] for v in r['variants']],whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',general_pressure_driven_soil_freezing_qualified=False,old_closed_owner_executed=False,new_models=0)
