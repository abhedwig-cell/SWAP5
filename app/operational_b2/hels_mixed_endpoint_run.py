"""Captured public native ground-pool endpoints; no atmospheric/field solve."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--build-root', type=Path, required=True)
    args = ap.parse_args()
    app = Path(__file__).resolve().parent
    cleanup = Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py')
    task = '01a27a0c-edd8-7c51-aa55-d41b0ef63f68'
    args.output.mkdir(exist_ok=False)
    subprocess.run(['python', '-B', str(cleanup), 'protect', '--task', task, '--path', str(args.output)], check=True)
    build = json.loads((args.base / 'BUILD_OPERATIONAL.json').read_text())
    assert build['source_ref'] == '75251765453ffcb4e8cb7d9921934d876ffdc88a'
    names = ['mod_phase_energy13', 'mod_pure_water_phase31', 'mod_b2_surface_phase_pool',
             'mod_b2_canopy_capacity_release', 'mod_operational_b2_ground_pond',
             'mod_b2_phase_trial_bounds', 'mod_b2_phase_coordinate', 'mod_b2_air_condensate_export']
    sources = {n: args.base / 'gnu/source' / (n + '.f90') for n in names}
    compiler = Path('C:/msys64/ucrt64/bin/gfortran.exe')
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    env['PATH'] = str(compiler.parent) + os.pathsep + env['PATH']
    proof = {'scope': 'CAPTURED_HELS752_FIXED_GROUND_MIXED_CHART_COMPONENT_NOT_GLOBAL_ROOT_OR_FIELD_GO',
             'base_source_ref': build['source_ref'], 'base_exe_sha256': build['executable_sha256'],
             'base_build_sha256': sha(args.base / 'BUILD_OPERATIONAL.json'),
             'sources': {n: sha(p) for n, p in sources.items()},
             'driver_sha256': sha(app / 'hels_mixed_endpoint_driver.f90'),
             'runner_sha256': sha(Path(__file__)), 'variants': {}}
    for opt in ['O0', 'O2']:
        d = args.build_root / opt
        d.mkdir(parents=True, exist_ok=False)
        subprocess.run(['python', '-B', str(cleanup), 'register', '--task', task, '--kind', 'build',
                        '--path', str(d), '--variant', opt, '--source-ref', build['source_ref'],
                        '--recipe', 'Eight unchanged frozen native modules; captured Hels mixed-chart endpoints'], check=True)
        flags = ['-' + opt, '-std=f2008', '-ffree-line-length-none', '-ffp-contract=off',
                 '-fcheck=all', '-ffpe-trap=invalid,zero,overflow']
        commands = []
        for n in names:
            shutil.copyfile(sources[n], d / (n + '.f90'))
            commands.append([str(compiler), *flags, '-I' + str(d), '-J' + str(d), '-c',
                             str(d / (n + '.f90')), '-o', str(d / (n + '.o'))])
        exe = d / 'endpoints.exe'
        commands.append([str(compiler), *flags, '-I' + str(d), str(app / 'hels_mixed_endpoint_driver.f90'),
                         *[str(d / (n + '.o')) for n in names], '-o', str(exe)])
        for command in commands:
            p = subprocess.run(command, cwd=d, env=env, capture_output=True, timeout=120)
            with (d / 'compile.log').open('ab') as log:
                log.write(p.stdout + p.stderr)
            if p.returncode:
                raise RuntimeError(p.stderr.decode(errors='replace'))
        out = args.output / opt
        out.mkdir()
        p = subprocess.run([str(exe)], cwd=out, env=env, capture_output=True, timeout=30)
        (out / 'stdout.txt').write_bytes(p.stdout)
        (out / 'stderr.txt').write_bytes(p.stderr)
        proof['variants'][opt] = {'returncode': p.returncode, 'exe_sha256': sha(exe),
                                  'stdout_sha256': sha(out / 'stdout.txt'),
                                  'physical_sha256': sha(out / 'physical.dat'), 'commands': commands}
        (args.output / 'RECEIPT.json').write_text(json.dumps(proof, indent=2))
        if p.returncode:
            raise RuntimeError(p.stdout.decode() + p.stderr.decode())
    proof['stdout_wordexact'] = proof['variants']['O0']['stdout_sha256'] == proof['variants']['O2']['stdout_sha256']
    proof['physical_wordexact'] = proof['variants']['O0']['physical_sha256'] == proof['variants']['O2']['physical_sha256']
    assert proof['stdout_wordexact'] and proof['physical_wordexact']
    assert all(sha(p) == proof['sources'][n] for n, p in sources.items())
    proof['status'] = 'PASS'
    (args.output / 'RECEIPT.json').write_text(json.dumps(proof, indent=2))
    print(json.dumps({k: v for k, v in proof.items() if k != 'variants'}, indent=2))

if __name__ == '__main__':
    main()
