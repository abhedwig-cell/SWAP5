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
from explicit_bottom9_runtime import m, own

SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def main():
    p = argparse.ArgumentParser()
    for key in ['reference-work', 'input-root', 'build-root', 'output']: p.add_argument('--' + key, type=Path, required=True)
    p.add_argument('--optimization', choices=['O0', 'O2'], required=True)
    a = p.parse_args(); git = lambda *args: subprocess.check_output(['git', *args], cwd=R)
    head = git('rev-parse', 'HEAD').decode().strip()
    assert not git('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    assert a.build_root.is_dir() and not list(a.build_root.iterdir())
    a.output.mkdir()
    q = dict(status='RUNNING_CONTROLLED_ORIGINAL_DEFAULT_ZERO_SEAM_NOT_FIELD_DATA_OR_ADMISSION',
             actual_source=head, optimization=a.optimization, primary_days_selected=4,
             unchanged_qualified_full_periods_repeated=0, contexts=[], canonical_admission=False)
    save = lambda: (a.output / 'RESULT.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
    save(); products = {}
    try:
        for variant in ['controlled-explicit-zero', 'omitted-both']:
            inputs = a.input_root / variant / 'input'
            project = m.e.load(inputs, original_output=False)
            selected = m.e.inspect(inputs, original_output=False)['selectors']
            assert selected['SWPONDMX'] == selected['SWDIVIDE'] == 0
            out = a.output / variant; out.mkdir(); build = a.build_root / variant
            cmd = [sys.executable, '-B', 'tools/solute/run_water.py', '--model', project.model,
                   '--experimental-project', str(inputs), '--experimental-time-step-policy', project.time_step_policy,
                   '--reference-work', str(a.reference_work), '--build-only', '--donor-opt', a.optimization,
                   '--kernel-opt', a.optimization, '--output', str(build)]
            started = time.perf_counter()
            with (out / 'build.stdout').open('xb') as stdout, (out / 'build.stderr').open('xb') as stderr:
                result = subprocess.run(cmd, cwd=R, stdout=stdout, stderr=stderr, timeout=240)
            result.check_returncode()
            meta, _ = m.validate_bundle(build, a.reference_work, project)
            trajectory, data = m.trajectory(build, a.reference_work, project, out / 'trajectory', 2, {1, 2}, 120)
            cold = own(build, a.reference_work, project, out / 'trajectory', data, 1, 2, out / 'own1')
            item = dict(variant=variant, actual_binary_producer_source=head, input_root=str(inputs),
                        input_inventory=m.e.inventory(inputs), actual_project_case=project.case, build_root=str(build),
                        actual_BUILD_sha256=SHA((build / 'BUILD.json').read_bytes()), build_command=cmd,
                        trajectory=trajectory, cold=cold, seconds=time.perf_counter() - started,
                        original_BUILD_source_or_native_envelopes_rewritten=False)
            q['contexts'].append(item); save(); products[variant] = (out, build, meta)
        before, after = [products[name] for name in ['controlled-explicit-zero', 'omitted-both']]
        assert q['contexts'][0]['actual_project_case'] != q['contexts'][1]['actual_project_case']
        assert (before[0] / 'trajectory/daily.jsonl').read_bytes() == (after[0] / 'trajectory/daily.jsonl').read_bytes()
        for key in ['donor_generated', 'donor_objects', 'donor_flags', 'kernel_flags']:
            assert before[2]['identity'][key] == after[2]['identity'][key]
        for day in [1, 2]:
            name = 'trajectory/accepted-column-1-day-' + str(day) + '.zip'
            with zipfile.ZipFile(before[0] / name) as left, zipfile.ZipFile(after[0] / name) as right:
                assert json.loads(left.read('checkpoint.json'))['binding'] != json.loads(right.read('checkpoint.json'))['binding']
                for member in ['macro.bin', 'result.end']: assert left.read(member) == right.read(member)
        q.update(status='ACTUAL_ORIGINAL_DEFAULT_ZERO_EXPLICIT_OMITTED_TWO_DAY_NATIVE_COLD_AND_COMPLETE_JOURNALS_EXACT_NOT_ADMITTED',
                 actual_primary_days=4, actual_cold_windows=2, both_complete_native_payload_pairs_exact=True,
                 distinct_original_input_and_native_binding_preserved=True)
    except Exception as error:
        q.update(status='FAILED_ACTUAL_ORIGINAL_OPTIONAL_DEFAULT_SEAM_NOT_QUALIFIED', error=repr(error)); raise
    finally: save()
    assert git('rev-parse', 'HEAD').decode().strip() == head
    print(q['status'], a.optimization, flush=True)


if __name__ == '__main__': main()
