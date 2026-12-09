"""Current composed energy capability: exact immutable science, no replay."""
import argparse,hashlib,importlib.util,json,pathlib,re,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy47.current_scope import BASE,SCI,check,tree,blob,git
from tests.nomacro_energy47.evidence import verify as science
from tests.nomacro_energy47.predecessor import verify as predecessor
SEAL='f0caa8ebaf4272ad3656423022a70b4d15900558'
META={'integration/nomacro-energy47/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
H=lambda b:hashlib.sha256(b).hexdigest()
def sealed():
 old,current=tree(SEAL),tree('HEAD');assert set(old)-META==set(current)-META
 for n,row in current.items():
  if n in META:continue
  if n=='tests/nomacro_energy47/verify.py':
   norm=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b);assert norm(blob(SEAL,n))==norm(blob('HEAD',n))
  else:assert row==old[n],('Changed sealed capability',n)
 return dict(actual_seal=SEAL,only_own_four_metadata_files_excepted=True)
def runtime_join():
 q=json.loads(blob('HEAD','integration/nomacro-energy47/RC1_RUNTIME_SOURCE_JOIN_V1.json'));assert q['actual_scientific_source']==SCI and q['canonical']=='458cfb47f9f6216e896d106b9de1db6ba011d61e';old=tree(SCI);current=tree('HEAD');exceptions=[]
 for name,p in q['runtime_entries'].items():
  assert old[name]==p['scientific_git_entry'] and current[name]==p['current_canonical_git_entry'];prior=blob(SCI,name);now=blob('HEAD',name);assert p['actual_original_hash'] in [H(prior),H(prior.replace(b'\n',b'\r\n'))]
  if not p['RC1_metadata_only_delta']:assert now==prior;continue
  exceptions.append(name);s=now.decode();assert s.count('from source_identity import source_commit\n')==1;s=s.replace('from source_identity import source_commit\n','',1)
  if name.endswith('fortran_build.py'):s=s.replace('source_head=source_commit(ROOT)',"source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,env=env).decode().strip()")
  else:
   assert name=='app/hybrid_water/macro_project.py';s=s.replace("'macro_project.py','source_identity.py',","'macro_project.py',",1).replace('host_source_head=source_commit(ROOT)',"host_source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()")
  assert s.encode()==prior,('Changed source identity seam beyond exact RC1 metadata',name)
 assert sorted(exceptions)==sorted(q['metadata_only_intersections']) and len(q['runtime_entries'])==221
 return dict(actual_scientific_source=SCI,current_baseline=BASE,literal_runtime_entries=219,exact_metadata_only_intersections=exceptions,original_build_execution_reader_identities_not_relabelled=True,old_physical_periods_reexecuted=0)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();join=runtime_join();past=predecessor();proof=science()
 # Read only the current crop's immutable scientific data. Its closed whole-tree
 # owner is deliberately not called at this successor HEAD.
 path=ROOT/'tests/macro_crop09/data.py';spec=importlib.util.spec_from_file_location('energy47_unchanged_crop_science',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);crop=module.verify(output.parent/(output.stem+'-crop-raw'))
 result=dict(status='CURRENT_FULL_ENERGY47_ACTUAL_WATER_WARM_BARE_NATIVE4_COLD_INTERNAL_REFUSAL_AND_ALL_PRIOR_CAPABILITIES_PRESERVED',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,runtime_source_join=join,formal_predecessor=past,unchanged_current_crop_science=crop,science=proof,actual_original_B1_equations_and_default_mode_preserved=True,full_energy_warm_bare_actual_water_native4_qualified=True,whole_application_empty_warm_ice_transition_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,canonical_admitted=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();verify(a.output)
