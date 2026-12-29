"""Literal scientific E43 source and immutable independently qualified evidence reuse."""
import copy,hashlib,io,json,pathlib,zipfile
from tests.nomacro_energy44.current_scope import tree,git
from tests.nomacro_energy34.retained import archive
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def norm(r):r=copy.deepcopy(r);r.pop('actual_reader_source');return r
def verify(current):
 SCI='6e9a5b4451a2799309b4a2f3b764a9bc53962b65';READER='1d454c0c4917afdb8e5c74f523462d8a4e6e2b7f';BASE='c30811377e6c95f6e66d2f31257eb2197297a46c'
 raw=archive('3996f1865117766ff2d76e780257305257b1abbb','integration/nomacro-energy43/RAW/ENERGY43_CURRENT_RAW_V1.zip','dc8fc9889e6b3ae613bd77400a449649caa892cda15bb73811e3c3bb5a67e7ae');mf=json.loads(raw.read('MANIFEST.json'));assert mf['main_scientific_source']==SCI and mf['main_scientific_run']==48275757015 and mf['independent_reader']==READER
 # Exact compiled source and all numerical/application input/reader methods.
 for prefix in ['app/','src/']:
  for p,row in tree(SCI).items():
   if p.decode().startswith(prefix):assert current[p]==row,p
 for name in ['build.py','emit.py','prepare.py','application.py','observer.f90','CONTRACT_PROSPECTIVE.md','read_application.py','read_parents.py','qualify.py','portable.py','source.py','retained.py','rebuild_runtime.py']:
  p='tests/nomacro_energy43/'+name;assert blob('HEAD',p)==blob(SCI,p)
 assert blob('HEAD','tests/nomacro_energy43/read_http.py')==blob(READER,'tests/nomacro_energy43/read_http.py')
 for p in ['app/soil_energy43/runtime.f90','src/process/mod_open_atmosphere_phase_soil42.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','src/process/mod_atmosphere_phase_soil39.f90','tests/nomacro_energy43/observer.f90','reference/soil-energy08/oracle.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy39/reference.py']:
  assert N(raw.read('source/'+p))==blob(SCI,p)==blob('HEAD',p)
 # Original controls, refusal roles and invalid initial experiment are literal.
 assert json.loads(raw.read('original-local-roles/INVALID_PROSPECTIVE_CONTROL_V1.json'))['qualified'] is False
 assert raw.read('method/read_http.py').replace(b'\r\n',b'\n')==blob(READER,'tests/nomacro_energy43/read_http.py')
 api=json.loads(raw.read('main/API.json'));assert api['source']==SCI and api['run']==48275757015 and len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
 reports=[]
 for p in api['artifacts']:
  aid=str(p['id']);body=raw.read('native-main/'+aid+'.zip');assert H(body)==p['digest'].split(':')[1] and len(body)==p['size_in_bytes'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
  original=json.loads(z.read('RESULT.json'));build=json.loads(z.read('build/BUILD.json'));source=json.loads(z.read('SOURCE.json'));fresh=json.loads(raw.read('read-main/'+aid+'/RESULT.json'))
  assert original['actual_reader_source']==original['actual_build_source']==original['actual_scientific_source']==build['actual_source']==source['actual_head']==SCI
  assert fresh['actual_reader_source']==READER and fresh['original_scientific_source']==SCI and fresh['original_HTTP_id']==p['id'] and fresh['original_HTTP_sha256']==H(body)
  assert fresh['status']=='ORIGINAL_NATIVE_HTTP_NONZERO_ORIGINAL_VAPOR_RADIATIVE_FULL_MASS_ENERGY_ALL_REAL_PARENTS_COLD_REFUSAL_AND_ACTUAL_PRODUCTS_PASS'
  assert source['baseline']==BASE and not source['old_owner_HEAD_projected']
  assert len(build['objects'])==93 and len(build['reused_objects'])==87 and len(build['commands'])==build['compiler_executions']==7
  assert build['optimization']==fresh['optimization'] and build['compiler_sha256']==fresh['compiler_sha256'] and not build['retained_baseline_has_different_optimization']
  for name,sha in build['objects'].items():assert H(z.read('build/'+name))==sha
  for name,sha in build['sources'].items():
   b=blob(SCI,name);assert sha in [H(b),H(b.replace(b'\n',b'\r\n'))] and b==blob('HEAD',name)
  # The independent reader already rebuilt every actual CV and phase graph
  # at READER. Reuse those identical results at their true actor, never run
  # an old source owner or manufacture a new scientific HEAD identity.
  for label,published in [('full','FULL_INDEPENDENT.json'),('cold-1','COLD_1_INDEPENDENT.json'),('cold-2','COLD_2_INDEPENDENT.json'),('retry-2','RETRY_2_INDEPENDENT.json'),('retry-3','RETRY_3_INDEPENDENT.json')]:
   q=json.loads(raw.read('read-main/'+aid+'/independent/'+label+'.json'));old=json.loads(z.read('suite/'+published))
   assert q['actual_reader_source']==READER and old['actual_reader_source']==SCI and norm(q)==norm(old)
   assert float(q['maximum_cell_J_cm2'])<=1e-9 and float(q['maximum_full_origin_prefix_J_cm2'])<=1e-9
   parent=q['actual_all_parent_report'];assert parent['all_parent_graphs_and_ledgers_rebuilt'] and parent['actual_solver_invocations']==q['thermal_steps'] and float(parent['maximum_open_parent_energy_J_m2'])<=1e-5
   assert all(abs(float(day['full_phase_mass_residual_kg_m2']))<=1e-12 and float(day['actual_interval_vapor_kg_m2'])>0 for day in q['days'])
  assert fresh['retained_objects']==87 and fresh['new_compile_link_invocations']==7 and fresh['complete_native_cold_and_clean_worker_retry_exact'] and fresh['owned_accepted_bytes_unchanged_after_actual_soil']
  assert not fresh['whole_SWAP_energy_qualified'] and fresh['historical_scientific_equivalence']=='NOT_QUALIFIED'
  reports.append(fresh)
 assert len({(r['compiler_sha256'],r['optimization']) for r in reports})==4
 return dict(original_scientific_source=SCI,original_scientific_run=48275757015,original_raw_data='3996f1865117766ff2d76e780257305257b1abbb',original_native_reports=reports,contexts=4,all_actual_original_compiler_products_and_independently_rebuilt_full_energy_mass_cold_retry_reports_reused=True,numerical_graphs_reexecuted=False,old_owner_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_periods_executed=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')
