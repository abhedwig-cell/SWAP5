"""Paired component control on an immutable connected donor; not field admission."""
import argparse, hashlib, importlib.util, json, os, shutil, subprocess
from pathlib import Path


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('out', type=Path)
    p.add_argument('--donor-gnu', type=Path, required=True)
    a = p.parse_args()
    out = a.out.resolve(); out.mkdir(exist_ok=False)
    donor = a.donor_gnu.resolve(); app = Path(__file__).resolve().parents[1]
    shutil.copyfile(donor/'source/mod_b2_shared_surface_energy.f90', out/'reference.f90')
    shutil.copyfile(out/'reference.f90', out/'candidate.f90')
    spec = importlib.util.spec_from_file_location('composed', app/'composed_dry_air_retry_patch.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.patch_shared(out/'candidate.f90')
    shutil.copyfile(app/'tests/composed_dry_air_driver.f90', out/'driver.f90')
    objects = sorted(q for q in donor.glob('*.o') if q.name not in ['mod_b2_shared_surface_energy.o', 'swap_main.o'])
    (out/'components.rsp').write_text('\n'.join('"'+q.as_posix()+'"' for q in objects))
    fc = Path('C:/msys64/ucrt64/bin/gfortran.exe')
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1'); env['PATH'] = str(fc.parent)+os.pathsep+env['PATH']
    rows = []
    for opt in ['O0', 'O2']:
        for variant in ['reference', 'candidate']:
            run = out/(opt+'-'+variant); run.mkdir()
            commands = [
                [str(fc), '-'+opt, '-ffree-line-length-none', '-fcheck=all', '-I'+str(donor), '-J'+str(run),
                 '-c', str(out/(variant+'.f90')), '-o', str(run/'shared.o')],
                [str(fc), '-'+opt, '-ffree-line-length-none', '-fcheck=all', '-I'+str(run), '-I'+str(donor),
                 str(out/'driver.f90'), str(run/'shared.o'), '@'+str(out/'components.rsp'), '-o', str(run/'test.exe')]]
            for command in commands:
                cp = subprocess.run(command, cwd=run, env=env, capture_output=True, text=True, timeout=300)
                assert cp.returncode == 0, cp.stderr
            cp = subprocess.run([str(run/'test.exe')], cwd=run, env=env, capture_output=True, text=True, timeout=60)
            (run/'stdout.txt').write_text(cp.stdout); (run/'stderr.txt').write_text(cp.stderr)
            assert cp.returncode == 0, cp.stderr
            target = next(x for x in cp.stdout.splitlines() if 'COMPOSED_COMPONENT' in x)
            assert target.split()[1] == ('T' if variant == 'candidate' else 'F'), target
            rows.append(dict(opt=opt, variant=variant, returncode=cp.returncode, target=target,
                             physical_sha256=sha(run/'physical.dat'), executable_sha256=sha(run/'test.exe')))
        assert rows[-1]['physical_sha256'] == rows[-2]['physical_sha256'], 'ordinary/default words changed'
    receipt = dict(scope='NATIVE_COMPONENT_NOT_ACTUAL_BRAT_PACKET_OR_POPULATION_GO', runs=rows,
                   source_sha256={q.name:sha(q) for q in out.glob('*.f90')},
                   donor_object_sha256={str(q):sha(q) for q in objects})
    (out/'CHECKS.json').write_text(json.dumps(receipt, indent=2)+'\n')


if __name__ == '__main__':
    main()
