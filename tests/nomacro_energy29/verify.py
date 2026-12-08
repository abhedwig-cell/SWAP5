"""Current composed bounded signed-contact source and retained science owner."""
import argparse,contextlib,copy,hashlib,io,json,pathlib,re,sys,tempfile,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy29.source import check,tree,git,BASE
from tests.nomacro_energy29.predecessor import verify as predecessor
from tests.nomacro_energy29.read_http import read_http
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='32c7c8c6ccf08a48a7abd6c8c43d2b9f2bb91e0a'
DATA='8495f9d0adebf0804ed5a641a24b5203eb608782'
RAW='integration/nomacro-energy29/RAW/ENERGY29_CURRENT_RAW_V1.zip.parts.json'
SHA='0ed3b0edf5cdc520db64cc7f9084a342ff5bddf738aaa94f275235af80e141b3'
SEAL='66323a84f7ddd031f526ffb4702d8721a30ce470'
META={'integration/nomacro-energy29/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def publication_dependencies_unchanged():check();return True
def normalize(report):
 r=copy.deepcopy(report);r.pop('actual_reader_source');return r
def verify(work_root):
 scope=check();assert SEAL!='0'*40;git('merge-base','--is-ancestor',SEAL,'HEAD')
 sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
 for name,row in current.items():
  p=name.decode()
  if p in META:continue
  if p=='tests/nomacro_energy29/verify.py':
   norm=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert norm(blob('HEAD',p))==norm(blob(SEAL,p))
  else:assert row==sealed[name],('Sealed source changed',p)
 prior=predecessor();index=json.loads(blob(DATA,RAW));assert index['sha256']==SHA and index['bytes']==73805920
 parts=[]
 for p in index['parts']:
  b=blob(DATA,p['path']);assert len(b)==p['bytes'] and H(b)==p['sha256'];parts.append(b)
 body=b''.join(parts);assert len(body)==index['bytes'] and H(body)==SHA
 raw=zipfile.ZipFile(io.BytesIO(body));assert raw.testzip() is None;manifest=json.loads(raw.read('MANIFEST.json'))
 assert manifest['scientific_source']==SCI and manifest['scientific_run']==48177005121
 for n,p in manifest['files'].items():b=raw.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 for name in ('application.py','build.py','render.py','prepare.py','control.py','qualify.py','read_application.py'):
  p='tests/nomacro_energy29/'+name
  assert raw.read('method/'+name).replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p),p
 p='app/soil_energy29/runtime.f90'
 assert raw.read('application/runtime.f90').replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p)
 api=json.loads(raw.read('API.json'));assert api['source']==SCI and api['run']==48177005121
 assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
 work_root=work_root.resolve();work_root.mkdir(exist_ok=True,parents=True);reports=[]
 with tempfile.TemporaryDirectory(prefix='energy29-read-',dir=work_root) as tmp:
  folder=pathlib.Path(tmp).resolve();assert folder.is_relative_to(work_root)
  for item in api['artifacts']:
   aid=str(item['id']);b=raw.read('native/'+aid+'.zip');assert len(b)==item['size_in_bytes'] and H(b)==item['digest'].split(':')[1]
   path=folder/(aid+'.zip');path.write_bytes(b)
   with contextlib.redirect_stdout(io.StringIO()):r=read_http(path,item['id'],H(b),SCI,folder/aid)
   assert r['actual_reader_source']==git('rev-parse','HEAD').decode().strip()
   assert normalize(r)==normalize(json.loads(raw.read('read/'+aid+'/RESULT.json')))
   reports.append(normalize(r))
 assert {(r['compiler_sha256'],r['optimization']) for r in reports}=={(pin,opt) for pin in ('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e') for opt in ('O0','O2')}
 maximum=max(float(r['maximum_full_period_J_cm2']) for r in reports);assert maximum<=1e-9
 return dict(status='CURRENT_COMPOSED_BOUNDED_SIGNED_SNOW_SOIL_CONTACT_FULL_ENERGY_NATIVE_AND_REAL_REFUSAL_SOURCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,closed_E28=prior,original_scientific_source=SCI,original_scientific_run=48177005121,raw_data=DATA,raw_parts_index=RAW,raw_sha256=SHA,original_native_reports=reports,maximum_absolute_period_residual_J_cm2=maximum,fixed_energy_gate_J_cm2='1e-9',bounded_manufactured_active_contact_application_qualified=True,full_native_hot_cold_and_clean_worker_retry_exact=True,owned_accepted_semantic_bytes_preserved_on_actual_late_refusal=True,new_B1_heat_equation_numeric_correction_justified=False,whole_original_snow_application_qualified=False,phase_equilibrium_qualified=False,universal_original_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,production_model_executions=0,old_qualified_model_periods_repeated=0,excluded_pair_actual_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=verify(a.output.resolve().parent)
 a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('closed_E28','original_native_reports')}))
