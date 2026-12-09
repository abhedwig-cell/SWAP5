"""Current composed original-evidence source owner; no compiler/model execution."""
import argparse,contextlib,copy,hashlib,io,json,pathlib,re,sys,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy39.current_scope import BASE,check,tree,git,HOOK,ARTIFACT,PUBHOOK
from tests.nomacro_energy39.predecessor import verify as predecessor
from tests.nomacro_energy39.read_http import read
from tests.nomacro_energy39.retained import archive
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='a4f0d5be2a21502d4fbc88e8c634801d3704112a'
READER='3f2731f4ce6b7da8238aec44d9ac3ee3e0b37f38'
DATA='e24154f9aa7dae36df4e961ef21a467e2eeb4d1e';RAW='integration/nomacro-energy39/RAW/ENERGY39_CURRENT_RAW_V1.zip';SHA='a39fc3e92987197aee783ce786993d4d429ccabbd330d9a50e57a76ea449393f'
SEAL='0000000000000000000000000000000000000000'
META={'integration/nomacro-energy39/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def publication_dependencies_unchanged():check();return True
def norm(r):r=copy.deepcopy(r);r.pop('actual_reader_source');return r

def verify(work):
 scope=check();sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
 for p,row in current.items():
  n=p.decode()
  if n in META:continue
  if n=='tests/nomacro_energy39/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(blob('HEAD',n))==normalize(blob(SEAL,n))
  else:assert row==sealed[p],n
 prior=predecessor();raw=archive(DATA,RAW,SHA);mf=json.loads(raw.read('MANIFEST.json'));assert mf['main_scientific_source']==SCI and mf['main_scientific_run']==48248993876 and mf['independent_reader']==READER
 for p in ['src/process/mod_atmosphere_phase_soil39.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','src/process/mod_phase_soil_contact32.f90','tests/nomacro_energy39/driver.f90']:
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
 maximum=max(float(r['maximum_whole_external_energy_J_m2']) for r in reports);assert maximum<=1e-5
 return dict(status='CURRENT_COMPOSED_ACTUAL_NONLINEAR_ATMOSPHERE_PHASE_SOIL_COMPLETE_EXTERNAL_ENERGY_ALL_REAL_PARENTS_SOURCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,closed_E38=prior,original_scientific_source=SCI,original_scientific_run=48248993876,original_raw_data=DATA,original_raw_sha256=SHA,original_native_reports=reports,maximum_whole_external_energy_J_m2=maximum,bounded_declared_nonlinear_atmosphere_phase_soil_complete_energy_qualified=True,positive_cases_per_context=14,negative_cases_per_context=21,fixed_soil_cell_gate_J_cm2='1e-9',fixed_phase_and_whole_gate_J_m2='1e-5',fixed_phase_mass_gate_kg_m2='1e-12',actual_input_preservation_observer_neutrality_and_complete_retry_exact=True,old_zero_atmosphere_E32_JOINT12_fields_bit_exact=True,old_production_SRC_app_and_native_codec_literal=True,new_explicit_component='src/process/mod_atmosphere_phase_soil39.f90',new_original_B1_numeric_correction_justified=False,universal_private_water_crop_rollback_qualified=False,whole_original_snow_application_qualified=False,application_open_mass_or_native_cold_claimed=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,production_model_executions=0,old_primary_periods_repeated=0,excluded_pair_actual_selections=0)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=verify(a.output.resolve().parent);a.output.write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ['closed_E38','original_native_reports']})
