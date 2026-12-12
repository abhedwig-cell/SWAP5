"""Exact add-only surface check; no closed predecessor owner on a new HEAD."""
import argparse,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='7d8363ca1340fddb7942b82f28127fee7cc0f2db'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def check(output):
    rows=git('diff','--name-status','--no-renames',BASE,'HEAD').decode().splitlines()
    for row in rows:
        status,path=row.split('\t')
        assert status=='A' and (path.startswith(('tests/nomacro_energy13/','integration/nomacro-energy13/')) or path in (
          'src/process/mod_phase_energy13.f90','.github/workflows/nomacro-energy13.yml')),(status,path)
        b=git('cat-file','blob','HEAD:'+path)
        assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==b
    result=dict(status='EXACT_ADD_ONLY_PHASE_LEDGER_OLD_ENTIRE_TREE_LITERAL_PASS',baseline=BASE,
      actual_source=git('rev-parse','HEAD').decode().strip(),added_paths=[r.split('\t')[1] for r in rows],
      original_B1_and_all_existing_source_application_reference_and_owners_literal=True,
      compiler_executions=0,model_executions=0,excluded_tillage_bottom9_model_and_negative_selections=0)
    output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();check(a.output)
