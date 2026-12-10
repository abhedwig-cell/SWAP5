"""Current composed open thermal boundary; preserve actual admitted scopes literally."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science58.current_scope import check,tree,blob,git
from tests.nomacro_science58.evidence import native_science,parallel_admission,archive,H
SEAL='b770765f5ae71fbd5ff71750048c9bb6be548b98'
META={'integration/nomacro-science58/'+n for n in('STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def sealed():
    before,current=tree(SEAL),tree('HEAD');assert set(before)-META==set(current)-META
    for name,row in current.items():
        if name in META:continue
        if name=='tests/nomacro_science58/verify.py':
            normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob(SEAL,name))==normalize(blob('HEAD',name))
        else:assert row==before[name],('Changed sealed physical phase capability',name)
    return dict(actual_seal=SEAL,only_four_own_metadata_files_excepted=True)

def publication_dependencies_unchanged():check();sealed();return True

def predecessor():
    code,cm=archive('c1b8198be4c99c57326495e7c61fc3f118a911f9','integration/nomacro-science57/AUDIT/SCIENCE57_CODE_ADMISSION_RAW_V1.zip','20930c45d84466f09abec5d42bbfa8264e8d5d9223c4556737f74802135b4644')
    meta,mm=archive('9d50bb9e7e1f835dc236023bb9306516f0387be8','integration/nomacro-science57/AUDIT/SCIENCE57_METADATA_SCOPE_V1.zip','d23261907d076b8aeb1707358e84be81d602e9684019fdc5a35760e361137f70')
    a=cm['actual_admission'];m=mm['actual_metadata'];assert m['P']==a['M']=='273d74f02bff166ecf7b950fb9720aa97b6554e8'and m['M']=='f50dcf99a73c92411352790b8ce780499ac90528'
    assert a['PR_selected_terminal_success']==11 and a['canonical_selected_terminal_success']==5 and a['premerge_guard_observed_zero_exit_before_separate_merge_call']and m['premerge_guard_observed_zero_exit_before_separate_merge_call']
    def cb(name):return code.read(cm['files'][name]['member'])
    def mb(name):return meta.read(mm['files'][name]['member'])
    reports=[];mrs=[]
    for label in('C','S','M'):
        assert cb(label+'_RAW_COMMIT.bin')==git('cat-file','commit',a[label]);assert git('rev-parse',a[label]+'^{tree}').decode().strip()==a['actual_tree']
        r=json.loads(cb(label+'.json'));assert r.pop('actual_head')==a[label]and r['scope'].pop('actual_head')==a[label];reports.append(r)
        assert mb('METADATA_'+label+'_RAW_COMMIT.bin')==git('cat-file','commit',m[label]);r=json.loads(mb('METADATA_'+label+'.json'));assert r.pop('actual_metadata_head')==m[label];mrs.append(r)
        assert git('rev-parse',m[label]+'^{tree}').decode().strip()==m['actual_tree']
    assert reports[0]==reports[1]==reports[2]and mrs[0]==mrs[1]==mrs[2]
    for actors in(a,m):
        for label in('S','M'):assert git('show','-s','--format=%P',actors[label]).decode().split()==[actors['P'],actors['C']]
    retained=json.loads(cb('M.json'));assert retained['whole_SWAP_energy_qualified']is False and retained['actual_original_B1_heat_defect_established']is False
    assert retained['bounded_native_closed_physical_phase_science']['whole_SWAP_energy_qualified']is False
    return dict(status='ACTUAL_SCIENCE57_CODE_FOUR_METADATA_C_S_M_ORIGINAL_CUSTODY_PRESERVED',code_data='c1b8198be4c99c57326495e7c61fc3f118a911f9',metadata_data='9d50bb9e7e1f835dc236023bb9306516f0387be8',actual_original_M_report_sha256=H(cb('M.json')),all_old_energy_local_residual_rollback_macro_and_practical_source_entries_literal=True,old_closed_owner_executed=False,old_owner_HEAD_projected=False)

def verify(output):
 scope=check();seal=sealed();past=predecessor();parallel=parallel_admission();native=native_science()
 r=dict(status='CURRENT_NATIVE4_OPEN_SOIL_ALL_PORT_ENERGY_GROSS_DONOR_REFUSAL_AND_COLD_WITH_ADMITTED_SCIENCE57_AND_MACRO_TABLE12_PRESERVED',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,formal_predecessor=past,parallel_admitted_macro_table12=parallel,bounded_native_open_soil_full_energy_science=native,actual_original_B1_equations_and_default_mode_preserved=True,actual_original_B1_heat_defect_established=False,bounded_prescribed_liquid_flux_physical_phase_full_energy_qualified=True,general_coupled_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2));print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
