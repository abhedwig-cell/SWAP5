"""Current source/custody owner reuses exact independently qualified scientific bytes."""
import argparse,copy,hashlib,io,json,pathlib,re,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy43.current_scope import BASE,check,tree,git,HOOK,ARTIFACT,PUBHOOK
from tests.nomacro_energy43.predecessor import verify as predecessor
from tests.nomacro_energy34.retained import archive
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
SCI='6e9a5b4451a2799309b4a2f3b764a9bc53962b65';READER='1d454c0c4917afdb8e5c74f523462d8a4e6e2b7f'
DATA='3996f1865117766ff2d76e780257305257b1abbb';RAW='integration/nomacro-energy43/RAW/ENERGY43_CURRENT_RAW_V1.zip';SHA='dc8fc9889e6b3ae613bd77400a449649caa892cda15bb73811e3c3bb5a67e7ae'
SEAL='0000000000000000000000000000000000000000'
META={'integration/nomacro-energy43/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def norm(r):r=copy.deepcopy(r);r.pop('actual_reader_source');return r
def publication_dependencies_unchanged():check();return True

def verify(work):
 scope=check();sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
 for p,row in current.items():
  n=p.decode()
  if n in META:continue
  if n=='tests/nomacro_energy43/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(blob('HEAD',n))==normalize(blob(SEAL,n))
  else:assert row==sealed[p],n
 prior=predecessor();raw=archive(DATA,RAW,SHA);mf=json.loads(raw.read('MANIFEST.json'));assert mf['main_scientific_source']==SCI and mf['main_scientific_run']==48275757015 and mf['independent_reader']==READER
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
 return dict(status='CURRENT_COMPOSED_NONZERO_ORIGINAL_VAPOR_RADIATIVE_FULL_MASS_ENERGY_ACTUAL_NATIVE_COLD_AND_REFUSAL_SOURCE_CUSTODY_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,closed_E42=prior,original_scientific_source=SCI,original_scientific_run=48275757015,original_raw_data=DATA,original_raw_sha256=SHA,original_native_reports=reports,bounded_actual_original_vapor_radiative_full_mass_energy_native_cold_qualified=True,native_contexts=4,actual_retained_compiler_products=87,new_application_compile_link_calls=7,maximum_cell_J_cm2=max(float(r['maximum_cell_J_cm2']) for r in reports),maximum_full_origin_prefix_J_cm2=max(float(r['maximum_full_origin_prefix_J_cm2']) for r in reports),new_original_B1_numeric_defect_established=False,default_and_all_prior_SRC_app_bytes_literal=True,exact_unchanged_independently_qualified_scientific_evidence_reused=True,numerical_graphs_reexecuted_in_source_admission=False,new_E43_same_process_pending_cache_rollback_not_yet_qualified=True,universal_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,production_model_executions=0,old_primary_periods_repeated=0,excluded_pair_actual_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();v=verify(a.output.resolve().parent);a.output.write_text(json.dumps(v,indent=2)+'\n');print({k:q for k,q in v.items() if k not in ['closed_E42','original_native_reports']})
