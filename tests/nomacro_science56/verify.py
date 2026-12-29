"""Current source owner; retain original science identities without old HEAD projection."""
import argparse,copy,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science56.current_scope import check,tree,blob,git
from tests.nomacro_science56.evidence import native_science,archive,H
SEAL='5ccbb52ffbcc8e0d341b043611d07167f5337739'
META={'integration/nomacro-science56/'+n for n in('STATUS.json','RECOVERY.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def sealed():
    before,current=tree(SEAL),tree('HEAD');assert set(before)-META==set(current)-META
    for name,row in current.items():
        if name in META:continue
        if name=='tests/nomacro_science56/verify.py':
            normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob(SEAL,name))==normalize(blob('HEAD',name))
        else:assert row==before[name],('Changed sealed native interface capability',name)
    return dict(actual_seal=SEAL,only_four_own_metadata_files_excepted=True)
def publication_dependencies_unchanged():check();sealed();return True

def predecessor():
    code,cm=archive('ac74ba1bcad2dd095d3941af242b336d41dae36e','integration/nomacro-science55/AUDIT/SCIENCE55_CODE_ADMISSION_RAW_V1.zip','7a04daeecea42b10e7b6e043535b472271f7bacba047127c1612642256be11e7')
    meta,mm=archive('b5822c0d859fe5c68a25ada6c679c606f5ceb3bb','integration/nomacro-science55/AUDIT/SCIENCE55_METADATA_SCOPE_V1.zip','e9ac4d781e8d9770c336e8e32d411e9a8b6cce62c54e81251989d866bb8b97a7')
    a=cm['actual_admission'];m=mm['actual_metadata'];assert m['P']==a['M']=='e4078262ec6d9497f9c99e9f8268ed78e1a9fd49'and m['M']=='33206bed6a5dfee9133dd01490894383ce3cb9c9'
    assert a['PR_selected_terminal_success']==11 and a['canonical_selected_terminal_success']==5 and a['premerge_guard_observed_zero_exit_before_separate_merge_call']and m['premerge_guard_observed_zero_exit_before_separate_merge_call']
    reports=[];mrs=[]
    def cb(name):return code.read(cm['files']['science55-current-source-admission-v3/'+name]['member'])
    def mb(name):return meta.read(mm['files'][name]['member'])
    for label in('C','S','M'):
        assert git('rev-parse',a[label]+'^{tree}').decode().strip()==a['actual_tree'];r=json.loads(cb(label+'.json'));assert r.pop('actual_head')==a[label]and r['scope'].pop('actual_head')==a[label];reports.append(r)
        assert mb('METADATA_'+label+'_RAW_COMMIT.bin')==git('cat-file','commit',m[label]);r=json.loads(mb('METADATA_'+label+'.json'));assert r.pop('actual_metadata_head')==m[label];mrs.append(r)
        assert git('rev-parse',m[label]+'^{tree}').decode().strip()==m['actual_tree']
    assert reports[0]==reports[1]==reports[2]and mrs[0]==mrs[1]==mrs[2]
    for actors in(a,m):
        for label in('S','M'):assert git('show','-s','--format=%P',actors[label]).decode().split()==[actors['P'],actors['C']]
    retained=json.loads(cb('M.json'));assert retained['whole_SWAP_energy_qualified']is False and retained['actual_original_B1_heat_defect_established']is False
    assert retained['unchanged_energy52_native_science']['whole_SWAP_energy_qualified']is False
    return dict(status='ACTUAL_SCIENCE55_CODE_AND_FOUR_METADATA_C_S_M_ORIGINAL_CUSTODY_PRESERVED',code_data='ac74ba1bcad2dd095d3941af242b336d41dae36e',metadata_data='b5822c0d859fe5c68a25ada6c679c606f5ceb3bb',actual_original_M_report_sha256=H(cb('M.json')),all_old_energy_local_residual_rollback_macro_and_practical_source_entries_literal=True,old_closed_owner_executed=False,old_owner_HEAD_projected=False)
def verify(output):
    scope=check();seal=sealed();past=predecessor();native=native_science()
    r=dict(status='CURRENT_NATIVE4_FULL_WATER_AND_CALORIC_RECEIPT_BINDING_WITH_ADMITTED_SCIENCE55_PRESERVED',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,formal_predecessor=past,bounded_native_binding_science=native,actual_original_B1_equations_and_default_mode_preserved=True,actual_original_B1_heat_defect_established=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,actual_soil_phase_state_producer_qualified=False,soil_freezing_curve_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2));print(r['status']);return r
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
