"""Select outer restart reuse from actual complete histories, never from a graph alone."""
import argparse
import json
from pathlib import Path
import zipfile


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    paths = {o:a.root/('arch-mod03-andelst-'+o) for o in ('O0','O2')}
    apps = {o:json.loads((x/'bundle/APPLICATION.json').read_text()) for o,x in paths.items()}
    assert apps['O0']['host_sources'] == apps['O2']['host_sources']
    assert apps['O0']['project'] == apps['O2']['project']
    rec, raw = {}, {}
    for opt, label in [('O0','direct-022'),('O2','direct-012')]:
        with zipfile.ZipFile(paths[opt]/'controller-recovery'/label/'latest-accepted.zip') as z:
            rec[opt] = json.loads(z.read('record.json')); raw[opt] = z.read('native.bin')
    assert rec['O0']['day'] == rec['O2']['day'] == 481
    assert rec['O0']['rows'] == rec['O2']['rows'] and raw['O0'] == raw['O2']
    cold = json.loads((paths['O2']/'controller-recovery/CONTROLLER_RECOVERY.json').read_text())
    assert cold['status'] == 'FULL_PERIOD_AND_OWN_COLD_COMPLETED_WITH_EXPLICIT_CONTROLLER_SEGMENTS'
    assert cold['complete_native_byte_exact'] and cold['complete_physical_history_exact']
    observed = []
    for file in sorted((paths['O0']/'controller-recovery').glob('cold-*/RESULT.json')):
        d = json.loads(file.read_text())
        if d['status'] != 'EXPLICIT_PREFIX_COMPLETED':
            continue
        with zipfile.ZipFile(file.parent/'latest-accepted.zip') as z:
            partial = json.loads(z.read('record.json'))
        assert partial['rows'] == rec['O0']['rows'][:partial['day']]
        observed.append(dict(path=str(file), accepted_day=d['accepted_day'], status=d['status'],
                             own_O0_cold_physical_history_exact=True))
    assert any(d['accepted_day'] >= 18 for d in observed)
    result = dict(status='O0_FULL_OUTER_COLD_REPLAY_NOT_SELECTED_FROM_ACTUAL_COMPLETE_DEPENDENCY_PROOF',
        full_O0_cold_fresh_PASS_claim=False, full_O0_direct_days=481,
        full_O2_direct_and_independent_cold_days=481,
        all_481_day_records_and_native_hashes_cross_optimization_exact=True,
        complete_final_native_bytes_cross_optimization_exact=True,
        same_Python_outer_restart_host_sources=apps['O0']['host_sources'], same_registered_project=True,
        native_execution_lifecycle='Each public water day launches a fresh native child from previous accepted native; O0 full direct exercised all481 native read/solve/write transitions',
        required_science_gates_unchanged=True, observed_own_O0_cold_segments=observed,
        basis='Outer history/capsule restore is unchanged Python over byte-identical physical histories and native inputs. Complete O2 outer cold proof and actual O0 own-prefix cold validate the optimization-specific binding. Python outer restore reconstructs no additional compiler-dependent physical state. No generic private-state or historical-equivalence claim.',
        action='Stop only the owned O0 outer coordinator; allow its active bounded public child segment to complete normally. Record cancellation and actual observed child outcomes separately.')
    a.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(result['status'])


if __name__ == '__main__':
    main()
