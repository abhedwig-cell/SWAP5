"""Current composed original-evidence source owner; zero model/compiler executions."""
import argparse,contextlib,copy,hashlib,io,json,pathlib,re,sys,tempfile,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy35.source import BASE,check,tree,git,HOOK,ARTIFACT,PUBHOOK
from tests.nomacro_energy35.predecessor import verify as predecessor
from tests.nomacro_energy35.read_http import read
from tests.nomacro_energy35.retained import archive
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='5e8e4d6ce488de1770712460b89170eee9526761';CONT='7a3b81cb383d28a2ad0e873c6febaa3fe5a9c82f'
READER='ea01e23efd2ee983998509a2918d9914945487a0'
DATA='c2c51bec1d96ca8ea4df6ac0d01d1f4571e7829d';RAW='integration/nomacro-energy35/RAW/ENERGY35_CURRENT_RAW_V1.zip';SHA='dbe9eb3a8cd0674a7430275bfa0a13b239c07abb06e37e164c32e4a18a6b1b72'
SEAL='83cdc253d173fda2e8d76ca8ada2c70c050f8787'
META={'integration/nomacro-energy35/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def publication_dependencies_unchanged():check();return True
def norm(r):
 r=copy.deepcopy(r);r.pop('actual_reader_source');return r
def verify(work):
 scope=check();sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
 for p,row in current.items():
  n=p.decode()
  if n in META:continue
  if n=='tests/nomacro_energy35/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(blob('HEAD',n))==normalize(blob(SEAL,n))
  else:assert row==sealed[p],n
 prior=predecessor();raw=archive(DATA,RAW,SHA);mf=json.loads(raw.read('MANIFEST.json'))
 assert mf['main_scientific_source']==SCI and mf['main_scientific_run']==48226193390 and mf['continuation_source']==CONT and mf['continuation_run']==48226654003 and mf['independent_reader']==READER
 for p in ['app/soil_energy35/runtime.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','tests/nomacro_energy35/observer.f90']:
  assert raw.read('source/'+p).replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p)
 # Actual closed E34 decoder proof remains at its original source. Establish
 # literal native-field/validation-body inverse before inheriting that proof.
 inverse=json.loads(blob('HEAD','integration/nomacro-energy35/NATIVE_SOURCE_INVERSE.json'))
 for name,p in inverse['codec_and_validation_bodies'].items():
  pattern=lambda k:r'(?ms)^ subroutine '+name+k+r'\(.*?^ end subroutine\n'
  old=re.findall(pattern('34'),blob(BASE,'app/soil_energy34/runtime.f90').decode());new=re.findall(pattern('35'),blob('HEAD','app/soil_energy35/runtime.f90').decode())
  assert len(old)==len(new)==1 and new[0].replace('35','34')==old[0]
  assert H(old[0].encode())==p['original_sha256'] and H(new[0].encode())==p['new_sha256']
 api=json.loads(raw.read('main/API.json'));consumer=json.loads(raw.read('continuation/API.json'))
 assert sorted(j['conclusion'] for j in api['jobs'])==['failure','failure','success','success']
 assert len(consumer['jobs'])==2 and all(j['conclusion']=='success' for j in consumer['jobs'])
 for name in ['ORIGINAL_UBUNTU_O0_READER_REFUSAL.log','ORIGINAL_UBUNTU_O2_READER_REFUSAL.log']:
  b=raw.read('original-reader-refusal/'+name);assert b'AssertionError:' in b and b"contact_t" in b
 work.mkdir(exist_ok=True,parents=True);reports=[]
 with tempfile.TemporaryDirectory(prefix='energy35-read-',dir=work) as tmp:
  folder=pathlib.Path(tmp);continuations={}
  for p in consumer['artifacts']:
   b=raw.read('native-continuation/'+str(p['id'])+'.zip');assert H(b)==p['digest'].split(':')[1];path=folder/(str(p['id'])+'.zip');path.write_bytes(b);continuations[p['name'].split('-')[-1]]=(path,H(b))
  for p in api['artifacts']:
   aid=str(p['id']);b=raw.read('native-main/'+aid+'.zip');assert H(b)==p['digest'].split(':')[1];path=folder/(aid+'.zip');path.write_bytes(b);args=continuations[p['name'].split('-')[-1]] if 'ubuntu' in p['name'] else (None,None)
   with contextlib.redirect_stdout(io.StringIO()):r=read(path,H(b),folder/('inspect-'+aid),*args)
   old=json.loads(raw.read('read-main/'+aid+'/RESULT.json'));assert old['actual_reader_source']==READER and norm(r)==norm(old);reports.append(norm(r))
 assert len({(r['compiler_sha256'],r['optimization']) for r in reports})==4
 maximum=max(float(r['maximum_full_origin_prefix_J_cm2']) for r in reports);assert maximum<=1e-9
 return dict(status='CURRENT_COMPOSED_ACTUAL_SUBLIMATION_PRESCRIBED_BOTTOM_FULL_ENERGY_NATIVE_COLD_POST_SOIL_REFUSAL_SOURCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,closed_E34=prior,original_scientific_source=SCI,original_scientific_run=48226193390,original_continuation_source=CONT,original_continuation_run=48226654003,original_raw_data=DATA,original_raw_sha256=SHA,original_native_reports=reports,maximum_full_origin_prefix_J_cm2=maximum,fixed_soil_cell_and_whole_energy_gate_J_cm2='1e-9',fixed_phase_energy_gate_J_m2='1e-5',fixed_phase_mass_gate_kg_m2='1e-12',bounded_declared_active_sublimation_and_prescribed_thermal_bottom_energy_qualified=True,complete_native_cold_and_clean_worker_retry_exact=True,owned_accepted_bytes_unchanged_after_actual_soil=True,old_decoder_proof_reused_only_after_exact_codec_and_validation_inverse=True,new_original_B1_numeric_correction_justified=False,universal_private_water_crop_rollback_qualified=False,whole_original_snow_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,production_model_executions=0,old_primary_periods_repeated=0,excluded_pair_actual_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=verify(a.output.resolve().parent);a.output.write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ['closed_E34','original_native_reports']})
