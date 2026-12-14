"""Fresh original worker/kernel from an actual newly published122 native pair."""
import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import time
import traceback
import zipfile
from app.joint_native122.host import JointNativeHost122
from app.coupled_recovery116.host import AcceptedOrigin116
from app.soil_energy112.original_project import host, identity
from app.soil_energy08.protocol import frames
from tests.nomacro_energy26.reference import local_reader, native_state
from tests.nomacro_science111.ledger import audit as prefix_audit
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science112.inspect import LogicalPath
from tests.nomacro_science71.git_bytes import git, H


def run(work, raw, original_read=None):
    assert not git('status', '--porcelain')
    actor = git('rev-parse', 'HEAD').decode().strip()
    cache = work / 'science121-retained-energy112-cache-v1'
    kernels = work / 'science122-retained-kernel116-cache-v1'
    material = json.loads((cache / 'MATERIALIZATION116.json').read_bytes())
    read = original_read or Archive(material['retained']).read
    protocol = json.loads((kernels / 'raw/PROTOCOL116.json').read_bytes())
    local, _, _ = local_reader()
    q = dict(actual_source=actor, contexts={}, status='BEFORE_ACTUAL_NEW_NATIVE_COLD_SUFFIX',
             compiler_executions=0, old_full_period_replayed=False, original_day1_replayed=False,
             whole_SWAP_energy_qualified=False, excluded_pair_actual_selections=0, root_task_active=True)
    def save():
        (raw / 'COLD122.json').write_text(json.dumps(q, indent=2) + '\n')
    save()
    for opt in ['O0', 'O2']:
        start = time.perf_counter()
        origin = raw / ('publication-' + opt) / 'application/accepted-column-1-day-2.zip'
        origin_sha = H(origin.read_bytes())
        with zipfile.ZipFile(origin) as z:
            manifest = json.loads(z.read('checkpoint.json'))
        binding = manifest['binding']
        original_binding, project = identity(cache / opt / 'selected', cache / 'application/case', cache / 'application/energy26.dat')
        assert binding['inputs'] == original_binding['inputs'] and binding['energy_model'] == original_binding['energy_model']
        assert binding['build']['actual_energy_donor_sha256'] == original_binding['build']['actual_energy_donor_sha256']
        logical = f'local/{opt}/public/application/selected/full/accepted-column-1-day-3.zip'
        teacher = read(logical)
        root = raw / ('cold-' + opt)
        try:
            with contextlib.ExitStack() as stack:
                runner = JointNativeHost122(stack, host.executable(cache / opt / 'selected', 'energy26-donor'),
                    kernels / f'products/{opt}' / ('day-abort116.exe' if os.name == 'nt' else 'day-abort116'), cache / 'application/case', root,
                    project, binding, [AcceptedOrigin116(origin, 2, binding)], protocol['observations'][opt],
                    cache / 'application/energy26.dat')
                before = runner.host.snapshot(1)
                row = runner.step(1, checkpoint=True)
                assert row['committed'] and row['day'] == 3
                checkpoint = runner.columns[0].last_checkpoint
                members = {}
                with zipfile.ZipFile(checkpoint) as a, zipfile.ZipFile(io.BytesIO(teacher)) as b:
                    for name in ['result.end', 'macro.bin']:
                        body = a.read(name)
                        assert body == b.read(name)
                        members[name] = dict(bytes=len(body), sha256=H(body), byte_equal_retained_original=True)
                directory = runner.columns[0].directory
                actual = list(frames(directory / 'energy08-trace.txt'))
                original = list(frames(LogicalPath(read, f'local/{opt}/public/application/selected/full/original/energy08-trace.txt')))
                assert actual and actual == [v for v in original if actual[0][0] <= v[0] <= actual[-1][0]]
                energy = prefix_audit(directory, origin, checkpoint)
                leaf = local(directory, initial_temperature=native_state(origin)[1])
                assert energy['prefix111']['thermal_prefixes'] == len(actual)
                assert H(origin.read_bytes()) == origin_sha
                q['contexts'][opt] = dict(status='ACTUAL_NEW_NATIVE_FRESH_KERNEL_AND_WORKER_DAY2_TO3_COLD_FULL_ENERGY_PASS',
                    new_native_origin_sha256=origin_sha, origin_binding_preserved=binding,
                    original_teacher=dict(logical=logical, bytes=len(teacher), sha256=H(teacher)),
                    before=before, after=runner.host.snapshot(1), accepted_receipt=row,
                    full_native_equal_original=members, thermal_prefixes=len(actual), unchanged_original_frames=True,
                    energy=energy, local=leaf, actual_new_kernel_children=1, actual_new_worker_children=1,
                    accepted_changed_suffix_days=1, seconds=time.perf_counter()-start)
                save()
                runner.close()
        except Exception:
            q.update(status='ACTUAL_NEW_NATIVE_COLD_FAILED_NOT_QUALIFIED', exception=traceback.format_exc())
            save()
            raise
    q.update(status='ACTUAL_NEW_NATIVE_COLD_TWO_PROFILES_FULL_DECLARED_PREFIX_ENERGY_PASS',
             accepted_changed_suffix_days=2, thermal_prefixes=sum(v['thermal_prefixes'] for v in q['contexts'].values()))
    save()
    print(json.dumps({k: v for k, v in q.items() if k != 'contexts'}))
    return q


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--work', type=Path, required=True)
    p.add_argument('--raw', type=Path, required=True)
    a = p.parse_args()
    run(a.work, a.raw)
