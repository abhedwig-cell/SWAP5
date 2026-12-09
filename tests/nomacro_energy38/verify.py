"""Current composed original-evidence source owner; no compiler/model execution."""
import argparse,contextlib,copy,hashlib,io,json,pathlib,re,sys,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy38.current_scope import BASE,check,tree,git,HOOK,ARTIFACT,PUBHOOK
from tests.nomacro_energy38.predecessor import verify as predecessor
from tests.nomacro_energy38.read_http import read
from tests.nomacro_energy38.retained import archive
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='9f4f521a3401c293fa628b4737f5ae4cff9042a5'
READER='f338d4fe21a5f1db4a6df9f28ab61ca717f4cee7'
DATA='8e042797f9e8ce276e62b441a74a069cd6556a8d';RAW='integration/nomacro-energy38/RAW/ENERGY38_CURRENT_RAW_V1.zip';SHA='fffbb1291baa4a47d1507a63092acf9d9d6ae5f248bd12a79c7f28a5c816abc2'
SEAL='0000000000000000000000000000000000000000'
META={'integration/nomacro-energy38/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def publication_dependencies_unchanged():check();return True
def norm(r):r=copy.deepcopy(r);r.pop('actual_reader_source');return r

def verify(work):
 scope=check();sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
 for p,row in current.items():
  n=p.decode()
  if n in META:continue
  if n=='tests/nomacro_energy38/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(blob('HEAD',n))==normalize(blob(SEAL,n))
  else:assert row==sealed[p],n
 prior=predecessor();raw=archive(DATA,RAW,SHA);mf=json.loads(raw.read('MANIFEST.json'));assert mf['main_scientific_source']==SCI and mf['main_scientific_run']==48242636766 and mf['independent_reader']==READER
 for p in ['app/soil_energy37/runtime.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','src/process/mod_phase_soil_contact32.f90','tests/nomacro_energy38/test_helpers.f90']:
  assert raw.read('source/'+p).replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p)
 # This work unit changes no production owner/codec/default source at all.
 for p,row in tree(BASE).items():
  if p.startswith((b'app/',b'src/')):assert current[p]==row
 api=json.loads(raw.read('main/API.json'));assert len(api['jobs'])==4 and all(j['conclusion']=='success' for j in api['jobs']);work.mkdir(exist_ok=True,parents=True);reports=[]
 with tempfile.TemporaryDirectory(prefix='energy38-read-',dir=work) as tmp:
  folder=pathlib.Path(tmp)
  for p in api['artifacts']:
   aid=str(p['id']);b=raw.read('native-main/'+aid+'.zip');assert H(b)==p['digest'].split(':')[1];path=folder/(aid+'.zip');path.write_bytes(b)
   with contextlib.redirect_stdout(io.StringIO()):r=read(path,H(b),folder/('inspect-'+aid))
   old=json.loads(raw.read('read-main/'+aid+'/RESULT.json'));assert old['actual_reader_source']==READER and norm(r)==norm(old);reports.append(norm(r))
 assert len({(r['compiler_sha256'],r['optimization']) for r in reports})==4
 maximum=max(float(r['actual_fresh_independent']['maximum_actual_produced_cell_J_cm2']) for r in reports);assert maximum<=1e-9
 return dict(status='CURRENT_COMPOSED_ACTUAL_TYPED_PENDING_PHASE_SOIL_SAME_PROCESS_REFUSAL_AND_FULL_SEMANTIC_RETRY_SOURCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,closed_E37=prior,original_scientific_source=SCI,original_scientific_run=48242636766,original_raw_data=DATA,original_raw_sha256=SHA,original_native_reports=reports,maximum_actual_produced_cell_J_cm2=maximum,bounded_actual_typed_pending_phase_soil_internal_rollback_qualified=True,actual_original_B1_public_mutation_exercised=True,actual_produced_E08_parent_before_genuine_later_domain_refusal=True,owned_pending_and_accepted_original_public_thermal_input_bytes_exact=True,same_process_retry_complete_state_and_accepted_traces_exact=True,TEST_instrumented_binary_not_original_release=True,exact_production_body_TEST_inverse_required=True,all_production_SRC_app_and_native_codec_literal=True,new_original_B1_numeric_correction_justified=False,universal_private_water_crop_rollback_qualified=False,whole_original_snow_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,production_model_executions=0,old_primary_periods_repeated=0,excluded_pair_actual_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=verify(a.output.resolve().parent);a.output.write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ['closed_E37','original_native_reports']})
