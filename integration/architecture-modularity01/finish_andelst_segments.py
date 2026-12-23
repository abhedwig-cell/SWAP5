"""Complete an interrupted controller through its own accepted native checkpoints.

No native deadline or scientific gate changes. Original interrupted actors stay
untouched. Each new segment uses the public launcher's normal restart contract.
"""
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
H = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read_checkpoint(path):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        return json.loads(z.read('record.json')), z.read('native.bin')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--actor', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--chunk-days', type=int, default=16)
    p.add_argument('--cold-endpoint',type=int,choices=(34,481),default=481)
    a = p.parse_args()
    actor, out = a.actor.resolve(), a.output.resolve()
    original = json.loads((actor / 'V5_REGRESSION.json').read_text())
    assert original['status'] != 'RUNNING', 'Do not race an active controller'
    assert 0 < a.chunk_days <= 16
    out.mkdir(parents=True, exist_ok=False)
    bundle = actor / 'bundle'
    result = {'status': 'RUNNING', 'original_actor_status': original['status'],
        'original_actor_receipt_sha256': H(actor / 'V5_REGRESSION.json'), 'events': [],
        'same_build_and_input_identity': True, 'native_child_limit_seconds_unchanged': 20,
        'original_failed_or_interrupted_role_relabelled': False,
        'scope': '481-day registered Andelst water; explicit controller segmentation, no seasonal-crop/historical-equivalence promotion'}

    def save():
        (out / 'CONTROLLER_RECOVERY.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')

    def call(label, endpoint, origin=None):
        target = out / label
        cmd = [sys.executable, '-B', str(R / 'tools/solute/run_water.py'), '--macro-v5-water',
               '--build-bundle', str(bundle), '--days', str(endpoint), '--output', str(target)]
        if origin is not None:
            cmd += ['--restart', str(origin)]
        before = H(origin) if origin is not None else None
        tick = time.monotonic()
        with (out / (label + '.stdout')).open('wb') as stdout, (out / (label + '.stderr')).open('wb') as stderr:
            q = subprocess.run(cmd, cwd=R, stdout=stdout, stderr=stderr, timeout=900,
                               env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
        event = dict(label=label, argv=cmd, returncode=q.returncode, seconds=time.monotonic() - tick)
        result['events'].append(event)
        save()
        assert q.returncode == 0, event
        actual = json.loads((target / 'RESULT.json').read_text())
        assert actual['accepted_day'] == endpoint
        assert actual['status'] == ('FULL_ORIGINAL_PERIOD_COMPLETED' if endpoint == 481 else 'EXPLICIT_PREFIX_COMPLETED')
        assert origin is None or H(origin) == before
        print(label, endpoint, 'PASS', flush=True)
        return target / 'latest-accepted.zip'

    def finish(label, origin, stop=481):
        rec, _ = read_checkpoint(origin)
        assert 0 < rec['day'] <= 481
        day = rec['day']
        for index in range(1, 33):
            if day == stop:
                return origin
            endpoint = min(stop, day + a.chunk_days)
            origin = call(label + '-' + str(index).zfill(3), endpoint, origin)
            new, _ = read_checkpoint(origin)
            assert new['day'] == endpoint > day
            day = endpoint
        raise AssertionError('Controller segment count exceeded')

    save()
    try:
        origin = actor / 'direct/latest-accepted.zip'
        if not origin.exists():
            origin = call('direct-initial', a.chunk_days)
        direct = finish('direct', origin)
        prefix = actor / 'prefix/latest-accepted.zip'
        if not prefix.exists():
            prefix = call('independent-prefix', 2)
        prefix_record, _ = read_checkpoint(prefix)
        assert prefix_record['day'] == 2
        cold = actor / 'cold/latest-accepted.zip'
        if not cold.exists():
            cold = prefix
        cold = finish('cold', cold,a.cold_endpoint)
        direct_record, direct_native = read_checkpoint(direct)
        cold_record, cold_native = read_checkpoint(cold)
        assert direct_record['rows'][:a.cold_endpoint] == cold_record['rows']
        if a.cold_endpoint==481:
            assert direct_native == cold_native
        assert len(direct_record['rows']) == 481
        result.update(status='FULL_PERIOD_AND_OWN_COLD_COMPLETED_WITH_EXPLICIT_CONTROLLER_SEGMENTS' if a.cold_endpoint==481 else 'FULL_DIRECT_AND_OWN_COLD_PREFIX_PASS_PENDING_EXPLICIT_REUSE',
            direct_endpoint=str(direct), cold_endpoint=str(cold),
            complete_native_byte_exact=a.cold_endpoint==481, complete_physical_history_exact=a.cold_endpoint==481,
            cold_actual_days=a.cold_endpoint, cold_prefix_physical_history_exact=True,
            actual_days=481, new_field_or_historical_equivalence_claim=False)
    except Exception as error:
        result.update(status='ACTUAL_RECOVERY_FAILURE_RETAINED', error=repr(error), traceback=traceback.format_exc())
        raise
    finally:
        save()


if __name__ == '__main__':
    main()
