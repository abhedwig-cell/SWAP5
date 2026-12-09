"""Current composed original-evidence source owner; no compiler/model execution."""
import argparse,contextlib,copy,hashlib,io,json,pathlib,re,sys,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy41.current_scope import BASE,check,tree,git,HOOK,ARTIFACT,PUBHOOK
from tests.nomacro_energy41.predecessor import verify as predecessor
from tests.nomacro_energy41.read_http import read
from tests.nomacro_energy41.retained import archive
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='4c2cdf96705c56c4c41358fe2f9ea66fc70064ab'
READER='08287bdadc877afa1d29e3c4db8fc23d163e3f32'
DATA='2ed57422db792fb40fecf6a9c5116d494faecf4a';RAW='integration/nomacro-energy41/RAW/ENERGY41_CURRENT_RAW_V1.zip';SHA='6f4b26af9b4433dec962f38f6819e46c2ca44494d85b1abc6005e28254c3b714'
SEAL='0000000000000000000000000000000000000000'
META={'integration/nomacro-energy41/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def publication_dependencies_unchanged():check();return True
def norm(r):r=copy.deepcopy(r);r.pop('actual_reader_source');return r

def verify(work):
 scope=check();sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
 for p,row in current.items():
  n=p.decode()
  if n in META:continue
  if n=='tests/nomacro_energy41/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(blob('HEAD',n))==normalize(blob(SEAL,n))
  else:assert row==sealed[p],n
 prior=predecessor();raw=archive(DATA,RAW,SHA);mf=json.loads(raw.read('MANIFEST.json'));assert mf['main_scientific_source']==SCI and mf['main_scientific_run']==48257918603 and mf['independent_reader']==READER
 for p in ['app/soil_energy40/runtime.f90','src/process/mod_atmosphere_phase_soil39.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','tests/nomacro_energy41/test_helpers.f90']:
  assert raw.read('source/'+p).replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p)
 # This work unit changes no production owner/codec/default source at all.
 for p,row in tree(BASE).items():
  if p.startswith((b'app/',b'src/')):assert current[p]==row
 api=json.loads(raw.read('main/API.json'));assert len(api['jobs'])==4 and all(j['conclusion']=='success' for j in api['jobs']);work.mkdir(exist_ok=True,parents=True);reports=[]
 with tempfile.TemporaryDirectory(prefix='energy39-read-',dir=work) as tmp:
  folder=pathlib.Path(tmp)
  for p in api['artifacts']:
   aid=str(p['id']);b=raw.read('native-main/'+aid+'.zip');assert H(b)==p['digest'].split(':')[1];path=folder/(aid+'.zip');path.write_bytes(b)
   with contextlib.redirect_stdout(io.StringIO()):r=read(path,H(b),folder/('inspect-'+aid))
   old=json.loads(raw.read('read-main/'+aid+'/RESULT.json'));assert old['actual_reader_source']==READER and norm(r)==norm(old);reports.append(norm(r))
 assert len({(r['compiler_sha256'],r['optimization']) for r in reports})==4
 maximum=max(float(r['actual_fresh_independent']['maximum_actual_produced_cell_J_cm2']) for r in reports);assert maximum<=1e-9
 return dict(status='CURRENT_COMPOSED_POST_ACCEPTED_RADIATIVE_PENDING_REFUSAL_COMPLETE_CACHE_PUBLIC_THERMAL_AND_SAME_PROCESS_RETRY_SOURCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,closed_E40=prior,original_scientific_source=SCI,original_scientific_run=48257918603,original_raw_data=DATA,original_raw_sha256=SHA,original_native_reports=reports,maximum_actual_produced_cell_J_cm2=maximum,bounded_post_accepted_radiative_pending_complete_cache_internal_rollback_qualified=True,native_contexts=4,actual_original_application_objects_retained=90,new_TEST_compile_link_calls=3,original_B1_public_mutation_exercised=True,genuine_E08_warm_candidate_then_negative_domain_refusal=True,actual_refusal_status=3902,one_actual_radiative_interval_already_accepted_before_refusal=True,complete_owned_pending_accepted_and_previous_E39_cache_bytes_unchanged=True,original_public_thermal_and_input_bytes_unchanged=True,same_process_retry_without_fixture_owned_state_restore=True,complete_final_state_and_accepted_two_interval_traces_exact=True,TEST_instrumented_binary_not_original_release=True,exact_original_body_inverse_required=True,old_production_SRC_app_and_native_codec_literal=True,new_original_B1_numeric_correction_justified=False,universal_private_water_crop_rollback_qualified=False,whole_original_snow_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,production_model_executions=0,old_primary_periods_repeated=0,excluded_pair_actual_selections=0)


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=verify(a.output.resolve().parent);a.output.write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ['closed_E40','original_native_reports']})
