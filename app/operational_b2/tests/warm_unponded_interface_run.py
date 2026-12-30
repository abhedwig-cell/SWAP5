"""Frozen common native provider proof; no field or population admission."""
import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('out', type=Path)
    p.add_argument('--donor', type=Path, required=True)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve().parent
    generator = here.parent/'warm_unponded_interface_patch.py'
    spec = importlib.util.spec_from_file_location('warm', generator)
    warm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(warm)
    names = ['mod_phase_energy13.f90', 'mod_pure_water_phase31.f90',
             'mod_b2_surface_phase_pool.f90', 'mod_b2_canopy_interval.f90',
             'mod_b2_phase_canopy.f90', 'mod_b2_canopy_capacity_release.f90',
             'mod_operational_b2_ground_pond.f90', 'mod_b2_phase_trial_bounds.f90',
             'mod_b2_phase_coordinate.f90', 'mod_b2_air_condensate_export.f90',
             'mod_b2_zero_end_phase_throughflow.f90', 'mod_restricted_surface_evaporation.f90',
             'mod_operational_b2_ground_callback.f90']
    donor = args.donor.resolve()
    build = json.loads((donor/'BUILD_OPERATIONAL.json').read_text())
    frozen = {}
    for name in names:
        path = donor/'gnu/source'/name
        assert sha(path) == build['compiled_source_sha256'][name]
        frozen[name] = path.read_bytes()
    report = dict(scope='CONTROLLED_NATIVE_PROVIDER_NOT_FIELD_ADMISSION',
                  donor_source=build.get('source_ref'), donor_build_sha256=sha(donor/'BUILD_OPERATIONAL.json'),
                  generator_sha256=sha(generator), runs=[])
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    env['PATH'] = 'C:/msys64/ucrt64/bin;'+env['PATH']
    for opt in ['O0', 'O2']:
        target = args.out.resolve()/opt
        target.mkdir(exist_ok=False)
        src = target/'source'
        src.mkdir()
        for name, data in frozen.items():
            (src/name).write_bytes(data)
        shutil.copyfile(generator, src/generator.name)
        driver = src/'warm_unponded_interface_driver.f90'
        shutil.copyfile(here/driver.name, driver)
        warm.patch_pool(src/'mod_b2_surface_phase_pool.f90')
        warm.patch_callback(src/'mod_operational_b2_ground_callback.f90')
        shared = src/'mod_b2_shared_surface_energy.f90'
        shutil.copyfile(donor/'gnu/source'/shared.name, shared)
        warm.patch_shared(shared)  # strict binding anchors; provider test excludes Shared.
        exe = target/'warm.exe'
        command = ['C:/msys64/ucrt64/bin/gfortran.exe', '-'+opt, '-std=f2008', '-ffree-line-length-none',
                   '-ffp-contract=off', '-fcheck=all', '-ffpe-trap=invalid,zero,overflow',
                   *[str(src/name) for name in names], str(driver), '-o', str(exe)]
        cp = subprocess.run(command, cwd=target, env=env, capture_output=True, timeout=180)
        (target/'compile.txt').write_bytes(cp.stdout+cp.stderr)
        if cp.returncode:
            raise RuntimeError(cp.stderr.decode(errors='replace'))
        cp = subprocess.run([str(exe)], cwd=target, env=env, capture_output=True, timeout=30)
        (target/'stdout.txt').write_bytes(cp.stdout)
        (target/'stderr.txt').write_bytes(cp.stderr)
        row = dict(opt=opt, command=command, returncode=cp.returncode,
                   sources={q.name: sha(q) for q in src.iterdir()}, exe_sha256=sha(exe))
        report['runs'].append(row)
        (args.out/'CHECKS.json').write_text(json.dumps(report, indent=2)+'\n')
        if cp.returncode:
            raise RuntimeError((cp.stdout+cp.stderr).decode(errors='replace'))
        row['words_sha256'] = sha(target/'words.dat')
    report['status'] = 'PASS_NATIVE_O0_O2'
    report['O0_O2_words_byteexact'] = (args.out/'O0/words.dat').read_bytes() == (args.out/'O2/words.dat').read_bytes()
    (args.out/'CHECKS.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
