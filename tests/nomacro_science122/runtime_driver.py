"""Direct real native-pair/publication API; no SWAP period or copied physics."""
import argparse
import json
from pathlib import Path
import struct
import time
import zipfile
from app.joint_native122.native import prepare_native122, PublicationBarrier122, canonical
from app.soil_energy112.original_project import host, identity
from tests.nomacro_science71.git_bytes import git, H


def run(cache, output):
    assert not git('status', '--porcelain')
    actor = git('rev-parse', 'HEAD').decode().strip()
    start = time.perf_counter()
    q = dict(actual_source=actor, status='BEFORE_REAL_RUNTIME_SEAM', profiles={},
        compiler_executions=0, model_executions=0, original_periods_reexecuted=0,
        whole_SWAP_energy_qualified=False, excluded_pair_actual_selections=0)
    for opt in ['O0', 'O2']:
        binding, project = identity(cache / opt / 'selected', cache / 'application/case', cache / 'application/energy26.dat')
        root = output / opt
        root.mkdir()
        directory = root / 'native'
        directory.mkdir()
        teacher = cache / opt / 'accepted-day2-teacher.zip'
        with zipfile.ZipFile(teacher) as z:
            bodies = {n: z.read(n) for n in ['result.end', 'macro.bin']}
            receipt = json.loads(z.read('checkpoint.json'))['receipt']
        for n, b in bodies.items():
            (directory / n).write_bytes(b)
        kw = dict(column=receipt['column'], day=receipt['day'], parent_revision=receipt['revision'] - 1,
                  clock=project.start_clock + receipt['day'], stocks=receipt['stock_end_cm'],
                  pressure=receipt['pressure_head_cm'], solute=receipt['solute_end_mg_cm2'], binding=binding)
        pair = prepare_native122(directory, **kw)
        publisher = host.restart_publisher(root, bundle=cache / opt / 'selected', identity=binding['build']['restart_publisher'])
        controls = []
        def refuses(label, action, error=ValueError):
            try: action()
            except error: controls.append(label)
            else: raise AssertionError('Expected actual refusal: ' + label)
        for label, change in [('wrong-clock', dict(clock=kw['clock'] + 1)),
                              ('wrong-pressure', dict(pressure=[kw['pressure'][0] + 1, *kw['pressure'][1:]])),
                              ('wrong-owner', dict(column=0)), ('nonfinite-stock', dict(stocks=[float('nan'), *kw['stocks'][1:]]))]:
            refuses(label, lambda change=change: prepare_native122(directory, **{**kw, **change}))
        bad = bytearray(bodies['macro.bin'])
        struct.pack_into('<d', bad, 12, kw['clock'] - 1)
        (directory / 'macro.bin').write_bytes(bad)
        refuses('actual-stale-native-clock', lambda: prepare_native122(directory, **kw))
        (directory / 'macro.bin').write_bytes(bodies['macro.bin'])
        bad = bodies['result.end'][:-1]
        (directory / 'result.end').write_bytes(bad)
        refuses('actual-truncated-native-record', lambda: prepare_native122(directory, **kw))
        (directory / 'result.end').write_bytes(bodies['result.end'])
        barrier = PublicationBarrier122()
        barrier.prepare(pair)
        refuses('second-proposal-before-disposition', lambda: barrier.prepare(pair))
        refuses('foreign-kernel-revision', lambda: barrier.accept({**receipt, 'revision': receipt['revision'] + 1}))
        assert barrier.phase == 'PREPARED' and barrier.accepted is None
        barrier.abort()
        barrier.prepare(pair)
        owned = barrier.accept(receipt)
        identity_before = pair.identity
        refuses('abort-after-actual-acceptance', barrier.abort)
        refuses('physical-step-during-publication', lambda: barrier.prepare(pair))
        target = root / 'accepted-column-1-day-2.zip'
        collision = b'FOREIGN_TARGET_MUST_NOT_BE_REPLACED'
        target.write_bytes(collision)
        refuses('actual-filesystem-target-collision', lambda: barrier.publish(root, publisher), FileExistsError)
        assert target.read_bytes() == collision and barrier.phase == 'PENDING_PUBLICATION'
        target.unlink()  # Exact owned negative-control file, never an unknown path.
        pending = target.with_suffix('.pending')
        pending.write_bytes(collision)
        refuses('actual-filesystem-pending-collision', lambda: barrier.publish(root, publisher), FileExistsError)
        assert pending.read_bytes() == collision and barrier.phase == 'PENDING_PUBLICATION'
        pending.unlink()
        # Actual source files change after preparation; publication must use the
        # owned immutable bytes rather than re-reading these mutable files.
        for n in bodies:
            (directory / n).write_bytes(b'changed after preparation')
        published = barrier.publish(root, publisher)
        assert published == target and barrier.phase == 'IDLE' and pair.identity == identity_before
        with zipfile.ZipFile(published) as z:
            assert all(z.read(n) == b for n, b in bodies.items())
            manifest = json.loads(z.read('checkpoint.json'))
            assert manifest['receipt'] == owned and manifest['files'] == pair.file_hashes
        decoded = root / 'verified-cold-origin'
        assert host.verify_checkpoint(published, receipt['day'], binding, decoded) == owned
        assert all((decoded / n).read_bytes() == b for n, b in bodies.items())
        q['profiles'][opt] = dict(status='REAL_ORIGINAL_NATIVE_SEAM_AND_DURABLE_PUBLICATION_RETRY_PASS',
            pair_sha256=pair.identity, files=pair.file_hashes, bytes=sum(map(len, pair.bodies)),
            actual_publisher_sha256=binding['build']['restart_publisher']['library_sha256'],
            teacher_sha256=H(teacher.read_bytes()), controls=controls,
            control_count=len(controls), body_equal_retained_original=True,
            durable_package_sha256=H(target.read_bytes()), cold_decoder_equal=True,
            accepted_but_not_durable_failures=2)
    q.update(status='REAL_RUNTIME_SEAM_TWO_PROFILES_PASS_NOT_NEW_PHYSICS_QUALIFICATION', seconds=time.perf_counter() - start)
    (output / 'RUNTIME_DRIVER122.json').write_bytes(canonical(q) + b'\n')
    print(json.dumps(dict(status=q['status'], controls=sum(p['control_count'] for p in q['profiles'].values()),
                         seconds=q['seconds'], compiler_executions=0, model_executions=0)))
    return q


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    run(a.cache, a.output)
