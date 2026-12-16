"""Current composed original-evidence source owner; no compiler/model execution."""
import argparse,contextlib,copy,hashlib,io,json,pathlib,re,sys,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy42.current_scope import BASE,check,tree,git,HOOK,ARTIFACT,PUBHOOK
from tests.nomacro_energy42.predecessor import verify as predecessor
from tests.nomacro_energy42.read_http import read
from tests.nomacro_energy42.retained import archive
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='325861eae56d00f845084dc7554a051a793d59cd'
READER='fd3898d601b3a5ab12ec37ffd5c8c3d12de41fa5'
DATA='296a2e5e2079ced7b829e68b8d7ccd0689bac9d1';RAW='integration/nomacro-energy42/RAW/ENERGY42_CURRENT_RAW_V1.zip';SHA='864fe72908bfb173880731aeaae8a935137d988e0a57d49786c574ae19862323'
SEAL='11f2c87c9cab0360a28c30cc1e44ca4d7439d9f5'
META={'integration/nomacro-energy42/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def publication_dependencies_unchanged():check();return True
def norm(r):r=copy.deepcopy(r);r.pop('actual_reader_source');return r

def verify(work):
 scope=check();sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
 for p,row in current.items():
  n=p.decode()
  if n in META:continue
  if n=='tests/nomacro_energy42/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(blob('HEAD',n))==normalize(blob(SEAL,n))
  else:assert row==sealed[p],n
 prior=predecessor();raw=archive(DATA,RAW,SHA);mf=json.loads(raw.read('MANIFEST.json'));assert mf['main_scientific_source']==SCI and mf['main_scientific_run']==48265356466 and mf['independent_reader']==READER
 for p in ['src/process/mod_open_atmosphere_phase_soil42.f90','src/process/mod_atmosphere_phase_soil39.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','tests/nomacro_energy42/driver.f90','tests/nomacro_energy40/observer.f90']:
  assert raw.read('source/'+p).replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p)
 # The old private radiation/availability helpers are literal under new names.
 old=blob('HEAD','src/process/mod_atmosphere_phase_soil39.f90').decode();new=blob('HEAD','src/process/mod_open_atmosphere_phase_soil42.f90').decode()
 for start,end in [(' logical function representable(',' pure logical function valid_forcing39('),(' pure logical function valid_forcing39(',' pure subroutine atmosphere_heat39('),(' pure subroutine atmosphere_heat39(','end module')]:
  a=old.index(start);b=old.index(end,a);piece=old[a:b].replace('valid_forcing39','valid_forcing42').replace('atmosphere_heat39','atmosphere_heat42');assert piece in new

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
 maximum=max(float(r['maximum_whole_external_energy_J_m2']) for r in reports);assert maximum<=1e-5
 assert all(r['positive_cases']==13 and r['negative_cases']==22 and r['all_nine_products_original_compiler_invocations_and_bytes_verified'] and r['old_zero_open_E39_all18_fields_bit_exact'] for r in reports)
 return dict(status='CURRENT_COMPOSED_OPEN_RADIATIVE_PHASE_SOIL_FULL_MASS_EXTERIOR_ENERGY_ALL_REAL_PARENTS_DENSE_GRAPH_AND_NINE_ACTUAL_COMPILER_PRODUCTS_SOURCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,closed_E41=prior,original_scientific_source=SCI,original_scientific_run=48265356466,original_raw_data=DATA,original_raw_sha256=SHA,original_native_reports=reports,maximum_whole_external_energy_J_m2=maximum,bounded_explicit_open_radiative_phase_soil_complete_mass_energy_qualified=True,native_contexts=4,positive_cases_per_context=13,negative_cases_per_context=22,original_actual_products_retained=9,new_compile_link_calls=3,fixed_soil_cell_gate_J_cm2='1e-9',fixed_phase_and_whole_gate_J_m2='1e-5',fixed_phase_mass_gate_kg_m2='1e-12',all_actual_initial_soil_open_phase_parents_and_independent_dense_caloric_graph_verified=True,actual_input_preservation_observer_neutrality_failed_default_and_complete_retry_exact=True,all_nine_actual_original_compiler_invocations_and_products_checked=True,old_zero_open_atmosphere_E39_all18_fields_bit_exact=True,old_production_SRC_app_and_native_codec_literal=True,new_explicit_component='src/process/mod_open_atmosphere_phase_soil42.f90',new_original_B1_numeric_correction_justified=False,universal_private_water_crop_rollback_qualified=False,whole_original_snow_application_qualified=False,application_open_mass_or_native_cold_claimed=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,production_model_executions=0,old_primary_periods_repeated=0,excluded_pair_actual_selections=0)


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=verify(a.output.resolve().parent);a.output.write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ['closed_E41','original_native_reports']})
