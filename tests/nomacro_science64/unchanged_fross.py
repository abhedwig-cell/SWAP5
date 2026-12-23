"""Owning F-CI96 source-preservation route for this exact input-only candidate.

No numerical RossFast PASS is created. All existing RossFast scripts stay literal.
Unknown or changed dependencies fail this gate and require owner reconciliation.
"""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science64.current_scope import check,git
from tests.nomacro_science64.verify import sealed
from tests.nomacro_science64.evidence import archive,predecessor

def preserve(output):
 scope=check();sealed();past=predecessor()
 code,mf=archive('80a7a50b86a4c4321f1d6833d613f4af0d54c21d','integration/nomacro-science63/AUDIT/SCIENCE63_CODE_ADMISSION_RAW_V1.zip','d5e755510c8e45324a31fffe6457a12ddd31416e0b4cbf8df82eb470f61318b7')
 selection=json.loads(code.read(mf['files']['M_SOURCE_LATEST_SELECTION.json']['member']));old='85d17a6f19a90efa050e06390385151da47408e7';assert selection['actual_head']==old
 gates=[r for r in selection['runs']if r['selected']and r['name']=='F-CI96 F-ROSS12 postimage preservation'];assert len(gates)==1 and gates[0]['status_before']=='completed'and gates[0]['conclusion_before']=='success'
 trees={}
 for path in ('src','reference'):
  actual=git('rev-parse','HEAD:'+path).decode().strip();original=git('rev-parse',old+':'+path).decode().strip();assert actual==original;trees[path]=actual
 r=dict(status='SCIENCE64_FCI96_ALL_ADMITTED_SOURCE_PRESERVED_NUMERICS_NOT_SELECTED_IMPACT',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),source_scope=scope,predecessor=past,unchanged_numerical_source_trees=trees,original_FCI96_actual_source=old,original_FCI96_terminal_workflow_id=gates[0]['id'],original_FCI96_terminal_conclusion='success',current_FROSS_numerical_selection='NOT_SELECTED_IMPACT',current_new_FROSS_physical_PASS=False,reason='Pure new Python native-input boundary; every prior numerical source, caller/state contract, physical input, test/oracle and full numerical runner entry remains literal after the four declared source-dispatch inverses. No RossFast caller is added.',unmapped_dependency_action='Fail, reconcile owning authority; do not silently inherit or start an unrelated campaign.',compiler_executions=0,model_executions=0,old_closed_owner_executed=False)
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2));print(json.dumps(r,sort_keys=True));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);preserve(p.parse_args().output)
