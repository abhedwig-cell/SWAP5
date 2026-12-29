"""Small original-default input seam, with genuine own builds and native origins."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import time
import zipfile

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'tests/nomacro_drainage'), str(R / 'tests/nomacro_scheduled_subsurface'), str(R / 'app/hybrid_water')]
from explicit_bottom9_runtime import m

SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def retained_cold(build, reference, project, out):
    """Audit already executed compatibility cold worker; do not run it again."""
    m.validate_bundle(build, reference, project)
    warm, cold = out / 'trajectory', out / 'own1'
    data, resumed = m.rows(warm), m.rows(cold)
    assert len(data) == 2 and len(resumed) == 1
    m.check(data); m.check(resumed)
    assert m.physical(resumed) == m.physical(data[1:2])
    assert m.csvlines(cold / 'original/result_output.csv')[-1:] == m.csvlines(warm / 'original/result_output.csv')[3:4]
    with zipfile.ZipFile(warm / 'accepted-column-1-day-2.zip') as left, zipfile.ZipFile(cold / 'accepted-column-1-day-2.zip') as right:
        for name in ['macro.bin', 'result.end']: assert left.read(name) == right.read(name)
    return dict(start=1, end=2, exact_physical=True, exact_csv=True, exact_native=True,
                original_executed_cold_reused=True, new_model_executions=0)


def main():
    p = argparse.ArgumentParser()
    for key in ['reference-work', 'input-root', 'build-root', 'output']: p.add_argument('--' + key, type=Path, required=True)
    p.add_argument('--optimization', choices=['O0', 'O2'], required=True)
    p.add_argument('--reuse-actual-first', type=Path)
    p.add_argument('--reuse-build-root', type=Path)
    p.add_argument('--contexts', nargs='+', choices=['controlled-explicit-zero', 'omitted-divide'],
                   default=['controlled-explicit-zero', 'omitted-divide'])
    a = p.parse_args(); git = lambda *args: subprocess.check_output(['git', *args], cwd=R)
    head = git('rev-parse', 'HEAD').decode().strip()
    assert not git('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    assert a.build_root.is_dir() and not list(a.build_root.iterdir())
    assert bool(a.reuse_actual_first) == bool(a.reuse_build_root)
    assert len(a.contexts) == len(set(a.contexts))
    a.output.mkdir()
    q = dict(status='RUNNING_CONTROLLED_ORIGINAL_DEFAULT_ZERO_SEAM_NOT_FIELD_DATA_OR_ADMISSION',
             actual_source=head, optimization=a.optimization, primary_days_selected=2*len(a.contexts),
             unchanged_qualified_full_periods_repeated=0, contexts=[], canonical_admission=False)
    save = lambda: (a.output / 'RESULT.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
    save(); products = {}
    try:
        for variant in a.contexts:
            inputs = a.input_root / variant / 'input'
            project = m.e.load(inputs, original_output=False)
            selected = m.e.inspect(inputs, original_output=False)['selectors']
            assert selected['SWPONDMX'] == selected['SWDIVIDE'] == 0
            out = a.output / variant; out.mkdir()
            parent = a.reuse_build_root if a.reuse_actual_first and variant == 'controlled-explicit-zero' else a.build_root
            build = parent / variant
            cmd = [sys.executable, '-B', 'tools/solute/run_water.py', '--model', project.model,
                   '--experimental-project', str(inputs), '--experimental-time-step-policy', project.time_step_policy,
                   '--reference-work', str(a.reference_work), '--build-only', '--donor-opt', a.optimization,
                   '--kernel-opt', a.optimization, '--output', str(build)]
            started = time.perf_counter()
            producer = head
            if a.reuse_actual_first and variant == 'controlled-explicit-zero':
                prior_raw = (a.reuse_actual_first / 'RESULT.json').read_bytes(); prior = json.loads(prior_raw)
                assert prior['status'] == 'FAILED_ACTUAL_ORIGINAL_OPTIONAL_DEFAULT_SEAM_NOT_QUALIFIED'
                assert prior['optimization'] == a.optimization and prior['error'] == 'TypeError("\'NoneType\' object is not subscriptable")'
                producer = prior['actual_source']
                assert not git('diff', '--name-only', producer, head, '--', 'app', 'src', 'tools', 'reference')
                out = a.reuse_actual_first / variant
                cold = retained_cold(build, a.reference_work, project, out)
                data = m.rows(out / 'trajectory')
                trajectory = dict(status='RETAINED_ACTUAL_TWO_DAY_PASS_ORIGINAL_JOURNAL_NOT_REWRITTEN', days=2,
                                  budgets=m.check(data), actual_prior_failed_observer_sha256=SHA(prior_raw),
                                  new_model_executions=0, new_compiler_executions=0)
            else:
                with (out / 'build.stdout').open('xb') as stdout, (out / 'build.stderr').open('xb') as stderr:
                    result = subprocess.run(cmd, cwd=R, stdout=stdout, stderr=stderr, timeout=240)
                result.check_returncode()
                trajectory, data = m.trajectory(build, a.reference_work, project, out / 'trajectory', 2, {1, 2}, 120)
                cold = m.own(build, a.reference_work, project, out / 'trajectory', data, 1, 2, out / 'own1')
            meta, _ = m.validate_bundle(build, a.reference_work, project)
            item = dict(variant=variant, actual_binary_producer_source=producer, input_root=str(inputs),
                        input_inventory=m.e.inventory(inputs), actual_project_case=project.case, build_root=str(build),
                        actual_BUILD_sha256=SHA((build / 'BUILD.json').read_bytes()), build_command=cmd,
                        actual_trajectory_root=str(out / 'trajectory'), actual_cold_root=str(out / 'own1'),
                        build_mode='RETAINED_GENUINE_PRIOR_SOURCE' if producer != head else 'FRESH_OWN_SOURCE',
                        trajectory=trajectory, cold=cold, seconds=time.perf_counter() - started,
                        original_BUILD_source_or_native_envelopes_rewritten=False)
            q['contexts'].append(item); save(); products[variant] = (out, build, meta)
        if len(a.contexts) == 2:
            before, after = [products[name] for name in ['controlled-explicit-zero', 'omitted-divide']]
            assert q['contexts'][0]['actual_project_case'] != q['contexts'][1]['actual_project_case']
            assert (before[0] / 'trajectory/daily.jsonl').read_bytes() == (after[0] / 'trajectory/daily.jsonl').read_bytes()
            for key in ['donor_generated', 'donor_objects', 'donor_flags', 'kernel_flags']:
                assert before[2]['identity'][key] == after[2]['identity'][key]
            for day in [1, 2]:
                name = 'trajectory/accepted-column-1-day-' + str(day) + '.zip'
                with zipfile.ZipFile(before[0] / name) as left, zipfile.ZipFile(after[0] / name) as right:
                    assert json.loads(left.read('checkpoint.json'))['binding'] != json.loads(right.read('checkpoint.json'))['binding']
                    for member in ['macro.bin', 'result.end']: assert left.read(member) == right.read(member)
            q.update(both_complete_native_payload_pairs_exact=True, distinct_original_input_and_native_binding_preserved=True)
        q.update(status=('ACTUAL_ORIGINAL_OPTIONAL_SWDIVIDE_TWO_CONTEXT_JOURNALS_NATIVE_COLD_EXACT_NOT_ADMITTED' if len(a.contexts)==2 else
                         'ACTUAL_ORIGINAL_OPTIONAL_SWDIVIDE_SINGLE_CONTEXT_TWO_DAY_NATIVE_COLD_PASS_NOT_ADMITTED'),
                 actual_primary_days=2*len(a.contexts), actual_cold_windows=len(a.contexts),
                 new_primary_days_executed_by_current_observer=2*len(a.contexts)-(2 if a.reuse_actual_first else 0))
    except Exception as error:
        q.update(status='FAILED_ACTUAL_ORIGINAL_OPTIONAL_DEFAULT_SEAM_NOT_QUALIFIED', error=repr(error)); raise
    finally: save()
    assert git('rev-parse', 'HEAD').decode().strip() == head
    print(q['status'], a.optimization, flush=True)


if __name__ == '__main__': main()
