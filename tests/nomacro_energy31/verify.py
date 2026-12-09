"""Current composed closed bulk phase source and sealed predecessor authority."""
import argparse,copy,hashlib,io,json,pathlib,re,sys,tempfile,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy31.source import check,tree,git,BASE
from tests.nomacro_energy31.predecessor import verify as predecessor
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from read_http import read
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='4d8031d18006d3b32f507fb6a5fd31791dec02d9'
DATA='0e7109d1693fc2edaeac880345953859fae6af9d'
RAW='integration/nomacro-energy31/RAW/ENERGY31_RAW_V1.zip'
SHA='741597fe62ca68fc9d3e24e2f9d9276de56ff6a7b5f8968219dabec28e5f89fe'
SEAL='0000000000000000000000000000000000000000'
META={'integration/nomacro-energy31/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def publication_dependencies_unchanged():check();return True
def normalize(r):
 q=copy.deepcopy(r);q.pop('actual_reader_source');return q
def verify(work_root):
 scope=check();assert SEAL!='0'*40;git('merge-base','--is-ancestor',SEAL,'HEAD');sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
 for name,row in current.items():
  p=name.decode()
  if p in META:continue
  if p=='tests/nomacro_energy31/verify.py':
   norm=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert norm(blob('HEAD',p))==norm(blob(SEAL,p))
  else:assert row==sealed[name],p
 prior=predecessor();body=blob(DATA,RAW);assert len(body)==583529 and H(body)==SHA
 raw=zipfile.ZipFile(io.BytesIO(body));assert raw.testzip() is None;mf=json.loads(raw.read('MANIFEST.json'))
 assert mf['original_scientific_source']==SCI and mf['original_scientific_run']==48197651867
 for n,p in mf['files'].items():b=raw.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 for name in ['mod_phase_energy13.f90','mod_pure_water_phase31.f90']:
  p='src/process/'+name;assert raw.read('production/'+name).replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p)
 for name in ['driver.f90','run.py']:
  p='tests/nomacro_energy31/'+name;assert raw.read('method/'+name).replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p)
 api=json.loads(raw.read('audit/SCI_NATIVE_API.json'));assert api['source']==SCI and api['run']==48197651867
 assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
 work_root=work_root.resolve();work_root.mkdir(exist_ok=True,parents=True);reports=[]
 with tempfile.TemporaryDirectory(prefix='energy31-read-',dir=work_root) as tmp:
  folder=pathlib.Path(tmp).resolve();assert folder.is_relative_to(work_root)
  for item in api['artifacts']:
   aid=str(item['id']);b=raw.read('audit/http/'+aid+'.zip');assert len(b)==item['size_in_bytes'] and H(b)==item['digest'].split(':')[1];path=folder/(aid+'.zip');path.write_bytes(b)
   r=read(path,H(b),SCI,aid);assert r['actual_reader_source']==git('rev-parse','HEAD').decode().strip()
   assert normalize(r)==normalize(json.loads(raw.read('audit/HTTP_READ_'+aid+'_V1.json')));reports.append(normalize(r))
 assert len({(r['compiler_sha256'],r['optimization']) for r in reports})==4
 maximum=max(float(r['maximum_independent_energy_residual_J_m2']) for r in reports);assert maximum<=1e-5
 return dict(status='CURRENT_COMPOSED_CLOSED_BULK_PURE_WATER_PHASE_SOURCE_NATIVE_BALANCE_AND_REAL_REFUSAL_RETRY_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,closed_E30=prior,original_scientific_source=SCI,original_scientific_run=48197651867,original_raw_data=DATA,original_raw_path=RAW,original_raw_sha256=SHA,original_native_reports=reports,maximum_independent_energy_residual_J_m2=maximum,fixed_energy_gate_J_m2='1e-5',fixed_mass_gate_kg_m2='1e-12',bounded_closed_bulk_pure_water_phase_equilibrium_qualified=True,actual_input_preservation_and_complete_exact_retry=True,actual_late_caloric_refusal=True,new_original_B1_numeric_correction_justified=False,soil_freezing_curve_qualified=False,whole_original_snow_application_qualified=False,universal_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,production_model_executions=0,old_model_periods_repeated=0,excluded_pair_actual_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=verify(a.output.resolve().parent);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['closed_E30','original_native_reports']}))
