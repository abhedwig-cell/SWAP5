"""Strict owning impact route; old default/RossFast physics stays literal."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science65.current_scope import check,git,tree,blob,BASE
from tests.nomacro_science65.verify import sealed
from tests.nomacro_science65.evidence import predecessor,native_joint
from tests.nomacro_science64.evidence import archive

def preserve(output):
    scope=check();sealed();past=predecessor();joint=native_joint()
    z,mf=archive('80a7a50b86a4c4321f1d6833d613f4af0d54c21d','integration/nomacro-science63/AUDIT/SCIENCE63_CODE_ADMISSION_RAW_V1.zip','d5e755510c8e45324a31fffe6457a12ddd31416e0b4cbf8df82eb470f61318b7')
    selection=json.loads(z.read(mf['files']['M_SOURCE_LATEST_SELECTION.json']['member']));old='85d17a6f19a90efa050e06390385151da47408e7'
    assert selection['actual_head']==old
    gates=[r for r in selection['runs'] if r['selected'] and r['name']=='F-CI96 F-ROSS12 postimage preservation']
    assert len(gates)==1 and gates[0]['status_before']=='completed' and gates[0]['conclusion_before']=='success'
    baseline,now=tree(BASE),tree('HEAD');added_src={p for p in set(now)-set(baseline) if p.startswith('src/')}
    assert added_src=={'src/process/mod_water_energy_packet65.f90','src/process/mod_joint_water_energy65.f90'}
    assert all(now.get(p)==v for p,v in baseline.items() if p.startswith(('src/','reference/','app/')))
    assert git('rev-parse','HEAD:reference')==git('rev-parse',old+':reference')
    for path in added_src:
        body=blob('HEAD',path).lower();assert b'\n save' not in body and b'open(' not in body and b'write(' not in body
    # Exact old callers cannot acquire references to the two new opt-in modules.
    # check() also preserves every old test/oracle and complete runner body.
    result=dict(status='SCIENCE65_FCI96_ALL_ADMITTED_DEFAULT_SOURCE_PRESERVED_NEW_JOINT_PHYSICS_SEPARATELY_QUALIFIED',
        actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),source_scope=scope,
        formal_predecessor=past,actual_qualified_new_joint=joint,exclusive_added_source=sorted(added_src),all_old_source_reference_default_callers_literal=True,
        original_FCI96_actual_source=old,original_FCI96_terminal_workflow_id=gates[0]['id'],original_FCI96_terminal_conclusion='success',
        current_FROSS_numerical_selection='NOT_SELECTED_IMPACT',current_new_FROSS_physical_PASS=False,
        unmapped_dependency_action='Fail and reconcile the owning scope; no silent inheritance or unrelated campaign',
        compiler_executions=0,model_executions=0,old_closed_owner_executed=False,whole_SWAP_energy_qualified=False)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);preserve(p.parse_args().output)
