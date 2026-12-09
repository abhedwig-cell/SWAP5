"""Fresh composed E43 full-energy and E44 internal rollback current source admission."""
import argparse,contextlib,copy,hashlib,io,json,pathlib,re,sys,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy44.current_scope import BASE,check,tree,git,HOOK,ARTIFACT,PUBHOOK
from tests.nomacro_energy44.predecessor import verify as predecessor
from tests.nomacro_energy44.energy43_evidence import verify as energy43
from tests.nomacro_energy44.read_http import read
from tests.nomacro_energy34.retained import archive
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
SCI='484733dff602e88aa3e39a042c857e7d7af10c80';READER='e24f13b0f5b393dd5ffb90b63aee8d0e1c992408'
DATA='80e58f2bd3167943b41dcaa74f4d18f8be186e46';RAW='integration/nomacro-energy44/RAW/ENERGY44_CURRENT_RAW_V1.zip';SHA='1be995091a2b36f1b4c8332abf8b648199e170a9621831ae989cc15bb8686c2f'
SEAL='a7e1e91d72d6bc803ae612aac96265a634b53a2e'
META={'integration/nomacro-energy44/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def norm(r):r=copy.deepcopy(r);r.pop('actual_reader_source');return r
def publication_dependencies_unchanged():check();return True

def verify(work):
 scope=check();sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
 for p,row in current.items():
  n=p.decode()
  if n in META:continue
  if n=='tests/nomacro_energy44/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(blob('HEAD',n))==normalize(blob(SEAL,n))
  else:assert row==sealed[p],n
 past=predecessor();full_energy=energy43(current);raw=archive(DATA,RAW,SHA);mf=json.loads(raw.read('MANIFEST.json'));assert mf['main_scientific_source']==SCI and mf['main_scientific_run']==48282448237 and mf['independent_reader']==READER
 # Frozen production owner and every compiled TEST, generation and numerical reader.
 for name in ['CONTRACT_PROSPECTIVE.md','driver.f90','test_helpers.f90','emit.py','build.py','run.py','read.py','read_parents.py','retained.py','portable.py','source.py']:
  p='tests/nomacro_energy44/'+name;assert blob('HEAD',p)==blob(SCI,p)
 assert blob('HEAD','tests/nomacro_energy44/read_http.py')==blob(READER,'tests/nomacro_energy44/read_http.py')
 for p in ['app/soil_energy43/runtime.f90','src/process/mod_open_atmosphere_phase_soil42.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','src/process/mod_atmosphere_phase_soil39.f90','tests/nomacro_energy43/observer.f90','tests/nomacro_energy44/driver.f90','tests/nomacro_energy44/test_helpers.f90','reference/soil-energy08/oracle.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy39/reference.py']:
  assert N(raw.read('source/'+p))==blob(SCI,p)==blob('HEAD',p)
 assert not json.loads(blob('HEAD','integration/nomacro-energy43/STATUS.json'))['canonical_admitted']
 api=json.loads(raw.read('main/API.json'));assert api['source']==SCI and api['run']==48282448237 and len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs']);work.mkdir(exist_ok=True,parents=True);reports=[]
 with tempfile.TemporaryDirectory(prefix='energy44-original-read-',dir=work) as temporary:
  folder=pathlib.Path(temporary)
  for p in api['artifacts']:
   aid=str(p['id']);b=raw.read('native-main/'+aid+'.zip');assert H(b)==p['digest'].split(':')[1] and len(b)==p['size_in_bytes'];path=folder/(aid+'.zip');path.write_bytes(b)
   with contextlib.redirect_stdout(io.StringIO()):fresh=read(path,H(b),folder/('inspect-'+aid))
   old=json.loads(raw.read('read-main/'+aid+'/RESULT.json'));assert old['actual_reader_source']==READER and norm(fresh)==norm(old);reports.append(norm(fresh))
 assert len({(r['compiler_sha256'],r['optimization']) for r in reports})==4
 for report in reports:
  q=report['actual_fresh_independent'];assert q['owned_new_phase_mass_vapor_energy_and_complete_previous_E42_cache_bytes_unchanged'] and q['same_process_retry_without_fixture_owned_state_restore'] and q['actual_parent_counts']==[1,2,1]
  assert float(q['maximum_actual_produced_cell_J_cm2'])<=1e-9 and float(q['maximum_accepted_atmosphere_phase_energy_residual_J_m2'])<=1e-5 and float(q['maximum_accepted_combined_energy_residual_J_cm2'])<=1e-9
  assert q['actual_normal_parent_report']['all_parent_graphs_and_ledgers_rebuilt'] and report['actual_retained_application_objects']==91 and report['new_TEST_compile_link_invocations']==3 and report['original_production_body_exact_inverse']
 return dict(status='FRESH_CURRENT_COMPOSED_E43_ACTUAL_ORIGINAL_VAPOR_FULL_MASS_ENERGY_NATIVE_COLD_AND_E44_PENDING_COMPLETE_CACHE_SAME_PROCESS_ROLLBACK_SOURCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,formal_and_historical_predecessors=past,reused_E43_full_energy=full_energy,original_scientific_source=SCI,original_scientific_run=48282448237,original_E43_scientific_source='6e9a5b4451a2799309b4a2f3b764a9bc53962b65',original_raw_data=DATA,original_raw_sha256=SHA,original_native_reports=reports,bounded_E43_full_mass_energy_native_cold_and_E44_owned_pending_internal_rollback_qualified=True,fresh_composed_admission_required_before_promotion=True,past_E43_premature_merge_not_retroactively_promoted=True,current_E43_production_and_prior_SRC_app_bytes_literal=True,actual_TEST_retained_application_products=91,new_TEST_compile_link_invocations=3,native_contexts=4,maximum_actual_produced_cell_J_cm2=max(float(r['actual_fresh_independent']['maximum_actual_produced_cell_J_cm2']) for r in reports),maximum_accepted_atmosphere_phase_energy_residual_J_m2=max(float(r['actual_fresh_independent']['maximum_accepted_atmosphere_phase_energy_residual_J_m2']) for r in reports),maximum_accepted_combined_energy_residual_J_cm2=max(float(r['actual_fresh_independent']['maximum_accepted_combined_energy_residual_J_cm2']) for r in reports),old_E43_numerical_graphs_reexecuted=False,new_original_B1_numeric_defect_established=False,universal_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,production_model_executions=0,old_primary_periods_repeated=0,excluded_pair_actual_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();v=verify(a.output.resolve().parent);a.output.write_text(json.dumps(v,indent=2)+'\n');print({k:q for k,q in v.items() if k not in ['formal_and_historical_predecessors','reused_E43_full_energy','original_native_reports']})
