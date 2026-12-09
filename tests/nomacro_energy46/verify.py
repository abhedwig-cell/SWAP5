"""Current composed source owner; reuse immutable independently read proof."""
import argparse,hashlib,io,json,pathlib,re,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy46.current_scope import BASE,check,tree,git,HOOK,ARTIFACT,PUBHOOK
from tests.nomacro_energy46.predecessor import verify as predecessor
from tests.nomacro_energy46.macro_predecessor import verify as macro_predecessor
from tests.nomacro_energy34.retained import archive
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
SCI='070057a109ee79c2a8a98cc34e103db7f87c802b';READER='9d131287c49913e0a4be1b05cdc3c83d57fd1754'
DATA='eb9567d4239ab544c697599d85f87dfe25511716';RAW='integration/nomacro-energy46/RAW/ENERGY46_CURRENT_RAW_V1.zip';SHA='70f5c05cbfdb3b49a75ae373ef639547d545f4bfc1b0ac38b0c161ec7f6c299a'
SEAL='35bff047a0830ea0947d4d8ed4f1d52c3fdcc529'
META={'integration/nomacro-energy46/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,p):return git('cat-file','blob',ref+':'+p)
def publication_dependencies_unchanged():check();return True
def verify():
 scope=check();sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
 for p,row in current.items():
  n=p.decode()
  if n in META:continue
  if n=='tests/nomacro_energy46/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(blob('HEAD',n))==normalize(blob(SEAL,n))
  else:assert row==sealed[p],n
 past=predecessor();macro=macro_predecessor();raw=archive(DATA,RAW,SHA);mf=json.loads(raw.read('MANIFEST.json'));assert mf['main_scientific_source']==SCI and mf['main_scientific_run']==48311861293 and mf['independent_reader']==READER
 methods=['CONTRACT_PROSPECTIVE_V1.json','driver.f90','reference.py','build.py','retained.py','portable.py','source.py','emit.py','qualify.py']
 for n in methods:p='tests/nomacro_energy46/'+n;assert blob('HEAD',p)==blob(SCI,p)
 assert blob('HEAD','tests/nomacro_energy46/read_http.py')==blob(READER,'tests/nomacro_energy46/read_http.py')
 for n in mf['files']:
  if n.startswith('source/'):
   p=n[7:];assert N(raw.read(n))==blob(SCI,p)==blob('HEAD',p)
 api=json.loads(raw.read('main/API.json'));assert api['source']==SCI and api['run']==48311861293 and len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs']);assert api==json.loads(blob('HEAD','integration/nomacro-energy46/ORIGINAL_NATIVE_ARTIFACTS.json'));reports=[]
 for p in api['artifacts']:
  aid=str(p['id']);b=raw.read('native-main/'+aid+'.zip');assert H(b)==p['digest'].split(':')[1] and len(b)==p['size_in_bytes'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;original=json.loads(z.read('trial/RESULT.json'));build=json.loads(z.read('build/BUILD.json'));receipt=json.loads(raw.read('read-main/'+aid+'/RESULT.json'));assert receipt['actual_reader_source']==READER and receipt['original_scientific_source']==SCI and receipt['original_scientific_run']==48311861293 and receipt['original_HTTP_id']==p['id'] and receipt['original_HTTP_sha256']==H(b)
  assert build['actual_source']==original['actual_execution_source']==original['actual_build_source']==original['actual_reader_source']==SCI and receipt['compiler_sha256']==build['compiler_sha256']==original['compiler_sha256'] and receipt['optimization']==build['optimization']==original['optimization'];assert build['compiler_executions']==2 and len(build['objects'])==7 and len(build['reused_objects'])==6 and len(build['invocations'])==2 and all(x['returncode']==0 for x in build['invocations'])
  for n,s in build['objects'].items():assert H(z.read('build/'+n))==s
  fresh=receipt['actual_fresh_independent'];assert fresh==original['independent'] and [fresh[n]['frames'] for n in ['full','cold','refusal']]==[81,29,2]
  for n,q in fresh.items():
   assert q==json.loads(z.read('trial/'+n+'/INDEPENDENT.json'));assert float(q['max_cell_J_cm2'])<=1e-9 and float(q['max_interval_J_cm2'])<=1e-9 and float(q['max_full_origin_J_cm2'])<=1e-9 and q['old_original_periods_executed']==q['excluded_pair_actual_selections']==0
  assert original['cold_all_29_owned_states_exact'] and original['refusal_owned_state_all_bytes_exact'] and original['valid_retry_without_owned_restore_exact'] and original['wrong_model_binding_refused_before_frame'];assert fresh['refusal']['refusal_seen'] and len(fresh['refusal']['refusal_parents'])==2
  assert z.read('trial/full/FINAL_STATE.bin')==z.read('trial/cold/FINAL_STATE.bin') and z.read('trial/refusal/FINAL_STATE.bin')==z.read('trial/full/STATE-000030.bin') and z.read('trial/refusal/REFUSAL_BEFORE.bin')==z.read('trial/refusal/REFUSAL_AFTER.bin')
  assert receipt['retained_actual_numeric_products']==6 and receipt['new_compile_link_invocations']==2 and receipt['no_downloaded_binary_executed'];assert not receipt['whole_new_public_runtime_qualified'] and not receipt['whole_application_empty_warm_ice_transition_qualified'] and not receipt['whole_SWAP_energy_qualified'];reports.append(receipt)
 assert len({(q['compiler_sha256'],q['optimization']) for q in reports})==4
 return dict(status='CURRENT_FORMAL_E45_COMPOSITION_PRESERVED_NEW_OFFLINE_THERMAL34_FULL_ENERGY_COLD_INTERNAL_REFUSAL_NATIVE4_IMMUTABLE_PROOF_REUSED',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,formal_predecessor=past,actual_macro_project08_predecessor=macro,original_scientific_source=SCI,original_scientific_run=48311861293,original_independent_reader=READER,original_raw_data=DATA,original_raw_sha256=SHA,original_native_reports=reports,retained_numeric_products=6,new_compile_link_invocations_per_native_context=2,native_contexts=4,full_intervals_each=81,cold_intervals_each=29,refusal_same_worker_accepted_interval_before_failure=True,complete_owned_state_refusal_and_retry_bytes_exact=True,maximum_cell_J_cm2=max(float(q['actual_fresh_independent'][n]['max_cell_J_cm2']) for q in reports for n in ['full','cold','refusal']),maximum_full_origin_J_cm2=max(float(q['actual_fresh_independent'][n]['max_full_origin_J_cm2']) for q in reports for n in ['full','cold','refusal']),actual_original_B1_and_defaults_literal=True,old_owners_replayed=False,old_owner_HEAD_projected=False,old_numerical_graphs_reexecuted=False,old_original_periods_executed=0,compiler_executions=0,production_model_executions=0,whole_new_public_runtime_qualified=False,whole_application_empty_warm_ice_transition_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();q=verify();a.output.write_text(json.dumps(q,indent=2)+'\n');print({k:v for k,v in q.items() if k not in ['formal_predecessor','original_native_reports']})
