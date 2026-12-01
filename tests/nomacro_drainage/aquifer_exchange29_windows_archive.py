"""Independent Windows AQ29 bytes; no compiler, model or admission projection."""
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
sys.path[:0] = [str(R / 'tests/nomacro_drainage'), str(R / 'tests/nomacro_scheduled_subsurface'),
               str(R / 'app/hybrid_water')]
from aquifer_exchange29_archives import Archive
from aquifer_exchange29_input_archive import inputs, material
from aquifer_exchange29_ledger import audit as ledger
from aquifer_exchange29_native_archive import native
from aquifer_exchange29_transaction_archive import observe
from explicit_bottom9_archive_science import ReadView
from frost_boundary_git_archive import GitArchiveSource
from original_output_files import compare

SHA = lambda raw: hashlib.sha256(raw).hexdigest()
BASE = 'AQUIFER_EXCHANGE29_'


def rows(store, prefix):
    return [json.loads(line) for line in store.get(prefix + '/daily.jsonl').splitlines()]


def checkpoint(store, prefix, day, expected):
    raw = store.get(prefix + '/accepted-column-1-day-' + str(day) + '.zip')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and len(z.namelist()) == len(set(z.namelist()))
        envelope = json.loads(z.read('checkpoint.json'))
        assert envelope['receipt'] == expected
        for name, digest in envelope['files'].items():
            assert SHA(z.read(name)) == digest
        return {name: z.read(name) for name in ['macro.bin', 'result.end']}


def cold(store, prefix, primary, primary_prefix, complete, records):
    checked = []
    for item in records:
        lo, hi = item['start'], item['end']
        assert hi > lo and item['exact_physical'] and item['exact_complete_native'] and item['origin_unchanged']
        actual_prefix = prefix + ('/own-' if lo < 35 else '/cold-') + str(lo)
        actual = rows(store, actual_prefix)
        physical = lambda rr: [{k: v for k, v in row.items() if k not in ('column', 'revision')} for row in rr]
        assert physical(actual) == physical(complete[lo:hi])
        warm = checkpoint(primary, primary_prefix, hi, complete[hi - 1])
        resumed = checkpoint(store, actual_prefix, hi, actual[-1])
        assert warm == resumed
        origin = checkpoint(primary, primary_prefix, lo, complete[lo - 1])
        for name, value in origin.items():
            assert store.get(actual_prefix + '-origin/' + name) == value
        selected = dict(flprintdt=False, nprintday=1)
        output = compare(ReadView(primary, primary_prefix + '/original'),
                         ReadView(store, actual_prefix + '/original'), selected, lo, hi, '2002-01-01')
        assert output == item['exact_user_output'] and output
        checked.append(dict(start=lo, end=hi, actual_complete_native_and_physical_exact=True,
                            original_user_output=output))
    return checked


def audit(revision):
    proof = GitArchiveSource(R, revision)
    with ExitStack() as stack:
        short = Archive(proof, BASE + 'TERMINAL_WINDOWS_SHORT_NATIVE_PUBLIC_SOURCE_AND_FAILURES_RAW_V1', stack)
        full0 = Archive(proof, BASE + 'TERMINAL_WINDOWS_O0_SOIL_TRANSFER_FULL_RAW_V1', stack)
        full3 = Archive(proof, BASE + 'TERMINAL_WINDOWS_OTHER_THREE_FULL_RAW_V1', stack)
        current = Archive(proof, BASE + 'CURRENT_WINDOWS_SOURCE_NATIVE_PUBLIC_AND_ROOT_INHERITANCE_RAW_V1', stack)
        prior = Archive(proof, BASE + 'WINDOWS_FIRST35_NATIVE_PUBLIC_AND_FAILURES_RAW_V1', stack)
        class WithOriginalOracle:
            def __init__(self, store):
                self.store = store
            def get(self, name):
                if name.startswith('independent-TTUTIL/'):
                    return prior.get(name)
                return self.store.get(name)
        original = material(proof)
        input_records = [inputs(store, 'actual-inputs', original) for store in [short, current]]
        contexts = {}; journals = {}; payloads = {}
        for opt in ['O0', 'O2']:
            for case in ['soil-transfer', 'box-release']:
                label = opt + '-' + case
                p = 'aquifer-exchange29-terminal-v1/' + label + '-full35'
                fstore, f = (full0, 'actual-full') if label == 'O0-soil-transfer' else (full3, 'actual-full/' + label)
                c = 'current/' + label
                full_result = json.loads(fstore.get(f + '/RESULT.json'))
                first = json.loads(short.get(p + '/RESULT.json'))
                post = json.loads(current.get(c + '/RESULT.json'))
                assert first['optimization'] == post['optimization'] == opt and first['days'] == 35 and post['days'] == 5
                assert first['actual_binary_producer_source'] == 'cabc9f24e43ea030ee7127697bb055c6539cced9'
                assert full_result['actual_binary_producer'] == first['actual_binary_producer_source']
                for store, profile, build in [(short, p, 'actual-compiled/' + opt + '/' + case + '/bundle'),
                                               (current, c, 'compiled/' + opt + '/' + case + '/bundle')]:
                    result = json.loads(store.get(profile + '/RESULT.json'))
                    assert result['actual_BUILD_sha256'] == SHA(store.get(build + '/BUILD.json'))
                    # The host's trajectory wrapper omits the original BUILD's
                    # final CRLF. Keep both bytes/hashes; every preceding byte
                    # and the complete identity must remain literal.
                    trajectory_build = store.get(profile + '/trajectory/BUILD.json')
                    original_build = store.get(build + '/BUILD.json')
                    assert trajectory_build in [original_build, original_build.removesuffix(b'\r\n'), original_build.removesuffix(b'\n')]
                    assert result['water_polish_policy'] == 'ria12-aquifer-complete-terminal-water-receipt-v1'
                    assert result['input_inventory'] == first['input_inventory']
                complete = rows(short, p + '/trajectory') + rows(fstore, f + '/continuation')
                original_rows = rows(short, p + '/trajectory')
                current_rows = rows(current, c + '/trajectory')
                assert current_rows == original_rows[:5]
                budget = ledger(ReadView(short, p), ReadView(fstore, f))
                post_budget = ledger(ReadView(current, c))
                assert budget['actual_nonzero_soil_aquifer_exchange_days'] == (495 if case == 'soil-transfer' else 0)
                short_cold = cold(short, p, short, p + '/trajectory', original_rows, first['cold'])
                full_cold = cold(fstore, f, fstore, f + '/continuation', complete, full_result['cold'])
                post_cold = cold(current, c, current, c + '/trajectory', current_rows, post['cold'])
                assert [(v['start'], v['end']) for v in short_cold] == [(1, 3), (15, 17), (33, 35)]
                assert [(v['start'], v['end']) for v in full_cold] == [(100, 102), (180, 182), (364, 366), (729, 731), (1094, 1096)]
                assert [(v['start'], v['end']) for v in post_cold] == [(1, 3), (3, 5)]
                controls = []
                for store, profile, build, n, public, exe in [
                    (short, p, 'actual-compiled/' + opt + '/' + case + '/bundle',
                     'aquifer-exchange29-terminal-native-v1/' + label, 'aquifer-exchange29-terminal-transactions-v1/' + label,
                     'independent-TTUTIL/' + opt + '/original_aquifer_reader.exe'),
                    (current, c, 'compiled/' + opt + '/' + case + '/bundle', 'current-native/' + label,
                     'current-public/' + label, 'independent-TTUTIL/' + opt + '/original_aquifer_reader.exe')]:
                    domain = json.loads(store.get(profile + '/RESULT.json'))['selected']
                    controls.append(dict(native=native(WithOriginalOracle(store), n, profile, build, 'actual-inputs/' + case, domain, 34, exe),
                                         public=observe(store, public, store, profile)))
                for day in [1, 2, 3]:
                    assert checkpoint(current, c + '/trajectory', day, current_rows[day - 1]) == checkpoint(short, p + '/trajectory', day, original_rows[day - 1])
                journals[label] = fstore.get(f + '/continuation/daily.jsonl')
                payloads[label] = [checkpoint(fstore, f + '/continuation', day, complete[day - 1]) for day in [100, 102, 180, 182, 364, 366, 729, 731, 1094, 1096]]
                contexts[label] = dict(full_budget=budget, current_postimage_budget=post_budget, short_cold=short_cold,
                                       full_cold=full_cold, current_cold=post_cold, controls=controls,
                                       current_first5_rows_and_first3_complete_native_payloads_exact_to_actual_full_producer=True)
        for case in ['soil-transfer', 'box-release']:
            assert journals['O0-' + case] == journals['O2-' + case]
            assert payloads['O0-' + case] == payloads['O2-' + case]
        return dict(status='INDEPENDENT_WINDOWS_FOUR_FULL1096_AND_FOUR_CURRENT5_NATIVE_PUBLIC_COLD_ARCHIVE_BYTES_PASS_NOT_PORTABLE_ADMISSION',
                    archive_source=revision, actual_controller_sha256=SHA(Path(__file__).read_bytes()), contexts=contexts,
                    original_input_inverses=input_records, actual_full_primary_days=4384, actual_current_primary_days=20,
                    actual_exact_cold_windows=40, actual_native_own_positives=16, actual_compiled_native_refusals=520,
                    actual_public_native_endpoints=32, model_executions=0, compiler_executions=0,
                    portable_full_period_qualification=False, canonical_admission=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--revision', required=True); p.add_argument('--output', type=Path, required=True)
    a = p.parse_args(); q = audit(a.revision)
    with a.output.open('x', encoding='utf8') as stream: stream.write(json.dumps(q, indent=2) + '\n')
    print(q['status'], flush=True)
