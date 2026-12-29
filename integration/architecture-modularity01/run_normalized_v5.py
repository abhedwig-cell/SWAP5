"""Selected actual public v5 regression, original manufactured input and own cold restart."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
import zipfile

R = Path(__file__).resolve().parents[2]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--input', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--opt', choices=('O0', 'O2'), required=True)
    p.add_argument('--mode', choices=('normalized', 'andelst'), default='normalized')
    p.add_argument('--reuse-record', type=Path)
    p.add_argument('--segmented-andelst', action='store_true')
    p.add_argument('--cold-endpoint', type=int, default=481)
    a = p.parse_args()
    assert not a.segmented_andelst or a.mode == 'andelst'
    assert a.cold_endpoint == 481 or (a.segmented_andelst and a.opt == 'O0' and a.cold_endpoint == 34)
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    record = {'status': 'RUNNING', 'events': [], 'optimization': a.opt,
              'source_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R).decode().strip(),
              'scope': ('Original registered manufactured five-cell normalized v5 input; not a second authentic field' if a.mode == 'normalized'
                        else 'Original registered complete 481-day Andelst water profile and prescribed two-crop calendar; no full seasonal crop/heat or new historical-equivalence claim'),
              'unchanged_native_child_limit_seconds': 20, 'changed_physics_or_tolerances': False}

    def save():
        (out / 'V5_REGRESSION.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')

    def call(label, args):
        selector = '--macro-v5-project' if a.mode == 'normalized' else '--macro-v5-water'
        cmd = [sys.executable, '-B', str(R / 'tools/solute/run_water.py'), selector, *map(str, args)]
        tick = time.monotonic()
        with (out / (label + '.stdout')).open('wb') as stdout, (out / (label + '.stderr')).open('wb') as stderr:
            q = subprocess.run(cmd, cwd=R, stdout=stdout, stderr=stderr, timeout=900,
                               env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
        record['events'].append(dict(label=label, argv=cmd, returncode=q.returncode, seconds=time.monotonic() - tick))
        save()
        assert q.returncode == 0, (label, q.returncode)
        print(label, 'PASS', flush=True)

    def native(path):
        with zipfile.ZipFile(path) as z:
            return z.read('native.bin')

    save()
    try:
        reuse = ['--reuse-record', a.reuse_record] if a.reuse_record else []
        call('build', ['--input', a.input, '--build-only', '--kernel-opt', a.opt, '--output', out / 'bundle', *reuse])
        if a.mode == 'andelst':
            assert json.loads((out / 'bundle/APPLICATION.json').read_text())['project']['complete_days'] == 481
        if a.segmented_andelst:
            record.update(status='BUILD_COMPLETE_EXPLICIT_SEGMENTED_CONTROLLER_SELECTED',
                          planned_cold_endpoint=a.cold_endpoint,
                          full_O0_outer_cold_reuse_requires_later_complete_dependency_proof=a.cold_endpoint!=481)
            save()
            cmd=[sys.executable,'-B',str(R/'integration/architecture-modularity01/finish_andelst_segments.py'),
                 '--actor',str(out),'--output',str(out/'controller-segments'),'--cold-endpoint',str(a.cold_endpoint)]
            tick=time.monotonic()
            with (out/'segments.stdout').open('wb') as stdout,(out/'segments.stderr').open('wb') as stderr:
                q=subprocess.run(cmd,cwd=R,stdout=stdout,stderr=stderr,timeout=7200,
                    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
            record['events'].append(dict(label='selected-segmented-controller',argv=cmd,returncode=q.returncode,seconds=time.monotonic()-tick))
            assert q.returncode==0
            result=json.loads((out/'controller-segments/CONTROLLER_RECOVERY.json').read_text())
            record.update(status=result['status'],selected_controller_complete=True,
                          full_fresh_outer_cold_PASS_claim=a.cold_endpoint==481)
            return
        call('direct', ['--build-bundle', out / 'bundle', '--output', out / 'direct'])
        prefix = ['--intervals', 1] if a.mode == 'normalized' else ['--days', 2]
        call('prefix', ['--build-bundle', out / 'bundle', *prefix, '--output', out / 'prefix'])
        origin = out / 'prefix/latest-accepted.zip'
        digest = hashlib.sha256(origin.read_bytes()).hexdigest()
        call('cold', ['--build-bundle', out / 'bundle', '--restart', origin, '--output', out / 'cold'])
        assert native(out / 'direct/latest-accepted.zip') == native(out / 'cold/latest-accepted.zip')
        assert hashlib.sha256(origin.read_bytes()).hexdigest() == digest
        for label in ('direct', 'prefix', 'cold'):
            actual = json.loads((out / label / 'RESULT.json').read_text())
            expected = ('REQUESTED_INTERVALS_COMPLETED' if a.mode == 'normalized' else
                        'EXPLICIT_PREFIX_COMPLETED' if label == 'prefix' else 'FULL_ORIGINAL_PERIOD_COMPLETED')
            assert actual['status'] == expected
            record[label] = actual
        record.update(status='PASS', complete_own_cold_native_byte_exact=True, origin_preserved=True)
    except Exception as error:
        record.update(status='ACTUAL_FAILURE_RETAINED', error=repr(error), traceback=traceback.format_exc())
        raise
    finally:
        save()


if __name__ == '__main__':
    main()
