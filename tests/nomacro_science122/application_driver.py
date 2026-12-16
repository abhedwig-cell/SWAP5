"""Changed original warm/CDE suffixes for native preparation/publication faults.

Filesystem fault controls alter only tentative native bytes or an owned output
target. The original physics executable, flags and accepted origin are literal.
"""
import argparse
import contextlib
import json
import os
from pathlib import Path
import struct
import time
import traceback
import zipfile
from app.joint_native122.host import JointNativeHost122, AcceptedPublicationPending122
from app.coupled_recovery116.host import AcceptedOrigin116
from app.soil_energy112.original_project import host, identity
from tests.nomacro_science71.git_bytes import git, H


class NativeFaultControl122(JointNativeHost122):
    def _prepare_native122(self, column, current, day, stocks, hydraulic, solute_budget):
        if self.control_mode == 'preparation' and not self.control_used:
            self.control_used = True
            native = current.directory / 'macro.bin'
            body = native.read_bytes()
            (current.directory / 'BEFORE_NATIVE_CLOCK_FAULT122.bin').write_bytes(body)
            bad = bytearray(body)
            struct.pack_into('<d', bad, 12, self.project.start_clock+day-1)
            native.write_bytes(bad)
        return super()._prepare_native122(column, current, day, stocks, hydraulic, solute_budget)

    def _publish_native122(self, column, current, budget):
        if self.control_mode == 'publication' and not self.control_used:
            self.control_used = True
            target = self.output / f'accepted-column-{column}-day-{budget["day"]}.zip'
            assert not target.exists()
            target.write_bytes(b'OWNED_NEGATIVE_PUBLICATION_COLLISION122')
        return super()._publish_native122(column, current, budget)


def run(work, raw, opt, mode):
    assert not git('status', '--porcelain')
    actor = git('rev-parse', 'HEAD').decode().strip()
    cache = work / 'science121-retained-energy112-cache-v1'
    kernels = work / 'science122-retained-kernel116-cache-v1'
    material = json.loads((kernels / 'MATERIALIZATION122.json').read_bytes())
    for name, row in material['files'].items():
        assert H((kernels / name).read_bytes()) == row['sha256']
    input_material = json.loads((cache / 'MATERIALIZATION116.json').read_bytes())
    for name, row in input_material['materialized'].items():
        assert H((cache / name).read_bytes()) == row['sha256']
    record = json.loads((kernels / 'raw/PROTOCOL116.json').read_bytes())['observations'][opt]
    bundle = cache / opt / 'selected'
    case = cache / 'application/case'
    forcing = cache / 'application/energy26.dat'
    binding, project = identity(bundle, case, forcing)
    assert project.solute and not project.age and not project.macro
    origin = cache / opt / 'accepted-day1.zip'
    origin_sha = H(origin.read_bytes())
    root = raw / (mode + '-' + opt)
    root.mkdir(exist_ok=False)
    q = dict(actual_source=actor, opt=opt, mode=mode, status='BEFORE_CHANGED_NATIVE_PUBLICATION_SUFFIX',
        input_materialization=input_material, kernel_materialization=material,
        original_day1_sha256=origin_sha, original_day1_replayed=False,
        old_full_period_replayed=False, original_physics_modified=False,
        compiler_executions=0, excluded_pair_actual_selections=0,
        whole_SWAP_energy_qualified=False, all_legacy_private_heap_qualified=False,
        root_task_active=True)
    def save():
        (root / 'APPLICATION122.json').write_text(json.dumps(q, indent=2, allow_nan=False) + '\n')
    save()
    start = time.perf_counter()
    try:
        with contextlib.ExitStack() as stack:
            runner = NativeFaultControl122(stack, host.executable(bundle, 'energy26-donor'),
                kernels / f'products/{opt}' / ('day-abort116.exe' if os.name == 'nt' else 'day-abort116'), case, root / 'application',
                project, binding, [AcceptedOrigin116(origin, 1, binding)], record, forcing)
            runner.control_mode = mode
            runner.control_used = False
            kernel_pid = runner.host.process.pid
            worker_pid = runner.columns[0].worker.pid
            before = runner.host.snapshot(1)
            q.update(kernel_pid=kernel_pid, original_worker_pid=worker_pid, before=before,
                     actual_control_binding=runner.binding)
            save()
            if mode == 'preparation':
                refused = runner.step(1, checkpoint=True)
                q.update(preparation_abort=refused, preparation_failure=runner.last_preparation_failure122)
                assert refused['worker_trial_aborted'] and not refused['committed']
                assert runner.host.snapshot(1) == before
                assert runner.barriers122[0].accepted is None
                assert runner.columns[0].day == 1 and runner.columns[0].worker.poll() is not None
                assert not (runner.output / 'accepted-column-1-day-2.zip').exists()
                recovery = runner.recover(1)
                q['recovery'] = recovery
                assert runner.host.process.pid == kernel_pid and runner.columns[0].worker.pid != worker_pid
                assert runner.host.snapshot(1) == before
                row = runner.step(1, checkpoint=True)
                q['accepted_receipt'] = row
            elif mode == 'publication':
                try:
                    runner.step(1, checkpoint=True)
                except AcceptedPublicationPending122:
                    pass
                else:
                    raise AssertionError('Expected accepted-but-unpublished interval')
                barrier = runner.barriers122[0]
                assert barrier.phase == 'PENDING_PUBLICATION'
                accepted = runner.host.snapshot(1)
                assert accepted != before and accepted['revision'] == before['revision'] + 1
                assert runner.columns[0].day == 2 and not runner.usable
                assert runner.columns[0].last_checkpoint == origin
                q.update(accepted_before_durable_publication=accepted,
                    pending_receipt=json.loads(barrier.receipt_json),
                    pending_pair_sha256=barrier.accepted.identity)
                for label, action in [('step', lambda: runner.step(1, checkpoint=True)), ('close', runner.close)]:
                    try: action()
                    except ValueError: pass
                    else: raise AssertionError('Pending publication allowed ' + label)
                target = runner.output / 'accepted-column-1-day-2.zip'
                assert target.read_bytes() == b'OWNED_NEGATIVE_PUBLICATION_COLLISION122'
                target.unlink()
                retry = runner.retry_publication(1)
                q['publication_retry'] = retry
                assert runner.host.snapshot(1) == accepted
                assert runner.columns[0].worker.pid == worker_pid and runner.host.process.pid == kernel_pid
                assert runner.barriers122[0].accepted.identity == q['pending_pair_sha256']
                row = json.loads(runner.barriers122[0].receipt_json)
                q['accepted_receipt'] = row
            else:
                raise ValueError('Unknown declared control')
            assert row['committed'] and row['day'] == 2
            runner._assert_kernel(1)
            checkpoint = runner.columns[0].last_checkpoint
            teacher = cache / opt / 'accepted-day2-teacher.zip'
            members = {}
            with zipfile.ZipFile(checkpoint) as a, zipfile.ZipFile(teacher) as b:
                for name in ['result.end', 'macro.bin']:
                    actual, expected = a.read(name), b.read(name)
                    assert actual == expected, name
                    members[name] = dict(bytes=len(actual), sha256=H(actual), byte_equal_retained_original=True)
            assert H(origin.read_bytes()) == origin_sha
            q.update(status='ACTUAL_ORIGINAL_NATIVE_PREPARATION_ABORT_OR_PUBLICATION_RETRY_PASS',
                accepted_native_members=members, accepted_checkpoint=str(checkpoint),
                accepted_checkpoint_sha256=H(checkpoint.read_bytes()),
                after=runner.host.snapshot(1), accepted_suffix_days=1,
                actual_original_worker_children=2 if mode == 'preparation' else 1,
                actual_new_kernel_children=1, actual_model_day_trials=2 if mode == 'preparation' else 1,
                publication_retry_model_executions=0)
            save()
            runner.close()
    except Exception:
        q.update(status='ACTUAL_NATIVE_PUBLICATION_QUALIFICATION_FAILED', exception=traceback.format_exc())
        save()
        raise
    q['seconds'] = time.perf_counter() - start
    save()
    print(json.dumps({k: q[k] for k in ['status', 'opt', 'mode', 'actual_original_worker_children', 'actual_model_day_trials', 'seconds']}))
    return q


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--work', type=Path, required=True)
    p.add_argument('--raw', type=Path, required=True)
    p.add_argument('--opt', choices=['O0', 'O2'], required=True)
    p.add_argument('--mode', choices=['preparation', 'publication'], required=True)
    a = p.parse_args()
    run(a.work, a.raw, a.opt, a.mode)
