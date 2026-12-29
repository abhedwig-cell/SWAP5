"""E23 changes only the new profile consumer; all admitted physics is literal."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='b1d0b88d921d1a1d0b29a251817505635f8bfa55';sys.path.insert(0,str(ROOT))
def check():
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();changes=subprocess.check_output(['git','diff','--name-status',BASE,head],cwd=ROOT).decode().splitlines();assert changes
 for row in changes:
  status,path=row.split('\t');assert status=='A' and (path.startswith(('tests/nomacro_energy23/','integration/nomacro-energy23/')) or path=='.github/workflows/nomacro-energy23.yml'),row
 return dict(status='CURRENT_GASH_PROFILE_ADDITIONS_ONLY_ALL_ADMITTED_PHYSICS_LITERAL_PASS',actual_head=head,base=BASE,changes=changes,all_app_SRC_default_and_closed_owners_literal=True,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,canonical_Gash_admitted=False,excluded_pair_actual_selections=0)
if __name__=='__main__':print(json.dumps(check(),indent=2))
