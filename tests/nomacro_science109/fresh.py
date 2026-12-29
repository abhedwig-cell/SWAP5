"""Pure current reader checkpoint; no production executable or compiler starts."""
import argparse,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:]=[str(R)]+[p for p in sys.path if Path(p or '.').resolve()!=Path(__file__).resolve().parent and Path(p or '.').resolve()!=R]
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science109.evidence import previous108,selected

def main(output):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');pins=json.loads((R/'integration/nomacro-science109/CURRENT_CUSTODY_V1.json').read_bytes())
 for p in ['app','src','reference']:assert git('rev-parse',actor+':'+p)==git('rev-parse','59e9e83ef5241d30a95d8469245cd4911225e83b:'+p)
 prior=previous108(pins['unchanged_science108_metadata_admission']);science=selected(pins);assert science['current_binding_rechecked_at']==actor
 r=dict(status='CURRENT109_FRESH_LOCAL_CELL_OPERATOR_SOIL_PREFIX_LITERAL108_INHERITANCE_AND_ORIGINAL_PROFILE_ROLES_PASS',actual_reader_source=actor,current_immutable108_admission=prior,current_selected109=science,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,root_task_active=True,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);main(p.parse_args().output)
