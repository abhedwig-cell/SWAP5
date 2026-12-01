"""Independent accepted prefixes retain their original full-period failure roles."""
from contextlib import ExitStack
from decimal import Decimal, localcontext
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import zipfile

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'tests/nomacro_drainage'), str(R / 'tests/nomacro_scheduled_subsurface'), str(R / 'app/hybrid_water')]
from aquifer_exchange29_archives import Archive
from aquifer_exchange29_input_archive import inputs, material
from aquifer_exchange29_native_archive import native
from aquifer_exchange29_transaction_archive import observe
from aquifer_exchange29_windows_archive import cold, checkpoint
from aquifer_exchange29_ledger import audit as short_ledger
from explicit_bottom9_archive_science import ReadView
from frost_boundary_git_archive import GitArchiveSource
SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def source(store, producer, workflow):
    git = lambda *v: subprocess.check_output(['git', *v], cwd=R)
    expected = {line.split('\t', 1)[1]: line.split('\t', 1)[0].split()[2]
                for line in git('ls-tree', '-r', producer).decode().splitlines()}
    def member(name, raw, item):
        assert len(raw) == item['bytes'] and SHA(raw) == item['sha256']
        blob = lambda value: hashlib.sha1(b'blob ' + str(len(value)).encode() + b'\0' + value).hexdigest()
        assert item['git_blob'] == expected[name]
        assert expected[name] in [blob(raw), blob(raw.replace(b'\r\n', b'\n'))]
    q = json.loads(store.get('source/RESULT.json')); raw = store.get('source/actual-producer-source.zip')
    assert q['producer_head'] == producer and len(raw) == q['bytes'] and SHA(raw) == q['sha256']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        absent = {name for name, item in q['members'].items() if item.get('checkout') == 'ABSENT'}
        assert all(name.startswith('reference/swap-4.3.1/') for name in absent)
        assert set(z.namelist()) == set(q['members']) - absent
        for name, item in q['members'].items():
            if name in absent: assert item == dict(git_blob=expected[name], checkout='ABSENT')
            else: member(name, z.read(name), item)
    controller = json.loads(store.get('controller-source.json')); raw = store.get('controller-source.tar')
    assert controller['producer_head'] == producer and len(raw) == controller['bytes'] and SHA(raw) == controller['sha256']
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        assert len(tar.getmembers()) == len(controller['members'])
        assert {item.name for item in tar.getmembers()} == set(controller['members'])
        for name, item in controller['members'].items(): member(name, tar.extractfile(name).read(), item)
    assert store.get('actual-workflow.yml') == git('show', producer + ':' + workflow)
    return dict(actual_producer=producer, all_captured_raw_source_and_controller_members_match_original_Git_blobs=True,
                source_capsule_sha256=q['sha256'], controller_capsule_sha256=controller['sha256'])


def prefix_budgets(rows):
    assert len(rows) == 1053
    maxima = {k: Decimal(0) for k in ['water', 'soil', 'aquifer', 'exchange', 'compound', 'capacity', 'cumulative_compound']}
    with localcontext() as precision:
        precision.prec = 80; total = Decimal(0); previous = None
        initial = rows[0]['solute_start_mg_cm2'] + rows[0]['aquifer_start_mg_cm2']
        for day, row in enumerate(rows, 1):
            assert row['day'] == day and row['committed'] is True
            old, new, flow = row['stock_start_cm'], row['stock_end_cm'], row['external_flux_cm']
            assert len(old) == len(new) == 6 and len(flow) == 16
            soil0, soil1, aq0, aq1 = (row[k] for k in ['solute_start_mg_cm2', 'solute_end_mg_cm2', 'aquifer_start_mg_cm2', 'aquifer_end_mg_cm2'])
            ledger, aquifer, state = row['solute_ledger_mg_cm2'], row['aquifer_ledger_mg_cm2'], row['aquifer_state']
            assert len(ledger) == 9 and len(aquifer) == 3 and len(state) == 7
            assert ledger[0] == soil1 and state[2] == aq1 and aq0 >= 0 and aq1 >= 0 and state[1] > 0
            rain, irrigation, bottom, transfer, decay, root = ledger[2:8]
            incoming, surface, aq_decay = aquifer
            external = rain + irrigation + bottom - decay - root - surface - aq_decay; total += external
            errors = dict(water=sum(old)-sum(new)+sum(flow[:7])-sum(flow[7:]),
                soil=soil1-soil0-rain-irrigation-bottom+transfer+decay+root,
                aquifer=aq1-aq0-incoming+surface+aq_decay, exchange=incoming-transfer,
                compound=soil1+aq1-soil0-aq0-external, capacity=state[0]*state[1]-aq1,
                cumulative_compound=soil1+aq1-initial-total)
            for key, value in errors.items():
                assert value.is_finite() and abs(value) <= Decimal('1e-10'), (day, key, str(value))
                maxima[key] = max(maxima[key], abs(value))
            assert abs(row['independent_residual_cm']) <= Decimal('1e-10') and abs(row['kernel_residual_cm']) <= Decimal('1e-10')
            if previous:
                assert previous['stock_end_cm'] == old and previous['solute_end_mg_cm2'] == soil0 and previous['aquifer_end_mg_cm2'] == aq0
            previous = row
    return dict(status='ONLY_ORIGINAL_ACCEPTED1053_DAY_PREFIX_BUDGETS_PASS_FULL1096_REMAINS_FAILED',
                accepted_days=1053, original_full_period_qualified=False, unchanged_limit='1e-10',
                cumulative_water_limit_invented=False, max_abs={k: str(v) for k, v in maxima.items()})


def audit(revision):
    proof = GitArchiveSource(R, revision); reports = {}
    with ExitStack() as stack:
        original_inputs = material(proof)
        for variant, producer, workflow, case in [('V1', '178c3e8321490800961830ea38704841703ff936', '.github/workflows/nomacro-aquifer-exchange29-ubuntu.yml', 'soil-transfer'),
                                             ('V2', '3d53c67398d6ec1491a8909f918f1bebba5651ce', '.github/workflows/nomacro-aquifer-exchange29-dtmax.yml', 'soil-transfer'),
                                             ('V1-box', '9b64cc8f49f34f8ab93c544a568892e53ae91f8f', '.github/workflows/nomacro-aquifer-exchange29-box-release.yml', 'box-release'),
                                             ('V3', 'efe54107a920d83d94690126c2853491b07d0a43', '.github/workflows/nomacro-aquifer-exchange29-bracket.yml', 'soil-transfer')]:
            for opt in (['O0'] if variant == 'V3' else ['O0', 'O2']):
                stem = 'AQUIFER_EXCHANGE29_' + ('DTMAX_' if variant == 'V2' else '') + 'FIRST_UBUNTU_' + opt + '_ORIGINAL_V1'
                if variant == 'V1-box': stem = 'AQUIFER_EXCHANGE29_ORIGINAL_BOX_UBUNTU_' + opt + '_V1'
                if variant == 'V3': stem = 'AQUIFER_EXCHANGE29_BRACKET_FIRST_UBUNTU_O0_ORIGINAL_V1'
                store = Archive(proof, stem, stack)
                if variant in ['V1-box', 'V3']:
                    original_oracle = Archive(proof, 'AQUIFER_EXCHANGE29_DTMAX_FIRST_UBUNTU_' + opt + '_ORIGINAL_V1', stack)
                    restored = json.loads(store.get('original-aquifer-reuse/RESULT.json'))
                    assert restored['status'] == 'EXACT_ORIGINAL_TTUTIL_READER_RESTORED_AT_UNCHANGED_PATH_WITH_ORIGINAL_SOURCE_COMPILER_SDK_IDENTITY'
                    assert restored['original_source_path_or_record_fields_rewritten'] is False
                    assert restored['compiler_executions'] == restored['model_executions'] == 0
                    assert restored['actual_original_archive_sha256'] == original_oracle.record['sha256']
                    assert restored['actual_original_record_sha256'] == SHA(original_oracle.get('runtime/original-aquifer-reader/RESULT.json'))
                    for name, record in restored['copied'].items():
                        raw = original_oracle.get(name)
                        assert len(raw) == record['bytes'] and SHA(raw) == record['sha256']
                        assert record['path'] == '/home/runner/work/_temp/exchange29-dtmax/' + name
                    class OriginalReaderDependency:
                        def __init__(self, base, original): self.base, self.original, self.names = base, original, base.names
                        def get(self, name):
                            return (self.original if name.startswith(('compiled/original-aquifer-reader/', 'runtime/original-aquifer-reader/')) else self.base).get(name)
                    store = OriginalReaderDependency(store, original_oracle)
                profile = 'runtime/' + case + '-first35'; full = 'runtime/' + case + '-full'
                first = json.loads(store.get(profile + '/RESULT.json')); failed = json.loads(store.get(full + '/RESULT.json'))
                assert first['actual_source'] == first['actual_binary_producer_source'] == producer and first['days'] == 35
                expected_policy = ('ria12-aquifer-complete-water-rejected-bracket-trial-v3' if variant == 'V3' else
                    ('ria12-aquifer-complete-terminal-configured-dtmax-trial-v2' if variant == 'V2' else 'ria12-aquifer-complete-terminal-water-receipt-v1'))
                assert first['water_polish_policy'] == expected_policy
                if variant == 'V3':
                    component = json.loads(store.get('component-observations/RESULT.json'))
                    assert component['physical_model_days'] == 0 and component['compiler_executions'] == 1
                    assert component['numerical_component_executions'] == 2 and component['active_native_transient_state_refused'] is True
                assert failed['status'] == 'FAILED_ACTUAL_FULL_CONTINUATION_NOT_QUALIFIED'
                assert failed['failure_phase'] == 'PRIMARY_CONTINUATION' and 'Missing' in failed['error'] and 'HYBRID_DAY_RETURN' in failed['error']
                assert failed['actual_preserved_continuation_rows'] == 1018 and failed['actual_binary_producer'] == producer
                assert failed['actual_original_profile_sha256'] == SHA(store.get(profile + '/RESULT.json'))
                prefix = store.get(profile + '/trajectory/daily.jsonl'); continuation = store.get(full + '/continuation/daily.jsonl')
                assert SHA(prefix) == failed['original_prefix_journal_sha256'] and SHA(continuation) == failed['actual_continuation_journal_sha256']
                data = [json.loads(line, parse_float=Decimal) for line in prefix.splitlines() + continuation.splitlines()]
                budget = prefix_budgets(data)
                plain = [json.loads(line) for line in prefix.splitlines()]
                assert len(plain) == 35
                assert b'Implicit original retry reached clock resolution' in store.get(full + '/continuation/original/donor.stderr')
                assert b'HYBRID_DAY_RETURN 1053' in store.get(full + '/continuation/original/donor.stdout')
                assert b'HYBRID_DAY_RETURN 1054' not in store.get(full + '/continuation/original/donor.stdout')
                assert not any(name.startswith('runtime/' + ('box-release' if case == 'soil-transfer' else 'soil-transfer') + '-') for name in store.names)
                build = 'compiled/' + case + '/bundle'; raw_build = store.get(build + '/BUILD.json'); compiled = json.loads(raw_build)
                assert SHA(raw_build) == first['actual_BUILD_sha256'] == failed['actual_BUILD_sha256']
                for name, digest in compiled['identity']['donor_generated'].items(): assert SHA(store.get(build + '/' + name)) == digest
                for key, name in [('donor', 'day_donor'), ('kernel', 'day_kernel')]: assert SHA(store.get(build + '/' + name)) == compiled['executable_sha256'][key]
                last = json.loads(continuation.splitlines()[-1]); checkpoint(store, full + '/continuation', 1053, last)
                native_report = native(store, 'runtime/' + case + '-native', profile, build, 'inputs/' + case, first['selected'], 34,
                                       'compiled/original-aquifer-reader/original_aquifer_reader')
                public = observe(store, 'runtime/' + case + '-public', store, profile)
                reports[variant + '-' + opt] = dict(source=source(store, producer, workflow),
                    original_input_inverse=inputs(store, 'inputs', original_inputs), accepted_prefix=budget,
                    passed_original35=short_ledger(ReadView(store, profile)),
                    exact_original_short_cold=cold(store, profile, store, profile + '/trajectory', plain, first['cold']),
                    native=native_report, public=public, actual_original_full_failure_sha256=SHA(store.get(full + '/RESULT.json')),
                    full_period_status_unchanged=failed['status'], original_case=case, original_TTUTIL_reader_reused_without_recompilation=(variant in ['V1-box', 'V3']))
        return dict(status='SEVEN_GENUINE_PORTABLE_FULL_CLOCK_FAILURES_AND_PASSED_SHORT_NATIVE_PUBLIC_ACCEPTED_PREFIX_ROLES_INDEPENDENTLY_VERIFIED',
                    archive_source=revision, actual_controller_sha256=SHA(Path(__file__).read_bytes()), contexts=reports,
                    full_period_passes=0, failed_full_periods=7, original_accepted_prefix_days_per_context=1053,
                    original_failure_roles_preserved=True, model_executions=0, compiler_executions=0, canonical_admission=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--revision', required=True); p.add_argument('--output', type=Path, required=True)
    a = p.parse_args(); q = audit(a.revision)
    with a.output.open('x', encoding='utf8') as stream: stream.write(json.dumps(q, indent=2) + '\n')
    print(q['status'], flush=True)
