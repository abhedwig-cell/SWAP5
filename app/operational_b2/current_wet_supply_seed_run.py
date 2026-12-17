"""Bounded component/default parity gate, not a native field run."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import current_wet_supply_seed_patch as patch
from ground_mixed_current_seed_run import CAPTURE

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--build-root', type=Path, required=True)
    a = ap.parse_args()
    app = Path(__file__).resolve().parent
    cleanup = 'C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py'
    task = '01a27a0c-edd8-7c51-aa55-d41b0ef63f68'
    a.output.mkdir(exist_ok=False)
    subprocess.run(['python', '-B', cleanup, 'protect', '--task', task, '--path', str(a.output)], check=True)
    build = json.loads((a.base / 'BUILD_OPERATIONAL.json').read_text())
    assert build['source_ref'] == '1b989b1bd212bede7d975d8871df5d8fdbd0a1ea'
    names = {p.name for f in ['b2_sources', 'operational_sources'] for p in (a.base / f).glob('*.f90')}
    excluded = {'native_dispatch.f90', 'native_daily_dispatch.f90', 'mod_operational_b2_boundary.f90', 'mod_operational_b2_snow.f90'}
    order = [Path(c[c.index('-c') + 1]).name for c in build['commands']
             if '-c' in c and Path(c[c.index('-c') + 1]).name in names - excluded]
    assert len(order) == 53
    compiler = Path('C:/msys64/ucrt64/bin/gfortran.exe')
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', SWAP_OPERATIONAL_TRACE='0', SWAP_OPERATIONAL_FAILURE_TRACE='0')
    env['PATH'] = str(compiler.parent) + os.pathsep + env['PATH']
    paths = [Path(__file__), Path(patch.__file__), app / 'current_wet_supply_seed_driver.f90',
             app / 'tests/ground_one_newton_driver.f90', app / 'ground_mixed_current_seed_run.py']
    proof = {'scope': 'MANUFACTURED_COUPLED_COMPONENT_SEPARATE_EXACT_CAT_SHADOW_NOT_FIELD_GO',
             'base_source_ref': build['source_ref'], 'base_build_sha256': sha(a.base / 'BUILD_OPERATIONAL.json'),
             'inputs': {p.name: sha(p) for p in paths}, 'variants': {}}
    for opt in ['O0', 'O2']:
        proof['variants'][opt] = {}
        for enabled in [True, False]:
            label = 'candidate' if enabled else 'reference'
            d = a.build_root / (opt + '-' + label)
            d.mkdir(parents=True, exist_ok=False)
            subprocess.run(['python', '-B', cleanup, 'register', '--task', task, '--kind', 'build', '--path', str(d),
                            '--variant', opt, '--source-ref', build['source_ref'], '--recipe',
                            '53 frozen native modern modules; inverse ground chart numerical component/default parity'], check=True)
            src = d / 'source';src.mkdir()
            for name in order:
                shutil.copyfile(a.base / 'gnu/source' / name, src / name)
            shared = src / 'mod_b2_shared_surface_energy.f90'
            if enabled:
                patch.patch_shared(shared)
                s = shared.read_text()
                at = s.index('contains\n', s.index('module mod_b2_shared_surface_energy\n'))
                s = s[:at] + ' integer,public,save::test_liquid_children=0 ! TEST OBSERVATION ONLY\n' + s[at:]
                s=s.replace('test_liquid_children=0','test_supply_points=0,test_supply_children=0')
                anchor=' integer,public,save::test_supply_points=0,test_supply_children=0 ! TEST OBSERVATION ONLY\n'
                assert s.count(anchor)==1;s=s.replace(anchor,anchor+' public::retry_current_wet_supply_seed\n')
                hs=s.index(' subroutine retry_current_wet_supply_seed(');head=s[:hs];body=s[hs:]
                anchor='   call trial_b2_shared_surface(request,point,initial_guess=seed, &\n'
                assert body.count(anchor)==1;body=body.replace(anchor,'   test_supply_points=test_supply_points+1\n'+anchor)
                anchor='   call trial_b2_shared_surface(request,child,initial_guess=seed, &\n'
                assert body.count(anchor)==1;body=body.replace(anchor,'   test_supply_children=test_supply_children+1\n'+anchor)
                s=head+body
                shared.write_text(s)
            flags = ['-' + opt, '-std=f2008', '-ffree-line-length-none', '-ffp-contract=off', '-fcheck=all',
                     '-ffpe-trap=invalid,zero,overflow']
            command = [str(compiler), *flags, '-c', *[str(src / n) for n in order]]
            p = subprocess.run(command, cwd=d, capture_output=True, timeout=300, env=env)
            (d / 'compile.stderr').write_bytes(p.stderr)
            if p.returncode:
                raise RuntimeError(p.stderr.decode(errors='replace'))
            out = a.output / (opt + '-' + label);out.mkdir()
            normal = (app / 'tests/ground_one_newton_driver.f90').read_text()
            normal = normal.replace(' p%phase%available=.true.',
                " open(91,file='physical.dat',access='stream',form='unformatted',status='replace')\n p%phase%available=.true.", 1)
            lines = []
            for line in normal.splitlines():
                lines.append(line)
                if 'call trial_operational_ground_one_newton(' in line:
                    lines.append(' call capture(y,ground,canopy)')
            normal = ('\n'.join(lines) + '\n').replace('end program', ' close(91)\ncontains\n' + CAPTURE + '\nend program', 1)
            (src / 'normal.f90').write_text(normal)
            objects = [str(d / Path(n).with_suffix('.o').name) for n in order]
            def run(driver, name):
                exe = d / (name + '.exe')
                cmd = [str(compiler), *flags, '-I' + str(d), str(driver), *objects, '-o', str(exe)]
                p = subprocess.run(cmd, cwd=d, capture_output=True, timeout=90, env=env)
                (d / (name + '-link.stderr')).write_bytes(p.stderr)
                if p.returncode:
                    raise RuntimeError(p.stderr.decode(errors='replace'))
                p = subprocess.run([str(exe)], cwd=out, capture_output=True, timeout=90, env=env)
                (out / (name + '.stdout')).write_bytes(p.stdout);(out / (name + '.stderr')).write_bytes(p.stderr)
                if p.returncode:
                    raise RuntimeError(p.stdout.decode() + p.stderr.decode())
                return sha(exe)
            normal_exe = run(src / 'normal.f90', 'normal')
            result = {'source_sha256': {n: sha(src / n) for n in order}, 'normal_exe_sha256': normal_exe,
                      'normal_physical_sha256': sha(out / 'physical.dat'), 'normal_physical_bytes': (out / 'physical.dat').stat().st_size}
            if enabled:
                normal_on=normal.replace(' r%experimental_enabled=.true.;', ' r%operational_wet_supply_seed_retry=.true.\n r%experimental_enabled=.true.;')
                assert normal_on!=normal
                (src/'normal_on.f90').write_text(normal_on)
                result['normal_on_exe_sha256']=run(src/'normal_on.f90','normal_on')
                result['normal_on_physical_sha256']=sha(out/'physical.dat')
                assert result['normal_on_physical_sha256']==result['normal_physical_sha256']
                result['component_exe_sha256'] = run(app / 'current_wet_supply_seed_driver.f90', 'component')
                result['component_stdout_sha256'] = sha(out / 'component.stdout')
            proof['variants'][opt][label] = result
            (a.output / 'RECEIPT.json').write_text(json.dumps(proof, indent=2))
        assert proof['variants'][opt]['reference']['normal_physical_sha256'] == proof['variants'][opt]['candidate']['normal_physical_sha256']
    assert proof['inputs'] == {p.name: sha(p) for p in paths}
    proof['component_stdout_wordexact'] = proof['variants']['O0']['candidate']['component_stdout_sha256'] == proof['variants']['O2']['candidate']['component_stdout_sha256']
    assert proof['component_stdout_wordexact']
    proof['status'] = 'PASS'
    (a.output / 'RECEIPT.json').write_text(json.dumps(proof, indent=2))
    print(json.dumps({'status': 'PASS', 'receipt': str(a.output / 'RECEIPT.json')}))

if __name__ == '__main__':
    main()
