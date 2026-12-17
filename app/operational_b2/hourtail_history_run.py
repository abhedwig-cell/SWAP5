"""Actual generated native TC3/TC5 chain; no field or physics kernel runs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

import hourtail_history_patch as patch


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args()
    root = a.output.resolve()
    root.mkdir(exist_ok=True)
    app = Path(__file__).resolve().parent
    b = json.loads((a.base / 'BUILD_OPERATIONAL.json').read_text())
    originals = {}
    for c in b['commands']:
        if '-c' in c:
            name = Path(c[c.index('-c') + 1]).name.lower()
            if name in ['timecontrol.f90', 'native_dispatch.f90']:
                originals[name] = c
    objects = [Path(s.strip().strip('"')) for s in (a.base / 'link_objects.rsp').read_text().splitlines() if s.strip()]
    retained = [p for p in objects if p.name.lower() not in ['timecontrol.o', 'native_dispatch.o', 'swap_main.o']]
    retained_sha = {str(p): sha(p) for p in retained}
    report = {'scope': 'NATIVE_TIMESTEP_COMPONENT_NOT_FIELD_GO', 'base_source_ref': b['source_ref'],
              'base_receipt_sha256': sha(a.base / 'BUILD_OPERATIONAL.json'), 'variants': {},
              'inputs': {n: sha(app / n) for n in ['hourtail_history_run.py', 'hourtail_history_patch.py', 'hourtail_history_driver.f90', 'mod_operational_b2_hourtail_history.f90']}}
    compiler = Path('C:/msys64/ucrt64/bin/gfortran.exe')
    env = os.environ.copy()
    env['PATH'] = str(compiler.parent) + os.pathsep + env['PATH']
    for opt in ['O0', 'O2']:
        d = root / opt
        d.mkdir(exist_ok=True)
        src = d / 'source'
        src.mkdir(exist_ok=True)
        for n in originals:
            shutil.copyfile(Path(originals[n][originals[n].index('-c') + 1]), src / n)
        shutil.copyfile(app / 'mod_operational_b2_hourtail_history.f90', src / 'mod_operational_b2_hourtail_history.f90')
        def run(cmd, label, timeout=120):
            cp = subprocess.run(cmd, cwd=d, capture_output=True, timeout=timeout, env=env)
            (d / (label + '.stdout')).write_bytes(cp.stdout)
            (d / (label + '.stderr')).write_bytes(cp.stderr)
            cp.check_returncode()
        flags = ['-' + opt, '-ffree-line-length-none', '-ffp-contract=off', '-fcheck=all', '-ffpe-trap=invalid,zero,overflow', '-I', str(a.base / 'gnu'), '-J', str(d)]
        run([str(compiler), *flags, '-c', str(src / 'mod_operational_b2_hourtail_history.f90')], 'history')
        def compile_native(name):
            cmd = list(originals[name])
            cmd[cmd.index('-O2')] = '-' + opt
            cmd[cmd.index('-c') + 1] = str(src / name)
            cmd[cmd.index('-o') + 1] = str(d / (Path(name).stem + '.o'))
            cmd[cmd.index('-J') + 1] = str(d)
            cmd[1:1] = ['-I', str(d), '-ffp-contract=off', '-fcheck=all']
            run(cmd, Path(name).stem + '-compile')
        # Native OFF reference: same original TC3 object, no history hooks.
        compile_native('timecontrol.f90')
        patch.patch_dispatch(src / 'native_dispatch.f90', enabled=True)
        patch.patch_timecontrol(src / 'timecontrol.f90')
        dispatch = (src / 'native_dispatch.f90').read_text()
        start = dispatch.index(' hourtail_proposal_dt=dt\n')
        end = dispatch.index('\n', dispatch.index(' call observe_hourtail_clip(', start)) + 1
        cap = dispatch[start:end]
        assert cap.count('dt=min(dt,(sum(met(1:2,index))-clock)/86400d0)') == 1
        caproutine = ''' subroutine generated_hour_cap(dt,t1900,met,clock,index)
  real(real64),intent(inout)::dt
  real(real64),intent(in)::t1900,met(:,:),clock
  integer,intent(in)::index
  real(real64)::hourtail_proposal_dt
''' + cap + ' end subroutine\n'
        driver = src / 'driver.f90'
        driver.write_text((app / 'hourtail_history_driver.f90').read_text().replace(' ! GENERATED_HOUR_CAP_SUBROUTINE', caproutine))
        rsp = d / 'retained.rsp'
        rsp.write_text('\n'.join('"' + str(p).replace('\\', '/') + '"' for p in retained) + '\n')
        def link(label):
            run([str(compiler), *flags, str(driver), str(d / 'mod_operational_b2_hourtail_history.o'), str(d / 'timecontrol.o'), str(d / 'native_dispatch.o'), '@' + str(rsp), '-o', str(d / (label + '.exe'))], label + '-link')
        # Actual patched Dispatch is compiled and linked, not merely inspected.
        compile_native('native_dispatch.f90')
        link('reference')
        run([str(d / 'reference.exe'), 'OFF'], 'reference-off', 30)
        reference_sha = sha(d / 'off.dat')
        compile_native('timecontrol.f90')
        link('candidate')
        run([str(d / 'candidate.exe'), 'OFF'], 'candidate-off', 30)
        assert reference_sha == sha(d / 'off.dat')
        run([str(d / 'candidate.exe')], 'candidate-chain', 30)
        assert retained_sha == {str(p): sha(p) for p in retained}
        report['variants'][opt] = {'off_native_state_sha256': reference_sha, 'off_byteexact': True,
                                   'native_chain_stdout_sha256': sha(d / 'candidate-chain.stdout'),
                                   'generated_source_sha256': {p.name: sha(p) for p in src.iterdir()},
                                   'retained_native_objects_unchanged': len(retained)}
    report['status'] = 'PASS'
    (root / 'RECEIPT.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'status': 'PASS', 'receipt': str(root / 'RECEIPT.json')}))


if __name__ == '__main__':
    main()
