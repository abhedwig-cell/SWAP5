"""Native-global daily I/O lineage gate; no field or full-column physics claim."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    parser.add_argument('--native-connected', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    native = args.native_connected.resolve()
    source = Path(__file__).resolve().parents[1]
    repo = source.parents[1]
    compiler = Path(r'C:\msys64\ucrt64\bin\gfortran.exe')
    files = [source / 'mod_operational_b2_step_output.f90',
             source / 'mod_operational_b2_snow.f90', source / 'mod_operational_b2_daily_output.f90',
             repo / 'src/process/mod_b2_canopy_capacity_release.f90',
             source / 'mod_operational_b2_capacity_event.f90', source / 'native_daily_dispatch.f90',
             source / 'native_dispatch.f90',
             source / 'tests/native_daily_driver.f90']
    excluded = {p.stem.lower() + '.o' for p in files} | {'swap_main.o'}
    objects = sorted(p for p in native.glob('*.o') if p.name.lower() not in excluded)
    assert len(objects) >= 215
    env = dict(os.environ, OMP_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1', SWAP_OPERATIONAL_B2='1')
    env['PATH'] = str(compiler.parent) + os.pathsep + env['PATH']
    receipt = {'scope': 'NATIVE_GLOBAL_IO_LINEAGE_ONLY_NOT_FIELD_OR_FULL_COLUMN',
               'compiler_sha256': sha(compiler), 'runner_sha256': sha(Path(__file__)),
               'source_sha256': {str(p): sha(p) for p in files},
               'linked_object_sha256': {str(p): sha(p) for p in objects}, 'runs': []}
    (out / 'objects.rsp').write_text('\n'.join('"' + p.as_posix() + '"' for p in objects))
    for opt in ('O0', 'O2'):
        compiled = []
        for p in files:
            obj = out / (p.stem + '.o')
            command = [str(compiler), '-' + opt, '-fcheck=all', '-ffree-line-length-none',
                       '-I' + str(out), '-I' + str(native), '-J' + str(out), '-c', str(p), '-o', str(obj)]
            cp = subprocess.run(command, cwd=out, env=env, capture_output=True, text=True)
            assert cp.returncode == 0, cp.stderr
            compiled.append(obj)
        exe = out / ('daily_' + opt + '.exe')
        cp = subprocess.run([str(compiler)] + list(map(str, compiled)) + ['@objects.rsp', '-o', str(exe)],
                            cwd=out, env=env, capture_output=True, text=True)
        assert cp.returncode == 0, cp.stderr
        for scenario in ('normal', 'duplicate'):
            case = out / (opt + '-' + scenario)
            case.mkdir(exist_ok=True)
            assert not (case / 'operational_b2_daily.csv').exists(), 'Use a fresh allocated test directory'
            cp = subprocess.run([str(exe), scenario], cwd=case, env=env,
                                capture_output=True, text=True, timeout=30)
            item = {'optimization': opt, 'scenario': scenario, 'executable_sha256': sha(exe),
                    'returncode': cp.returncode, 'stdout': cp.stdout, 'stderr': cp.stderr}
            receipt['runs'].append(item)
            if scenario == 'duplicate':
                assert cp.returncode != 0 and 'duplicate step acceptance' in cp.stderr, item
            else:
                assert cp.returncode == 0, item
                path = case / 'operational_b2_daily.csv'
                with path.open(newline='') as f:
                    rows = list(csv.DictReader(line for line in f if not line.startswith('#')))
                assert len(rows) == 2
                for i, row in enumerate(rows, 1):
                    assert int(row['day_index']) == i
                    assert float(row['clock_start_s']) == (i - 1) * 86400
                    assert float(row['clock_end_s']) == i * 86400
                    assert float(row['surface_ET_net_mm']) == 0
                    assert abs(float(row['whole_water_mm_max_abs'])) < 1e-10
                assert int(rows[0]['accepted_steps']) == 2
                assert int(rows[1]['accepted_steps']) == 1
                assert abs(float(rows[0]['capacity_release_liquid_mm']) - .6) < 1e-15
                assert abs(float(rows[0]['canopy_liquid_mm_begin']) - 1) < 1e-15
                assert abs(float(rows[0]['canopy_liquid_mm_end']) - .4) < 1e-15
                assert abs(float(rows[0]['native_pond_mm_end']) - .6) < 1e-15
                assert rows[1]['canopy_liquid_mm_begin'] == rows[0]['canopy_liquid_mm_end']
                assert rows[1]['native_pond_mm_begin'] == rows[0]['native_pond_mm_end']
                item['daily_sha256'] = sha(path)
                item['daily_rows'] = len(rows)
            (out / 'NATIVE_DAILY_TEST.json').write_text(json.dumps(receipt, indent=2))
            print(json.dumps({k: item[k] for k in ('optimization', 'scenario', 'returncode')}))


if __name__ == '__main__':
    main()
