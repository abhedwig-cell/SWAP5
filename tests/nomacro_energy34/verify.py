"""Current composed real application/source owner, original native evidence only."""
import argparse,contextlib,copy,hashlib,io,json,pathlib,re,sys,tempfile,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy34.source import BASE,check,tree,git
from tests.nomacro_energy34.predecessor import verify as predecessor
from tests.nomacro_energy34.read_http import read as read_main
from tests.nomacro_energy34.read_restore_http import read as read_restore
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='d3371a24dfde57df504fb4dd2d59c27bc7093b07'
CONSUMER='481e756931bc84b2adaf46dd0f1ffbc3c8b04ae1'
READER='e4c8f44fb466a1730a77dfc7b3b84c1e1e099648'
RESTORE_READER='7e0b3571806b2ddaa78ac3f65c33f54d76e3a37c'
DATA='9e75b04eb5dc7dbec03b2077ffe04108169cbbf6'
RAW='integration/nomacro-energy34/RAW/ENERGY34_CURRENT_RAW_V1.zip.parts.json'
SHA='fb2445b89230aa24c29ab637b5193ab6620be86dc9e6469361d497b021578c92'
SEAL='0000000000000000000000000000000000000000'
META={'integration/nomacro-energy34/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def publication_dependencies_unchanged():check();return True
def normalize(r):
 q=copy.deepcopy(r);q.pop('actual_reader_source');return q
def verify(work_root):
 scope=check();assert SEAL!='0'*40;git('merge-base','--is-ancestor',SEAL,'HEAD');sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
 for name,row in current.items():
  p=name.decode()
  if p in META:continue
  if p=='tests/nomacro_energy34/verify.py':
   norm=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert norm(blob('HEAD',p))==norm(blob(SEAL,p))
  else:assert row==sealed[name],p
 prior=predecessor();index=json.loads(blob(DATA,RAW));assert index['sha256']==SHA and index['bytes']==90174862;parts=[]
 for q in index['parts']:
  b=blob(DATA,q['path']);assert len(b)==q['bytes'] and H(b)==q['sha256'];parts.append(b)
 body=b''.join(parts);assert len(body)==index['bytes'] and H(body)==SHA;raw=zipfile.ZipFile(io.BytesIO(body));assert raw.testzip() is None;mf=json.loads(raw.read('MANIFEST.json'))
 assert mf['main_scientific_source']==SCI and mf['main_scientific_run']==48218157890 and mf['decoder_consumer_source']==CONSUMER and mf['decoder_consumer_run']==48219511728
 assert mf['primary_reader_V2_exact_suffix_reuse']==READER and mf['decoder_reader']==RESTORE_READER
 for n,p in mf['files'].items():b=raw.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 physical=['app/soil_energy34/runtime.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','tests/nomacro_energy34/observer.f90','reference/soil-energy08/oracle.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy30/read_application.py']
 for p in physical:assert raw.read('source/'+p).replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p)
 for name in ['application.py','build.py','emit.py','prepare.py','qualify.py','read_application.py','portable.py','retained.py']:
  p='tests/nomacro_energy34/'+name;assert raw.read('method/'+name).replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p)
 for name,actor in [('decoder.py',CONSUMER),('restore_consumer.py',CONSUMER),('read_http.py',READER),('read_restore_http.py',RESTORE_READER)]:
  p='tests/nomacro_energy34/'+name;assert raw.read('method/'+name).replace(b'\r\n',b'\n')==blob(actor,p)==blob('HEAD',p)
 main_api=json.loads(raw.read('main/API.json'));restore_api=json.loads(raw.read('restore/API.json'))
 for api,source,run in [(main_api,SCI,48218157890),(restore_api,CONSUMER,48219511728)]:
  assert api['source']==source and api['run']==run and len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
 failure=json.loads(raw.read('original-tooling-failure/RESTORE_G0_FAILURE_ROLES.json'));assert failure['source']=='f2579a5977200886fffb173c8a82aad63c91fe4a' and failure['run']==48219356657 and len(failure['jobs'])==4 and failure['correction_source']==CONSUMER
 for job,p in failure['jobs'].items():
  b=raw.read('original-tooling-failure/RESTORE_G0_JOB_'+job+'.log');assert H(b)==p['sha256'] and len(b)==p['bytes'] and b"ModuleNotFoundError: No module named 'tests.nomacro_energy30'" in b and p['role']=='TOOLING_FAILURE_BEFORE_CONTROL_OR_MODEL_EXECUTION_NOT_SCIENTIFIC_PASS'
 routing=json.loads(raw.read('contract/FIRST_ROUTING_REFUSAL.json'));assert routing['accepted_days']==2 and routing['phase_liquid_export_kg_m2']==2 and float(routing['actual_day3_top_water_cm'])>.39 and routing['gate_unchanged'] and not routing['old_B1_or_Snow_numerical_defect_claimed']
 work_root=work_root.resolve();work_root.mkdir(exist_ok=True,parents=True);reports=[];restores=[]
 with tempfile.TemporaryDirectory(prefix='energy34-read-',dir=work_root) as tmp:
  folder=pathlib.Path(tmp).resolve();assert folder.is_relative_to(work_root);main_paths={}
  for item in main_api['artifacts']:
   aid=str(item['id']);b=raw.read('native-main/'+aid+'.zip');assert len(b)==item['size_in_bytes'] and H(b)==item['digest'].split(':')[1];path=folder/(aid+'.zip');path.write_bytes(b);main_paths[aid]=path
   with contextlib.redirect_stdout(io.StringIO()):r=read_main(path,H(b),SCI,aid,folder/('main-'+aid))
   assert r['actual_reader_source']==git('rev-parse','HEAD').decode().strip();old=json.loads(raw.read('read-main/'+aid+'/v2/RESULT.json'));assert old['actual_reader_source']==READER and normalize(r)==normalize(old);reports.append(normalize(r))
  for item in restore_api['artifacts']:
   aid=str(item['id']);b=raw.read('native-restore/'+aid+'.zip');assert len(b)==item['size_in_bytes'] and H(b)==item['digest'].split(':')[1];path=folder/(aid+'.zip');path.write_bytes(b);old=json.loads(raw.read('read-restore/'+aid+'/v1/RESULT.json'))
   with contextlib.redirect_stdout(io.StringIO()):r=read_restore(path,H(b),CONSUMER,aid,main_paths[str(old['original_native_artifact'])],folder/('restore-'+aid))
   assert r['actual_reader_source']==git('rev-parse','HEAD').decode().strip() and old['actual_reader_source']==RESTORE_READER and normalize(r)==normalize(old);restores.append(normalize(r))
 assert len({(r['compiler_sha256'],r['optimization']) for r in reports})==len({(r['compiler_sha256'],r['optimization']) for r in restores})==4
 maximum=max(float(r['maximum_full_origin_prefix_J_cm2']) for r in reports);assert maximum<=1e-9
 return dict(status='CURRENT_COMPOSED_ACTUAL_OPEN_PHASE_WARM_SOIL_FULL_ENERGY_NATIVE_COLD_EMPTY_POST_SOIL_REFUSAL_AND_DECODER_SOURCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,closed_E33=prior,original_scientific_source=SCI,original_scientific_run=48218157890,original_decoder_source=CONSUMER,original_decoder_run=48219511728,original_raw_data=DATA,original_raw_parts_index=RAW,original_raw_sha256=SHA,original_native_reports=reports,original_decoder_reports=restores,maximum_full_origin_prefix_J_cm2=maximum,fixed_soil_cell_and_whole_energy_gate_J_cm2='1e-9',fixed_phase_energy_gate_J_m2='1e-5',fixed_phase_mass_gate_kg_m2='1e-12',bounded_declared_open_phase_warm_soil_application_energy_qualified=True,complete_hot_cold_clean_worker_retry_result_end_and_macro_bytes_exact=True,actual_post_soil_owned_accepted_bytes_unchanged=True,decoder_refusals_per_native_context=13,all_old_numerical_objects_reused_at_original_identity=True,new_original_B1_numeric_correction_justified=False,universal_private_water_crop_rollback_qualified=False,whole_original_snow_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,production_model_executions=0,old_model_periods_repeated=0,excluded_pair_actual_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=verify(a.output.resolve().parent);a.output.write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ['closed_E33','original_native_reports','original_decoder_reports']})
