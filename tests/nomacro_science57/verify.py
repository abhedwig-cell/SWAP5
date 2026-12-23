"""Current composed physical phase owner; preserve original admitted scopes literally."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science57.current_scope import check,tree,blob,git
from tests.nomacro_science57.evidence import native_science,archive,H
SEAL='7162d2a673ecf30e27cc5171a02dd04e523bbdd3'
META={'integration/nomacro-science57/'+n for n in('STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def sealed():
    before,current=tree(SEAL),tree('HEAD');assert set(before)-META==set(current)-META
    for name,row in current.items():
        if name in META:continue
        if name=='tests/nomacro_science57/verify.py':
            normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob(SEAL,name))==normalize(blob('HEAD',name))
        else:assert row==before[name],('Changed sealed physical phase capability',name)
    return dict(actual_seal=SEAL,only_four_own_metadata_files_excepted=True)
def publication_dependencies_unchanged():check();sealed();return True

def predecessor():
    code,cm=archive('b58f63dd7e0592e7efe79f07441cc6811f0782b4','integration/nomacro-science56/AUDIT/SCIENCE56_CODE_ADMISSION_RAW_V1.zip','78755f37a5324f40542d811c3d1fcaba29a03a0be85fbd5d321307e24fbb82ca')
    meta,mm=archive('e68002d88ad00fa8331162461b0dab5e44ddfc50','integration/nomacro-science56/AUDIT/SCIENCE56_METADATA_SCOPE_V1.zip','85ef386d7b1c676c079501b518e050854c5505720548381dfd9839034bb3334e')
    a=cm['actual_admission'];m=mm['actual_metadata'];assert m['P']==a['M']=='c2174d7b5b9d2623d5897b0b206da2a3622bb1e0'and m['M']=='1e7dba5121f4b2b24d7e341402865d9930c9755c'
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
    assert retained['bounded_native_binding_science']['whole_SWAP_energy_qualified']is False
    return dict(status='ACTUAL_SCIENCE56_CODE_FOUR_METADATA_C_S_M_ORIGINAL_CUSTODY_PRESERVED',code_data='b58f63dd7e0592e7efe79f07441cc6811f0782b4',metadata_data='e68002d88ad00fa8331162461b0dab5e44ddfc50',actual_original_M_report_sha256=H(cb('M.json')),all_old_energy_local_residual_rollback_macro_and_practical_source_entries_literal=True,old_closed_owner_executed=False,old_owner_HEAD_projected=False)
def verify(output):
    scope=check();seal=sealed();past=predecessor();native=native_science()
    r=dict(status='CURRENT_NATIVE4_CLOSED_PHYSICAL_SOIL_PHASE_FULL_ENERGY_REFUSAL_AND_COLD_WITH_ADMITTED_SCIENCE56_PRESERVED',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,formal_predecessor=past,bounded_native_closed_physical_phase_science=native,actual_original_B1_equations_and_default_mode_preserved=True,actual_original_B1_heat_defect_established=False,bounded_closed_physical_phase_producer_qualified=True,general_coupled_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2));print(r['status']);return r
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
