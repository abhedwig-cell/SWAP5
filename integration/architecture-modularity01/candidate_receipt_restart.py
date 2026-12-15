"""Bounded cold continuation of the exact isolated strict-receipt executable."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import threading
import time
import traceback
import zipfile
from decimal import Decimal

R = Path(__file__).resolve().parents[2]
H = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--actor', type=Path, required=True)
    p.add_argument('--base-build', type=Path, required=True)
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--days', type=int, default=5, choices=range(3,36))
    a = p.parse_args()
    actor, base, cache, out = [x.resolve() for x in (a.actor, a.base_build, a.cache, a.output)]
    record = json.loads((actor / 'TRIAL.json').read_text())
    assert (record['isolated_candidate_receipt_diagnostic'] or record.get('generic_production_receipt_adapter', False))
    assert record['status'] == 'EXPERIMENT_NATIVE_COMPLETED'
    assert record['native']['committed_days'] == 2
    origin = actor / 'native/accepted-column-1-day-2.zip'
    with zipfile.ZipFile(origin) as z:
        binding = json.loads(z.read('checkpoint.json'))['binding']
    exe = actor / ('day_donor.exe' if os.name == 'nt' else 'day_donor')
    assert H(exe) == record['executable_sha256']
    out.mkdir(parents=True, exist_ok=False)
    result = dict(status='RUNNING', experimental_public_admission=False, events=[],
                  generic_production_receipt_adapter=record.get('generic_production_receipt_adapter', False),
                  original_actor_receipt_sha256=H(actor / 'TRIAL.json'), executable_sha256=H(exe),
                  source_actor=binding['build']['experimental_original_typed_trial']['source_head'])
    sys.path.insert(0, str(R / 'app/hybrid_water'))
    import daily_host as host
    import experimental_project
    project = experimental_project.load(cache / 'independent-water', original_output=True,
        time_step_policy='configured-dtmax-physical-growth-v2',
        tillage_reference='tillage-saturated-redistribution-reference48-v1',
        water_polish_policy='tillage-strict-water-1e-12-pond-jacobian48-v2')

    def save():
        (out / 'CANDIDATE_COLD.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')

    def run(label, **kwargs):
        target = out / label; target.mkdir()
        workers, expired = [], threading.Event()
        previous = host.start_process
        def start(*args, **kw):
            worker, log = previous(*args, **kw); workers.append(worker); return worker, log
        def stop():
            expired.set()
            for worker in workers:
                if worker.poll() is None: worker.kill()
        timer = threading.Timer(20, stop)
        host.start_process = start; tick = time.monotonic(); timer.start()
        event = dict(label=label)
        try:
            actual = host.run(exe, host.executable(base, 'day_kernel'), cache / 'independent-water',
                target, a.days, runtime=True, publish_day=a.days, checkpoint_binding=binding,
                project=project, model=project.model, **kwargs)
            event['actual'] = actual
            assert actual['first_refusal'] is None and not expired.is_set()
            return target
        except Exception as error:
            event['error'] = repr(error)
            raise
        finally:
            timer.cancel(); host.start_process = previous
            for worker in workers:
                if worker.poll() is None: worker.kill()
                worker.wait(timeout=5)
            event.update(seconds=time.monotonic()-tick, native_20_second_cap_reached=expired.is_set())
            result['events'].append(event)
            save()

    def rows(path):
        raw = [json.loads(line, parse_float=Decimal) for line in (path / 'daily.jsonl').read_text().splitlines()]
        maximum = Decimal(0)
        for row in raw:
            assert row['committed']
            f = row['external_flux_cm']
            residual = sum(row['stock_end_cm'])-sum(row['stock_start_cm'])-sum(f[:7])+sum(f[7:])
            assert abs(residual) <= Decimal('1e-10'), (row['day'], residual)
            maximum = max(maximum, abs(residual))
        result[path.name + '_independent_decimal_daily_max_cm'] = str(maximum)
        return raw

    save()
    try:
        before = H(origin)
        direct = run('direct')
        restored = out / 'verified-origin'
        receipt = host.verify_checkpoint(origin, 2, binding, restored)
        cold = run('cold', checkpoint_day=2, origin=restored, origin_receipt=receipt)
        arows, brows = rows(direct), rows(cold)
        assert len(arows) == a.days and len(brows) == a.days-2
        for expected, actual in zip(arows[2:], brows, strict=True):
            assert expected == dict(actual, revision=actual['revision']+2)
        with zipfile.ZipFile(direct/f'accepted-column-1-day-{a.days}.zip') as x, zipfile.ZipFile(cold/f'accepted-column-1-day-{a.days}.zip') as y:
            assert all(x.read(name) == y.read(name) for name in host.CHECKPOINT_FILES)
        assert H(origin) == before
        result.update(status='FIVE_DAY_EXPERIMENT_AND_OWN_COLD_PASS' if a.days==5 else 'BOUNDED_PERIOD_EXPERIMENT_AND_OWN_COLD_PASS', days=a.days, complete_native_byte_exact=True,
                      physical_receipts_exact=True, origin_preserved=True,
                      original_v48_complete_numerical_policy_qualification=False)
    except Exception as error:
        result.update(status='ACTUAL_CANDIDATE_COLD_FAILURE_RETAINED', error=repr(error), traceback=traceback.format_exc())
        raise
    finally:
        save()
    print(result['status'], flush=True)


if __name__ == '__main__':
    main()
