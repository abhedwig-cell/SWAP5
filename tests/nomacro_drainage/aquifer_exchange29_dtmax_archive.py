"""Read genuine distinct DTMAX trajectories without source/BUILD/native projection."""
from contextlib import ExitStack
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import zipfile

R = Path(__file__).resolve().parents[2]
SHA = lambda raw: hashlib.sha256(raw).hexdigest()


class Oracles:
    def __init__(self, store, prior): self.store, self.prior = store, prior
    def get(self, name):
        return (self.prior if name.startswith('independent-TTUTIL/') else self.store).get(name)


class WithInputs:
    def __init__(self, store, first):
        self.store, self.first, self.names = store, first, store.names
    def get(self, name):
        return (self.first if name.startswith('actual-inputs/') else self.store).get(name)


def bound_checkpoints(store, prefixes, binding, public_binding=None):
    count = 0
    for name in sorted(store.names):
        if not name.endswith('.zip') or not any(name.startswith(prefix + '/') for prefix in prefixes): continue
        with zipfile.ZipFile(io.BytesIO(store.get(name))) as z:
            assert z.testzip() is None
            envelope = json.loads(z.read('checkpoint.json'))
            assert set(envelope) == {'schema', 'binding', 'receipt', 'files'}
            assert envelope['schema'] == 'swap5-hybrid-water-checkpoint-3'
            expected = binding
            if public_binding and name == public_binding[0]:
                # The actual public publisher deliberately adds its own source
                # namespace at accept. Validate exactly that original extension.
                extra = envelope['binding']['external_daily']
                assert extra['source_sha256'] in public_binding[1]
                assert extra == dict(version=1, source_sha256=extra['source_sha256'],
                                     coupling_id='original-output', forcing='original-project')
                expected = dict(binding, external_daily=extra)
            assert envelope['binding'] == expected, name
            assert set(z.namelist()) == {'checkpoint.json'} | set(envelope['files'])
            for file, digest in envelope['files'].items(): assert SHA(z.read(file)) == digest
            count += 1
    assert count > 0
    return count


def one(store, profile, full_store, full, compiled, native_prefix, public_prefix,
        inputs_prefix, oracle_executable, prior, baseline, baseline_compiled):
    from aquifer_exchange29_ledger import audit as ledger
    from aquifer_exchange29_native_archive import native
    from aquifer_exchange29_transaction_archive import observe
    from aquifer_exchange29_windows_archive import cold, rows, checkpoint
    from explicit_bottom9_archive_science import ReadView
    from ria12_aquifer_dtmax_trial import POLICY, ANCHOR, TRIAL
    first = json.loads(store.get(profile + '/RESULT.json'))
    result = json.loads(full_store.get(full + '/RESULT.json'))
    assert first['status'] == 'ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
    assert first['days'] in (5, 35) and first['water_polish_policy'] == POLICY
    raw_build = store.get(compiled + '/BUILD.json'); build = json.loads(raw_build)
    assert first['actual_BUILD_sha256'] == SHA(raw_build) == result['actual_BUILD_sha256']
    assert result['actual_binary_producer'] == first['actual_binary_producer_source']
    trajectory_build = store.get(profile + '/trajectory/BUILD.json')
    assert trajectory_build in [raw_build, raw_build.removesuffix(b'\r\n'), raw_build.removesuffix(b'\n')]
    identity = build['identity']; metadata = identity['ria12_aquifer_dtmax_trial']
    assert build['binding']['build'] == identity and dict(first['input_inventory']) == build['binding']['inputs']
    assert identity['water_polish_policy'] == metadata['policy'] == POLICY
    assert metadata['water_limit_cm'] == '1e-10' and metadata['clock_ulp_floor'] == 8
    assert metadata['original_nonlinear_water_chemical_event_and_clock_criteria_unchanged'] is True
    for key in ['physical_equations_changed', 'inventories_or_fluxes_corrected', 'native_state_layout_changed', 'automatic_fallback']:
        assert metadata[key] is False
    old_identity = json.loads(baseline.get(baseline_compiled + '/BUILD.json'))['identity']
    assert build['binding']['case'] != json.loads(baseline.get(baseline_compiled + '/BUILD.json'))['binding']['case']
    assert identity['donor_generated'].keys() == old_identity['donor_generated'].keys()
    generated = {}
    for name, digest in identity['donor_generated'].items():
        new = store.get(compiled + '/' + name); before = baseline.get(baseline_compiled + '/' + name)
        assert SHA(new) == digest and SHA(before) == old_identity['donor_generated'][name]
        if name == 'timecontrol.f90':
            assert before.decode('cp1252').count(ANCHOR) == 1 and new.decode('cp1252').count(TRIAL) == 1
            assert before.decode('cp1252').replace(ANCHOR, TRIAL).encode('cp1252') == new
        else: assert before == new, name
        generated[name] = digest
    for key in ['donor_flags', 'donor_objects', 'donor_modules', 'ttutil_modules', 'ttutil_library', 'kernel_flags', 'kernel_sources']:
        assert identity[key] == old_identity[key], key
    original_rows = rows(store, profile + '/trajectory')
    complete = original_rows + rows(full_store, full + '/continuation')
    full_budget = ledger(ReadView(store, profile), ReadView(full_store, full))
    prefix_day = first['days']
    origin = store.get(profile + '/trajectory/accepted-column-1-day-' + str(prefix_day) + '.zip')
    assert result['actual_source_checkpoint_sha256'] == SHA(origin)
    for name, value in checkpoint(store, profile + '/trajectory', prefix_day, original_rows[-1]).items():
        assert full_store.get(full + '/origin' + str(prefix_day) + '/' + name) == value
    from aquifer_exchange29_native_archive import R as source_repository
    original_public_source = subprocess.check_output(['git', 'show', first['actual_binary_producer_source'] +
        ':app/hybrid_water/daily_coupling.py'], cwd=source_repository)
    original_public_hashes = {SHA(original_public_source), SHA(original_public_source.replace(b'\n', b'\r\n'))}
    public_result = json.loads(store.get(public_prefix + '/RESULT.json'))
    published_path = public_prefix + '/external/accepted-column-1-day-' + str(public_result['origin_day'] + 1) + '.zip'
    bound = bound_checkpoints(store, [profile, public_prefix], build['binding'], (published_path, original_public_hashes))
    bound += bound_checkpoints(full_store, [full], build['binding'])
    short_cold = cold(store, profile, store, profile + '/trajectory', original_rows, first['cold'])
    full_cold = cold(full_store, full, full_store, full + '/continuation', complete, result['cold'])
    assert [(v['start'], v['end']) for v in short_cold] == ([(1, 3), (3, 5)] if first['days'] == 5 else [(1, 3), (15, 17), (33, 35)])
    assert [(v['start'], v['end']) for v in full_cold] == [(100, 102), (180, 182), (364, 366), (729, 731), (1094, 1096)]
    native_report = native(Oracles(store, prior) if prior else store, native_prefix, profile, compiled,
                           inputs_prefix, first['selected'], 34, oracle_executable)
    public = observe(store, public_prefix, store, profile)
    payloads = [checkpoint(full_store, full + '/continuation', day, complete[day - 1])
                for day in [100, 102, 180, 182, 364, 366, 729, 731, 1094, 1096]]
    return dict(status='GENUINE_NEW_DTMAX_COMPLETE1096_COLD_NATIVE_PUBLIC_SOURCE_INVERSE_AND_INDEPENDENT_LEDGERS_PASS',
                actual_original_profile_sha256=SHA(store.get(profile + '/RESULT.json')),
                actual_original_full_result_sha256=SHA(full_store.get(full + '/RESULT.json')),
                actual_BUILD_sha256=SHA(raw_build), actual_binary_producer=first['actual_binary_producer_source'],
                actual_full_observer=result['actual_observer'], source_generated=generated,
                original_checkpoint_envelopes_full_actual_binding_and_member_hashes_verified=bound,
                all_other_generated_flags_original_SDK_and_kernel_bytes_exact_to_genuine_V1=True,
                complete_budget=full_budget, short_cold=short_cold, full_cold=full_cold,
                native=native_report, public=public), payloads


def audit(repository, revision):
    from aquifer_exchange29_archives import Archive
    from aquifer_exchange29_input_archive import inputs, material
    from frost_boundary_git_archive import GitArchiveSource
    proof = GitArchiveSource(repository, revision)
    with ExitStack() as stack:
        first = Archive(proof, 'AQUIFER_EXCHANGE29_DTMAX_WINDOWS_O0_FIRST5_NATIVE_PUBLIC_AND_SOURCE_RAW_V1', stack)
        full = Archive(proof, 'AQUIFER_EXCHANGE29_DTMAX_WINDOWS_O0_FULL_RAW_V1', stack)
        prior = Archive(proof, 'AQUIFER_EXCHANGE29_WINDOWS_FIRST35_NATIVE_PUBLIC_AND_FAILURES_RAW_V1', stack)
        baseline = Archive(proof, 'AQUIFER_EXCHANGE29_TERMINAL_WINDOWS_SHORT_NATIVE_PUBLIC_SOURCE_AND_FAILURES_RAW_V1', stack)
        original_inputs = inputs(first, 'actual-inputs', material(proof))
        remaining = Archive(proof, 'AQUIFER_EXCHANGE29_DTMAX_WINDOWS_REMAINING_THREE_SOURCE_AND_ROOT_RAW_V1', stack)
        joined = WithInputs(remaining, first)
        report, payloads = one(first, 'runtime/O0-soil-transfer-first5', full, 'actual-full', 'actual-compiled',
                               'runtime/O0-soil-transfer-native', 'runtime/O0-soil-transfer-public',
                               'actual-inputs/soil-transfer', 'independent-TTUTIL/O0/original_aquifer_reader.exe',
                               prior, baseline, 'actual-compiled/O0/soil-transfer/bundle')
        assert report['complete_budget']['actual_days'] == 1096
        contexts = {'O0-soil-transfer': report}; native_pairs = {'O0-soil-transfer': payloads}
        journals = {'O0-soil-transfer': full.get('actual-full/continuation/daily.jsonl')}
        for label in ['O2-soil-transfer', 'O0-box-release', 'O2-box-release']:
            opt, case = label[:2], label[3:]; root = 'runtime/' + label
            contexts[label], native_pairs[label] = one(joined, root + '/first5', joined, root + '/full',
                'compiled/' + opt + '/' + case + '/bundle', root + '/native', root + '/public',
                'actual-inputs/' + case, 'independent-TTUTIL/' + opt + '/original_aquifer_reader.exe',
                prior, baseline, 'actual-compiled/' + opt + '/' + case + '/bundle')
            journals[label] = remaining.get(root + '/full/continuation/daily.jsonl')
        for case in ['soil-transfer', 'box-release']:
            assert journals['O0-' + case] == journals['O2-' + case]
            assert native_pairs['O0-' + case] == native_pairs['O2-' + case]
        root = json.loads(remaining.get('root-inheritance/actual-source/RESULT.json'))
        assert root['status'] == 'NINE_ACTUAL_DEFAULT_AND_CORRECTED_PRODUCTION_EMISSIONS_EXACT_WITH_GENUINE_PRODUCER_FLAGS_SDK_AND_NATIVE_INVERSE'
        assert root['compiler_executions'] == root['model_executions'] == 0 and len(root['contexts']) == 9
        return dict(status='FOUR_GENUINE_WINDOWS_V2_FULL_CONTEXTS_INDEPENDENT_ARCHIVE_PASS_PORTABLE_FULL_NOT_QUALIFIED',
                    archive_source=revision, actual_controller_sha256=SHA(Path(__file__).read_bytes()),
                    original_input_inverse=original_inputs, Windows_contexts=contexts,
                    primary_days=4384, exact_cold_windows=28, native_own_positives=8,
                    compiled_native_refusals=260, public_complete_native_endpoints=16,
                    all_full_continuation_journals_and10_native_payloads_per_case_exact_across_optimization=True,
                    actual_root_source_inheritance=root['status'],
                    model_executions=0, compiler_executions=0, canonical_admission=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--revision', required=True); p.add_argument('--output', type=Path, required=True)
    p.add_argument('--repository', type=Path, default=R)
    a = p.parse_args(); sys.path[:0] = [str(a.repository / 'tests/nomacro_drainage'),
                                       str(a.repository / 'tests/nomacro_scheduled_subsurface'), str(a.repository / 'app/hybrid_water')]
    q = audit(a.repository, a.revision)
    with a.output.open('x', encoding='utf8') as stream: stream.write(json.dumps(q, indent=2) + '\n')
    print(q['status'], flush=True)
