"""Current composed joint source, actual parent/prefix evidence and sealed E32."""
import argparse,contextlib,copy,hashlib,io,json,pathlib,re,sys,tempfile,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy33.source import check,tree,git,BASE
from tests.nomacro_energy33.predecessor import verify as predecessor
from tests.nomacro_energy33.read_http import read
from tests.nomacro_energy33.run import SOURCES
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='ca720699c778f8b61f40f5a5fd3e14c94419cd2d'
READER='2a6b2f0908495c8237f1bcb39c9833039c3b03cd'
DATA='9d0b55807653867ade6559c19c6e2e88c7bcea40'
RAW='integration/nomacro-energy33/RAW/ENERGY33_CURRENT_RAW_V1.zip.parts.json'
SHA='0881b9ec1a2283954a33e915ebee583ecddb5d806333d397f7b55a18b1360fda'
SEAL='0000000000000000000000000000000000000000'
META={'integration/nomacro-energy33/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def publication_dependencies_unchanged():check();return True
def normalize(r):
 q=copy.deepcopy(r);q.pop('actual_reader_source');return q
def verify(work_root):
 scope=check();assert SEAL!='0'*40;git('merge-base','--is-ancestor',SEAL,'HEAD');sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
 for name,row in current.items():
  p=name.decode()
  if p in META:continue
  if p=='tests/nomacro_energy33/verify.py':
   norm=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert norm(blob('HEAD',p))==norm(blob(SEAL,p))
  else:assert row==sealed[name],p
 prior=predecessor();index=json.loads(blob(DATA,RAW));assert index['sha256']==SHA and index['bytes']==687846;parts=[]
 for p in index['parts']:
  b=blob(DATA,p['path']);assert len(b)==p['bytes'] and H(b)==p['sha256'];parts.append(b)
 body=b''.join(parts);assert len(body)==index['bytes'] and H(body)==SHA
 raw=zipfile.ZipFile(io.BytesIO(body));assert raw.testzip() is None;mf=json.loads(raw.read('MANIFEST.json'))
 assert mf['scientific_source']==SCI and mf['scientific_run']==48212749822 and mf['original_independent_reader_source']==READER
 for n,p in mf['files'].items():b=raw.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 for p in SOURCES+['tests/nomacro_energy13/oracle.py']:
  assert raw.read('source/'+p).replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p)
 for name in ['run.py','reference.py']:
  p='tests/nomacro_energy33/'+name;assert raw.read('method/'+name).replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p)
 p='tests/nomacro_energy33/read_http.py';assert raw.read('method/read_http.py').replace(b'\r\n',b'\n')==blob(READER,p)==blob('HEAD',p)
 api=json.loads(raw.read('API.json'));assert api['source']==SCI and api['run']==48212749822
 assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
 work_root=work_root.resolve();work_root.mkdir(exist_ok=True,parents=True);reports=[]
 with tempfile.TemporaryDirectory(prefix='energy33-read-',dir=work_root) as tmp:
  folder=pathlib.Path(tmp).resolve();assert folder.is_relative_to(work_root)
  for item in api['artifacts']:
   aid=str(item['id']);b=raw.read('native/'+aid+'.zip');assert len(b)==item['size_in_bytes'] and H(b)==item['digest'].split(':')[1];path=folder/(aid+'.zip');path.write_bytes(b)
   with contextlib.redirect_stdout(io.StringIO()):r=read(path,H(b),SCI,aid,folder/aid)
   assert r['actual_reader_source']==git('rev-parse','HEAD').decode().strip()
   old=json.loads(raw.read('read/'+aid+'/RESULT.json'));assert old['actual_reader_source']==READER and normalize(r)==normalize(old);reports.append(normalize(r))
 assert len({(r['compiler_sha256'],r['optimization']) for r in reports})==4
 maximum=max(float(r['maximum_full_energy_J_m2']) for r in reports);assert maximum<=1e-5
 return dict(status='CURRENT_COMPOSED_OPEN_PHASE_FULL_EXTERNAL_ENERGY_ALL_PARENT_AND_SEMANTIC_RETRY_SOURCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,closed_E32=prior,scope=scope,original_scientific_source=SCI,original_scientific_run=48212749822,original_raw_data=DATA,original_raw_parts_index=RAW,original_raw_sha256=SHA,original_native_reports=reports,maximum_full_energy_J_m2=maximum,fixed_energy_gate_J_m2='1e-5',fixed_phase_mass_gate_kg_m2='1e-12',bounded_declared_open_bulk_phase_energy_qualified=True,complete_semantic_input_and_result_retry_bytes_exact=True,new_original_B1_numeric_correction_justified=False,application_native_qualified=False,soil_freezing_curve_qualified=False,whole_original_snow_application_qualified=False,universal_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,production_model_executions=0,old_model_periods_repeated=0,excluded_pair_actual_selections=0)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=verify(a.output.resolve().parent);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['closed_E32','original_native_reports']}))
