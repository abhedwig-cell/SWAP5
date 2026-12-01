"""Read original explicit/omitted bytes without rebinding an old source validator."""
from contextlib import ExitStack
from decimal import Decimal, localcontext
import argparse
import ast
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import types
import zipfile

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'tests/nomacro_drainage'), str(R / 'tests/nomacro_scheduled_subsurface')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from calendar_evidence import differences
from calendar_publisher import publisher_equivalence

SHA = lambda raw: hashlib.sha256(raw).hexdigest()
EXPLICIT = '82640274d1'  # Resolved to a real retained commit, never assigned to HEAD.
OMITTED = '0329654101cbf4f5eb2d57aea51950cafcc5e7c8'


def git(*args): return subprocess.check_output(['git', *args], cwd=R)


def native(store, prefix, day, meta, row):
    raw = store.get(prefix + '/accepted-column-1-day-' + str(day) + '.zip')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert set(z.namelist()) == {'macro.bin', 'result.end', 'checkpoint.json'}
        q = json.loads(z.read('checkpoint.json'))
        assert q['schema'] == 'swap5-hybrid-water-checkpoint-3' and q['binding'] == meta['binding']
        assert q['receipt'] == row
        for name, digest in q['files'].items(): assert SHA(z.read(name)) == digest
        return {name: z.read(name) for name in ['macro.bin', 'result.end']}, q['binding']


def ledger(raw):
    rows = [json.loads(line) for line in raw.splitlines()]
    results = []
    with localcontext() as precision:
        precision.prec = 80
        for row in rows:
            assert row['committed'] and abs(row['kernel_residual_cm']) <= 1e-10
            stocks = lambda key: sum(map(Decimal.from_float, row[key]), Decimal(0))
            flux = list(map(Decimal.from_float, row['external_flux_cm']))
            assert len(flux) == 16
            residual = stocks('stock_start_cm') + sum(flux[:7], Decimal(0)) - sum(flux[7:], Decimal(0)) - stocks('stock_end_cm')
            assert abs(residual) <= Decimal('1e-10')
            results.append(dict(day=row['day'], exact_exported_double_water_residual_cm=str(residual), limit_cm='1e-10'))
    return rows, results


class BytesPath:
    def __init__(self, value): self.value = value
    def read_bytes(self): return self.value


def audit(revision):
    old_source = git('rev-parse', EXPLICIT).decode().strip()
    path = 'app/hybrid_water/experimental_project.py'
    old = ast.parse(git('show', old_source + ':' + path)); new = ast.parse(git('show', OMITTED + ':' + path))
    fn = next(node for node in old.body if isinstance(node, ast.FunctionDef) and node.name == 'switches')
    removed = [node for node in fn.body if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
               and isinstance(node.value.func, ast.Attribute) and node.value.func.attr == 'setdefault'
               and node.value.args and isinstance(node.value.args[0], ast.Constant) and node.value.args[0].value == 'SWPONDMX']
    assert len(removed) == 1
    fn.body.remove(removed[0])
    assert ast.dump(old, include_attributes=False) == ast.dump(new, include_attributes=False)
    assert git('diff', '--name-only', old_source, OMITTED, '--', 'app', 'src', 'tools', 'reference').decode().strip() == path
    with ExitStack() as stack:
        proof = GitArchiveSource(R, revision)
        explicit = Archive(proof, 'ORIGINAL_OPTIONAL_SELECTOR33_FIRST_WINDOWS_COLD_OBSERVER_FAILURE_RAW_V1', stack)
        omitted = Archive(proof, 'ORIGINAL_OPTIONAL_SELECTOR33_VALID_OMITTED_SWDIVIDE_WINDOWS_RAW_V1', stack)
        sources = Archive(proof, 'ORIGINAL_OPTIONAL_SELECTOR33_FOUR_VALID_SWDIVIDE_SOURCE_PAIRS_RAW_V1', stack)
        negative = Archive(proof, 'ORIGINAL_OPTIONAL_SELECTOR33_READBASE_MANDATORY_SWPONDMX_NEGATIVE_RAW_V1', stack)
        base = negative.get('actual-original-source/swap_base.f90').decode('cp1252')
        assert "call rdsinr ('swpondmx',0,1,swpondmx)" in base.lower()
        assert not re.search(r'(?i)rdsinr\s*\([^\n]*[\'\"]swdivide[\'\"]', base)
        source_q = json.loads(sources.get('observations/RESULT.json'))
        assert source_q['compiler_executions'] == source_q['model_executions'] == 0
        assert len(source_q['contexts']) == 4
        reports = []
        for opt in ['O0', 'O2']:
            old_obs = 'observations/' + opt + '/controlled-explicit-zero'
            new_obs = 'observations/' + opt + '/omitted-divide'
            old_build = 'builds/' + opt + '/controlled-explicit-zero'
            new_build = 'builds/' + opt + '/omitted-divide'
            prior = json.loads(explicit.get('observations/' + opt + '/RESULT.json'))
            assert prior['actual_source'] == old_source and prior['status'].startswith('FAILED_')
            assert prior['error'] == 'TypeError("\'NoneType\' object is not subscriptable")'
            current = json.loads(omitted.get('observations/' + opt + '/RESULT.json'))
            assert current['actual_source'] == OMITTED and current['actual_primary_days'] == 2 and current['actual_cold_windows'] == 1
            assert current['status'] == 'ACTUAL_ORIGINAL_OPTIONAL_SWDIVIDE_SINGLE_CONTEXT_TWO_DAY_NATIVE_COLD_PASS_NOT_ADMITTED'
            left = json.loads(explicit.get(old_build + '/BUILD.json')); right = json.loads(omitted.get(new_build + '/BUILD.json'))
            assert left['binding']['build'] == left['identity'] and right['binding']['build'] == right['identity']
            assert left['binding'] != right['binding'] and left['inputs'] != right['inputs']
            for producer, meta in [(old_source, left), (OMITTED, right)]:
                blob = git('show', producer + ':' + path)
                assert meta['identity']['experimental_input_adapter'] in {SHA(blob), SHA(blob.replace(b'\n', b'\r\n'))}
                assert meta['identity']['compiler_sha256'] == 'd818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
            assert differences(left['identity'], right['identity']) == ['experimental_input_adapter', 'restart_publisher.library_sha256']
            pe = types.FunctionType(publisher_equivalence.__code__, dict(publisher_equivalence.__globals__, Path=lambda value: value))
            publisher = pe(BytesPath(explicit.get(old_build + '/restart_publish.dll')), BytesPath(omitted.get(new_build + '/restart_publish.dll')))
            for store, build, meta in [(explicit, old_build, left), (omitted, new_build, right)]:
                for name, digest in meta['identity']['donor_generated'].items(): assert SHA(store.get(build + '/' + name)) == digest
                for key, name in [('donor', 'day_donor.exe'), ('kernel', 'day_kernel.exe')]:
                    assert SHA(store.get(build + '/' + name)) == meta['executable_sha256'][key]
            emission = json.loads(sources.get('emissions/hupsel/controlled-explicit-zero/RESULT.json'))
            assert emission['generated'] == left['identity']['donor_generated'] == right['identity']['donor_generated']
            for variant, meta in [('controlled-explicit-zero', left), ('omitted-divide', right)]:
                for name, digest in meta['inputs'].items(): assert SHA(sources.get('emissions/hupsel/' + variant + '/input/' + name)) == digest
            old_input = sources.get('emissions/hupsel/controlled-explicit-zero/input/swap.swp')
            new_input = sources.get('emissions/hupsel/omitted-divide/input/swap.swp')
            assert re.sub(rb'(?mi)^[ \t]*SWDIVIDE[ \t]*=[^\r\n]*(?:\r?\n|$)', b'', old_input) == new_input
            assert re.search(rb'(?mi)^\s*SWPONDMX\s*=\s*0', new_input)
            before, after = explicit.get(old_obs + '/trajectory/daily.jsonl'), omitted.get(new_obs + '/trajectory/daily.jsonl')
            assert before == after
            rows, budget = ledger(after); assert len(rows) == 2
            for store, observation, meta in [(explicit, old_obs, left), (omitted, new_obs, right)]:
                cold_rows, _ = ledger(store.get(observation + '/own1/daily.jsonl'))
                assert len(cold_rows) == 1 and cold_rows[0]['revision'] == 1 and rows[1]['revision'] == 2
                assert {k: v for k, v in cold_rows[0].items() if k != 'revision'} == {k: v for k, v in rows[1].items() if k != 'revision'}
                warm_native, _ = native(store, observation + '/trajectory', 2, meta, rows[1])
                cold_native, _ = native(store, observation + '/own1', 2, meta, cold_rows[0])
                assert warm_native == cold_native
            for day in [1, 2]:
                a, ab = native(explicit, old_obs + '/trajectory', day, left, rows[day-1])
                b, bb = native(omitted, new_obs + '/trajectory', day, right, rows[day-1])
                assert a == b and ab != bb
            failroot = 'observations/' + opt + '/omitted-both/trajectory/original/'
            assert b'HYBRID_READY' not in negative.get(failroot + 'donor.stdout')
            assert b'INTEGER variable SWPONDMX' in negative.get(failroot + 'donor.stdout')
            reports.append(dict(optimization=opt, exact_complete_journal_and_native_pairs=True,
                                distinct_actual_source_and_bindings_preserved=True, independently_recomputed_water=budget,
                                exact_original_publisher_loader_relative=publisher, invalid_SWPONDMX_omission_preserved=True))
        return dict(status='INDEPENDENT_WINDOWS_ORIGINAL_VALID_SWDIVIDE_OMISSION_SOURCE_INPUT_LEDGER_NATIVE_AND_NEGATIVE_ROLES_PASS',
                    archive_source=revision, actual_controller_sha256=SHA(Path(__file__).read_bytes()), contexts=reports,
                    original_explicit_source=old_source, actual_omitted_source=OMITTED,
                    old_source_validator_projected_or_BUILD_rebound=False, model_executions=0, compiler_executions=0,
                    canonical_admission=False, scientific_equivalence='NOT_QUALIFIED')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--revision', required=True); p.add_argument('--output', type=Path, required=True)
    a = p.parse_args(); q = audit(a.revision)
    with a.output.open('x', encoding='utf8') as stream: stream.write(json.dumps(q, indent=2) + '\n')
    print(q['status'], flush=True)
