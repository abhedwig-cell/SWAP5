"""Current composed source admission; immutable independently read energy proof reused."""
import argparse,copy,hashlib,io,json,pathlib,re,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy45.current_scope import BASE,check,tree,git,HOOK,ARTIFACT,PUBHOOK
from tests.nomacro_energy45.predecessor import verify as predecessor
from tests.nomacro_energy45.macro_predecessor import verify as macro_predecessor
from tests.nomacro_energy34.retained import archive
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
SCI='bfbc097e450ef717e86bd18707116e056f74c236';READER='6c5486d5fc6748d98bed5eb5dc0e9892304eb438'
DATA='9dd0cd23cf90d73781babdc4c97607f5c39ec5d4';RAW='integration/nomacro-energy45/RAW/ENERGY45_CURRENT_RAW_V1.zip';SHA='9aa63f66eeb43a9564937f04db2d5ceaeee5264ab66845de6bfbbbc5d9f6f1e9'
SEAL='a2f654faaf4e099a8725394a89c3e3146319cd14'
META={'integration/nomacro-energy45/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def publication_dependencies_unchanged():check();return True
def verify():
 scope=check();sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
 for p,row in current.items():
  n=p.decode()
  if n in META:continue
  if n=='tests/nomacro_energy45/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(blob('HEAD',n))==normalize(blob(SEAL,n))
  else:assert row==sealed[p],n
 past=predecessor();macro=macro_predecessor();raw=archive(DATA,RAW,SHA);mf=json.loads(raw.read('MANIFEST.json'));assert mf['main_scientific_source']==SCI and mf['main_scientific_run']==48296400461 and mf['independent_reader']==READER
 # Every compiled unit, forcing, prospective control and numerical method is literal.
 methods=['CASES_PROSPECTIVE_V1.json','ADDITIONAL_PROSPECTIVE_LINEAR_CONTROLS_V1.json','CONTRACT_DRAFT_HISTORY_V1.json','CONTRACT_PROSPECTIVE_V2.json','CONTRACT_PROSPECTIVE_V3.json','ORIGINAL_LINEAR_CONTROL_DOMAIN_EXPECTATION_MISMATCH_V1.json','ACTUAL_COLD_UPPER_BRACKET_REFUSAL_V1.json','driver.f90','reference.py','build.py','retained.py','portable.py','source.py','emit.py']
 for n in methods:
  p='tests/nomacro_energy45/'+n;assert blob('HEAD',p)==blob(SCI,p)
 assert blob('HEAD','tests/nomacro_energy45/read_http.py')==blob(READER,'tests/nomacro_energy45/read_http.py')
 for p in ['src/process/mod_bare_surface_energy15.f90','src/process/mod_bare_atmosphere_soil45.f90','src/process/mod_soil_energy08.f90','app/soil_energy08/packet.f90','src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_atmosphere_phase_soil39.f90','tests/nomacro_energy45/driver.f90','tests/nomacro_energy45/reference.py','reference/soil-energy08/oracle.py','tests/nomacro_energy39/reference.py','app/soil_energy08/protocol.py']:
  assert N(raw.read('source/'+p))==blob(SCI,p)==blob('HEAD',p)
 api=json.loads(raw.read('main/API.json'));assert api['source']==SCI and api['run']==48296400461 and len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs']);assert api==json.loads(blob('HEAD','integration/nomacro-energy45/ORIGINAL_NATIVE_ARTIFACTS.json'));reports=[]
 for p in api['artifacts']:
  aid=str(p['id']);b=raw.read('native-main/'+aid+'.zip');assert H(b)==p['digest'].split(':')[1] and len(b)==p['size_in_bytes'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None
  original=json.loads(z.read('RESULT.json'));build=json.loads(z.read('build/BUILD.json'));receipt=json.loads(raw.read('read-main/'+aid+'/RESULT.json'));assert receipt['actual_reader_source']==READER and receipt['original_scientific_source']==SCI and receipt['original_scientific_run']==48296400461 and receipt['original_HTTP_id']==p['id'] and receipt['original_HTTP_sha256']==H(b)
  assert build['actual_source']==original['actual_scientific_source']==original['actual_build_source']==original['actual_reader_source']==SCI
  assert build['compiler_executions']==4 and len(build['objects'])==7 and len(build['reused_objects'])==4 and len(build['invocations'])==4 and all(x['returncode']==0 for x in build['invocations']);assert receipt['compiler_sha256']==build['compiler_sha256']==original['compiler_sha256'] and receipt['optimization']==build['optimization']==original['optimization']
  for n,s in build['objects'].items():assert H(z.read('build/'+n))==s
  fresh=receipt['actual_fresh_independent'];assert fresh['positive']==8 and fresh['negative']==24 and fresh['original_prospective_expectation_errors']==[2,7] and not fresh['original_eight_positive_expectation_claim'];assert all(original[k]==v for k,v in fresh.items())
  assert float(fresh['max_actual_cell_J_cm2'])<=1e-9 and float(fresh['max_accepted_full_external_J_cm2'])<=1e-9
  assert receipt['retained_actual_E32_products']==4 and receipt['literal_E15_GNU_and_new45_driver_f2008_compile_link_invocations']==4 and receipt['original_E15_zero_emissivity_entry_exact'] and receipt['all_input_observer_default_and_direct_retry_exact']
  for k in ['whole_application_empty_warm_ice_transition_qualified','whole_SWAP_energy_qualified']:assert not receipt[k]
  reports.append(receipt)
 assert len({(q['compiler_sha256'],q['optimization']) for q in reports})==4
 failure=json.loads(raw.read('failure/API.json'));assert failure['source']=='5f763d58d7f74b566a2f4d1200cf031777f7ffe9' and failure['run']==48296242805 and len(failure['artifacts'])==4 and all(j['conclusion']=='failure' for j in failure['jobs'])
 for p in failure['artifacts']:
  b=raw.read('native-failure/'+str(p['id'])+'.zip');assert H(b)==p['digest'].split(':')[1];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and not any(n.startswith(('build/','trial/')) for n in z.namelist())
 return dict(status='CURRENT_FORMAL_JOINT_ENERGY44_PRESERVED_NEW_PURE_BARE_TRUE_OPTICAL_FULL_EXTERNAL_ENERGY_NATIVE4_IMMUTABLE_INDEPENDENT_PROOF_REUSED',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,formal_predecessor=past,formal_macro_predecessor=macro,original_scientific_source=SCI,original_scientific_run=48296400461,original_independent_reader=READER,original_raw_data=DATA,original_raw_sha256=SHA,original_native_reports=reports,retained_actual_E32_products=4,new_compile_link_invocations_per_native_context=4,native_contexts=4,positive_controls_each=8,negative_controls_each=24,original_prospective_expectation_errors_preserved=[2,7],original_eight_positive_expectation_claim=False,actual_additional_prospective_controls=[31,32],maximum_actual_cell_J_cm2=max(float(p['actual_fresh_independent']['max_actual_cell_J_cm2']) for p in reports),maximum_accepted_full_external_J_cm2=max(float(p['actual_fresh_independent']['max_accepted_full_external_J_cm2']) for p in reports),old_E43_E44_proof_and_all_prior_bodies_literal=True,actual_formal_macro_general07_preserved_literal=True,old_owners_replayed=False,old_owner_HEAD_projected=False,old_numerical_graphs_reexecuted=False,old_primary_periods_repeated=0,compiler_executions=0,production_model_executions=0,whole_application_empty_warm_ice_transition_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();q=verify();a.output.write_text(json.dumps(q,indent=2)+'\n');print({k:v for k,v in q.items() if k not in ['formal_predecessor','original_native_reports']})
