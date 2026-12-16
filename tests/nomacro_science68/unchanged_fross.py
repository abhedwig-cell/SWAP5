"""No production bytes change; preserve actual RossFast evidence and registration source."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science68.current_scope import check,git,BASE
from tests.nomacro_science68.verify import sealed
from tests.nomacro_science68.evidence import actual67,original_local68,predecessor66,inherited66,native67,archive
def preserve(output):
 scope=check();sealed();past=predecessor66();code67=actual67();kept=inherited66();energy=native67();local=original_local68()
 z,mf=archive('80a7a50b86a4c4321f1d6833d613f4af0d54c21d','integration/nomacro-science63/AUDIT/SCIENCE63_CODE_ADMISSION_RAW_V1.zip','d5e755510c8e45324a31fffe6457a12ddd31416e0b4cbf8df82eb470f61318b7');selection=json.loads(z.read(mf['files']['M_SOURCE_LATEST_SELECTION.json']['member']));old='85d17a6f19a90efa050e06390385151da47408e7';assert selection['actual_head']==old
 gates=[r for r in selection['runs'] if r['selected'] and r['name']=='F-CI96 F-ROSS12 postimage preservation'];assert len(gates)==1 and gates[0]['status_before']=='completed' and gates[0]['conclusion_before']=='success'
 assert git('rev-parse','HEAD:reference')==git('rev-parse',old+':reference') and git('rev-parse','HEAD:src')==git('rev-parse',BASE+':src')
 r=dict(status='SCIENCE68_FCI96_ALL_PRODUCTION_LITERAL_EXPLICIT_REGISTRATION_AND_ORIGINAL_NATIVE_ORACLES_PRESERVED',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),source_scope=scope,formal_predecessor66=past,actual67_source_and_failed_postimage=code67,preserved_native_N2_N4_N34=kept,preserved_native_N1_N2=energy,original_FSI35_local_native=local,all_production_application_reference_bytes_literal=True,original_FCI96_actual_source=old,original_FCI96_terminal_workflow_id=gates[0]['id'],original_FCI96_terminal_conclusion='success',current_FROSS_numerical_selection='NOT_SELECTED_IMPACT',current_new_FROSS_physical_PASS=False,compiler_executions=0,model_executions=0,old_closed_owner_executed=False,whole_SWAP_energy_qualified=False)
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);preserve(p.parse_args().output)
