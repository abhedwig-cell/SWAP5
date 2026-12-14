"""Real unchanged C publisher failure stages, no physical solver compilation."""
import argparse
import ctypes
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import zipfile
from app.joint_native122.native import prepare_native122, PublicationBarrier122
from app.soil_energy112.original_project import host, identity
from tests.nomacro_science71.git_bytes import git, H
R = Path(__file__).resolve().parents[2]


def run(work, raw, builds):
    assert not git('status', '--porcelain')
    actor = git('rev-parse', 'HEAD').decode().strip()
    q = dict(actual_source=actor, contexts={}, compiler_executions=0, physical_compiler_executions=0,
             model_executions=0, whole_SWAP_energy_qualified=False, excluded_pair_actual_selections=0)
    cache = work / 'science121-retained-energy112-cache-v1'
    cc = Path(shutil.which('gcc')).resolve()
    for opt, build in builds.items():
        library = build / ('publisher122.dll' if os.name == 'nt' else 'publisher122.so')
        command = [str(cc), '-' + opt, '-shared', '-DSWAP5_RESTART_TESTING',
                   *([] if os.name == 'nt' else ['-fPIC']), str(R / 'app/support/restart_publish.c'), '-o', str(library)]
        start = time.perf_counter()
        p = subprocess.run(command, cwd=build, capture_output=True, timeout=30)
        (build / 'compile.stdout').write_bytes(p.stdout)
        (build / 'compile.stderr').write_bytes(p.stderr)
        assert p.returncode == 0
        q['compiler_executions'] += 1
        lib = ctypes.CDLL(str(library))
        real = lib.swap5_restart_publish
        fault = lib.swap5_restart_publish_test
        real.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
        fault.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int]
        real.restype = fault.restype = ctypes.c_int
        binding, project = identity(cache / opt / 'selected', cache / 'application/case', cache / 'application/energy26.dat')
        with zipfile.ZipFile(cache / opt / 'accepted-day2-teacher.zip') as z:
            receipt = json.loads(z.read('checkpoint.json'))['receipt']
        context = dict(compiler_sha256=H(cc.read_bytes()), command=command,
            library_sha256=H(library.read_bytes()), c_source_sha256=H((R / 'app/support/restart_publish.c').read_bytes()), stages={})
        for stage in range(2, 6 if os.name == 'nt' else 7):
            root = raw / (opt + '-stage-' + str(stage))
            root.mkdir()
            pair = prepare_native122(cache / opt / 'day2-teacher-origin', column=1, day=2,
                parent_revision=receipt['revision']-1, clock=project.start_clock+2,
                stocks=receipt['stock_end_cm'], pressure=receipt['pressure_head_cm'],
                solute=receipt['solute_end_mg_cm2'], binding=binding)
            barrier = PublicationBarrier122()
            barrier.prepare(pair)
            barrier.accept(receipt)
            try: barrier.publish(root, lambda src, dst: fault(src, dst, stage))
            except OSError as error: failure = str(error)
            else: raise AssertionError('Expected actual C failure stage ' + str(stage))
            target = root / 'accepted-column-1-day-2.zip'
            assert target.exists() == (stage == 6)
            assert barrier.phase == 'PENDING_PUBLICATION'
            assert not target.with_suffix('.pending').exists()
            actual = barrier.publish(root, real)
            assert actual == target and barrier.phase == 'IDLE'
            with zipfile.ZipFile(actual) as z:
                assert all(z.read(n) == b for n, b in zip(['result.end', 'macro.bin'], pair.bodies))
            context['stages'][str(stage)] = dict(actual_failure=failure,
                replacement_before_failure=stage == 6, same_pair_durably_republished=True,
                pair_sha256=pair.identity, package_sha256=H(actual.read_bytes()), physical_reexecutions=0)
        context['seconds'] = time.perf_counter() - start
        q['contexts'][opt] = context
    q['status'] = 'ACTUAL_C_PUBLISHER_FAILURE_STAGES_AND_SAME_ACCEPTED_PAIR_RETRY_PASS'
    (raw / 'PUBLISHER_FAULTS122.json').write_text(json.dumps(q, indent=2) + '\n')
    print(json.dumps(dict(status=q['status'], stages=sum(len(v['stages']) for v in q['contexts'].values()),
                         compiler_executions=q['compiler_executions'], physical_compiler_executions=0, model_executions=0)))
    return q


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['work', 'raw', 'O0', 'O2']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    run(a.work, a.raw, {'O0': a.O0, 'O2': a.O2})
