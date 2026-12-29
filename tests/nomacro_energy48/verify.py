"""Current composed E48 source admission, immutable genuine actors, zero replay."""
import argparse,hashlib,json,pathlib,re,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.current_scope import check,tree,blob,git
from tests.nomacro_energy48.evidence import formal_predecessor,native_science
from tests.nomacro_energy47.evidence import verify as unchanged_warm_bare_science
SEAL='7a7d426370819294402f9b8fab11543b6fbc0e81'
META={'integration/nomacro-energy48/'+n for n in ['STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
def sealed():
 old,current=tree(SEAL),tree('HEAD');assert set(old)-META==set(current)-META
 for n,row in current.items():
  if n in META:continue
  if n=='tests/nomacro_energy48/verify.py':
   norm=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b);assert norm(blob(SEAL,n))==norm(blob('HEAD',n))
  else:assert row==old[n],('Changed sealed capability',n)
 return dict(actual_seal=SEAL,only_own_four_metadata_files_excepted=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=formal_predecessor();native=native_science();warm=unchanged_warm_bare_science();warm.pop('original_native_reports')
 result=dict(status='CURRENT_E48_SHARED_ORIGIN_PHASE_TO_BARE_NATIVE4_COLD_FULL_ENERGY_REAL_REFUSAL_AND_ALL_ADMITTED_E47_PRESERVED',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,formal_predecessor=past,unchanged_actual_water_warm_bare_science=warm,terminal_phase_bare_native_science=native,actual_original_B1_equations_and_default_mode_preserved=True,pure_offline_phase_to_bare_combined_energy_native4_qualified=True,actual_original_water_phase_to_bare_transition_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,canonical_admitted=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();verify(a.output)
