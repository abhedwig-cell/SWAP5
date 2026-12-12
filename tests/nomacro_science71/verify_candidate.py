"""Read retained completed components, while retaining the original runtime failure.

This is a candidate evidence inspector, not the canonical release/admission owner.
It does not rerun or relabel old producers, model executions or sealed owners.
"""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.current_scope import check
from tests.nomacro_science71.git_bytes import RetainedArchive,H

def retained_read(archive,path):
    row=archive.manifest['files'][path]
    if 'member' in row:return archive.read(path)
    # This original HTTP capsule uses literal logical ZIP paths, unlike CAS.
    assert 'retained_data' not in row
    body=archive.original.read(path)
    assert len(body)==row['bytes'] and H(body)==row['sha256']
    archive.read_rows[path]=row
    return body

def verify(output):
    scope=check();directory=ROOT/'integration/nomacro-science71'
    archives={}
    for label,name in [('native','NATIVE_READ_PROBE_CUSTODY.json'),('zero','ZERO_PRESERVATION_CUSTODY.json'),('address','ADDRESS_DIAGNOSTIC_CUSTODY.json')]:
        archive=RetainedArchive(json.loads((directory/name).read_bytes()))
        # Actual bytes, including external CAS compiler/state bodies, not only receipts.
        for path in archive.manifest['files']:retained_read(archive,path)
        archives[label]=archive
    native=archives['native'];zero=archives['zero']
    first=json.loads(retained_read(native,'audit/FIRST_NATIVE_HTTP_FRESH_READ71_V1.json'))
    probe=json.loads(retained_read(native,'audit/WINDOWS_O2_PROBE_FRESH_READ71_V1.json'))
    preservation=json.loads(zero.read('audit/ZERO_PRESERVATION_READ71_V1.json'))
    address=json.loads(retained_read(archives['address'],'audit/ADDRESS_DIAGNOSTIC_INDEPENDENT_READ71_V1.json'))
    assert address['complete_AddressSanitizer_instrumentation_confirmed'] and address['no_reported_address_error_in_selected_execution']
    assert address['actual_completed_N4_cases']==6 and address['actual_compared_full_native_frames']==12
    assert address['all_N4_stdout_exact_original_Linux_O2'] and address['all_N4_before_and_accepted_native_frames_exact_original_Linux_O2']
    assert not address['original_O2_runtime_qualification'] and not address['universal_UndefinedBehaviorSanitizer_coverage']
    assert address['original_Windows_SIGSEGV_still_failure'] and address['three_prior_compiler_censors_still_censored']
    assert first['original_jobs_success']==3 and first['original_jobs_failure']==1
    assert first['actual_original_trajectory_components_completed_and_independently_read']==4
    assert first['actual_original_joint_components_successfully_completed_and_independently_read']==3
    assert first['actual_trajectory_accepted_steps']==112 and first['actual_trajectory_full_hot_process_cold_pairs']==48
    assert probe['bounded_completed_Windows_O2_joint_component_evidence_qualified']
    assert probe['original_matrix_SIGSEGV_still_failure'] and not probe['runtime_robustness_qualified']
    assert probe['original_failure_cause']=='UNRESOLVED_NOT_REPRODUCED'
    assert probe['actual_completed_distinct_physical_cases']==12 and probe['actual_successful_N4_processes']==3
    assert preservation['old_zero_surface_behavior_qualified']
    assert preservation['retained_full_native_pair_count']==556 and preservation['O0_O2_full_native_pair_count']==278
    assert all(not r['whole_SWAP_energy_qualified'] and r['excluded_pair_actual_selections']==0 for r in [first,probe,preservation])
    result=dict(status='CANDIDATE_BOUNDED_COMPLETED_WARM_ENERGY_EVIDENCE_WITH_OPEN_RUNTIME_FAILURE',
        actual_head=scope['actual_head'],scope=scope,
        actual_retained_members_read={k:len(a.read_rows) for k,a in archives.items()},
        local_residues='QUALIFIED_COMPLETED_SELECTED_WARM_N2_N4_COMPONENTS',
        full_energy='QUALIFIED_COMPLETED_SELECTED_WARM_SURFACE_SOIL_GAS_EXTERIOR_ONLY',
        internal_rollback='QUALIFIED_OWN_NATIVE_REJECTED_STALE_RETRY_AND_PROCESS_COLD_ONLY',
        bounded_completed_component_energy_qualified=True,old_zero_surface_preserved=True,
        selected_full_address_diagnostic_completed_without_reported_error=True,
        address_diagnostic_actual_N4_cases=6,address_diagnostic_full_native_pairs_exact_original_Linux_O2=12,
        universal_undefined_behavior_sanitizer_coverage=False,
        original_native_run=48815393844,original_native_conclusion='failure',
        original_failed_job=150089592270,original_failure_cause='UNRESOLVED_NOT_REPRODUCED',
        runtime_robustness_qualified=False,canonical_admitted=False,general_release_ready=False,
        original_B1_heat_defect_established=False,whole_SWAP_energy_qualified=False,
        universal_private_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
        old_closed_owners_executed=False,old_owner_HEAD_projected=False,
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n')
    print(result['status']);return result

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    verify(parser.parse_args().output)
