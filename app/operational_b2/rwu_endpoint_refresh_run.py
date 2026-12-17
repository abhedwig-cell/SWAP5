"""Captured native root-state component, native initialization ONLY, no field."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

import rwu_endpoint_refresh_patch as patch


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def once(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b, 1)


def instrument(s):
    a = '   contains\n'
    s = once(s, a, '   public::RWU_micro,test_branch,test_refreshes,test_selected_xp,test_last_fun_arg\n   integer::test_branch=0,test_refreshes=0\n   real(8)::test_selected_xp=0,test_last_fun_arg=0\n' + a)
    s = once(s, '   if (dabs(fxp1) < Tol_2) then\n', '   if (dabs(fxp1) < Tol_2) then\n      test_branch=1\n')
    s = once(s, '   else if (dabs(fxp2) < Tol_2) then\n', '   else if (dabs(fxp2) < Tol_2) then\n      test_branch=2\n')
    s = once(s, '      xp  = zbrend2(myFun, xp1, xp2, fxp1, fxp2, Tol_2)\n', '      test_branch=3\n      xp  = zbrend2(myFun, xp1, xp2, fxp1, fxp2, Tol_2)\n')
    s = once(s, '   ! Final calculations: set return variables \n', '   test_selected_xp=xp\n   ! Final calculations: set return variables \n')
    a = 'if (iMicro == 1) then\n   ! initial guess\n'
    s = once(s, a, 'test_last_fun_arg=xp\n' + a)
    s = s.replace('      if(operational_rwu_endpoint_refresh_enabled())fxp=myFun(xp)\n', '      if(operational_rwu_endpoint_refresh_enabled())then\n       test_refreshes=test_refreshes+1\n       fxp=myFun(xp)\n      endif\n')
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--witness', type=Path, required=True)
    ap.add_argument('--case', type=Path, required=True)
    a = ap.parse_args()
    app = Path(__file__).resolve().parent
    root = a.output.resolve();root.mkdir(exist_ok=True)
    build = json.loads((a.base / 'BUILD_OPERATIONAL.json').read_text())
    cmd = next(c for c in build['commands'] if '-c' in c and Path(c[c.index('-c') + 1]).name.lower() == 'rwu_micro.f90')
    original = Path(cmd[cmd.index('-c') + 1])
    objects = [Path(s.strip('"')) for s in (a.base / 'link_objects.rsp').read_text().splitlines() if s.strip()]
    retained = [p for p in objects if p.name.lower() not in ['rwu_micro.o', 'swap_main.o']]
    retained_sha = {str(p): sha(p) for p in retained}
    lines = (a.witness / 'ON/stdout.txt').read_text().splitlines()
    def vector(i, tag, preceding=True):
        if preceding:
            line = next(l for l in reversed(lines[max(0, i - 35):i]) if tag in l)
        else:
            line = next(l for l in lines[i:i + 5] if tag in l)
        return [float(v) for v in line.split()[1:]]
    ib = 65709 - 1;il = 65798 - 1
    assert 'KALM74_OPERANDS_RWU potential_cm_day' in lines[ib] and 'KALM74_OPERANDS_RWU potential_cm_day' in lines[il]
    heads = vector(ib, 'RWU74_NATIVE_H');n = len(heads)
    data = [str(n), ' '.join(map(repr, heads)), ' '.join(map(repr, vector(ib, 'RWU74_LRV'))),
            ' '.join(map(repr, vector(ib, 'RWU74_ALPTOT'))),
            ' '.join(map(repr, vector(ib, 'KALM74_OPERANDS_ROOT_DONOR', False)[:n])),
            repr(float(lines[ib].split()[-6])) + ' ' + repr(float(lines[il].split()[-6])),
            ' '.join(map(repr, vector(ib, 'KALM74_OPERANDS_ROOT_SINK', False)[:n])),
            ' '.join(map(repr, vector(il, 'KALM74_OPERANDS_ROOT_SINK', False)[:n]))]
    captured = '\n'.join(data) + '\n'
    (root / 'captured.in').write_text(captured)
    inputs = json.loads((a.case / 'input_manifest.json').read_text())['input_sha256']
    compiler = build['compiler'];env = os.environ.copy();env['PATH'] = 'C:/msys64/ucrt64/bin;' + env['PATH']
    report = {'scope': 'NATIVE_INIT_ONLY_CAPTURED_RWU_COMPONENT_NOT_FIELD_GO', 'base_source_ref': build['source_ref'],
              'base_receipt_sha256': sha(a.base / 'BUILD_OPERATIONAL.json'), 'captured_sha256': sha(root / 'captured.in'),
              'witness_receipt_sha256': sha(a.witness / 'RECEIPT.json'), 'inputs_sha256': inputs, 'variants': {}}
    for opt in ['O0', 'O2']:
        report['variants'][opt] = {}
        for variant in ['reference', 'candidate']:
            d = root / (opt + '-' + variant);d.mkdir(exist_ok=True)
            source = d / original.name;shutil.copyfile(original, source)
            if variant == 'candidate':patch.patch_rwu(source)
            production_sha = sha(source);source.write_text(instrument(source.read_text()))
            compile_cmd = list(cmd);compile_cmd[compile_cmd.index('-O2')] = '-' + opt
            compile_cmd[compile_cmd.index('-J') + 1] = str(d)
            compile_cmd[compile_cmd.index('-c') + 1] = str(source)
            compile_cmd[compile_cmd.index('-o') + 1] = str(d / 'root.o')
            compile_cmd[1:1] = ['-I', str(d)]
            def run(command, label, cwd=d, mode_env=None, timeout=120):
                cp = subprocess.run(command, cwd=cwd, env=mode_env or env, capture_output=True, timeout=timeout)
                (cwd / (label + '.stdout')).write_bytes(cp.stdout);(cwd / (label + '.stderr')).write_bytes(cp.stderr)
                cp.check_returncode()
            run(compile_cmd, 'compile')
            rsp = d / 'objects.rsp';rsp.write_text('\n'.join('"' + str(p).replace('\\', '/') + '"' for p in retained) + '\n')
            flags = ['-' + opt, '-ffree-line-length-none', '-I', str(d), '-I', str(a.base / 'gnu')]
            exe = d / 'component.exe'
            run([compiler, *flags, str(app / 'rwu_endpoint_refresh_driver.f90'), str(d / 'root.o'), '@' + str(rsp), '-o', str(exe)], 'link')
            for mode in ['OFF', 'ON'] if variant == 'candidate' else ['OFF']:
                raw = d / mode;raw.mkdir(exist_ok=True)
                for name, digest in inputs.items():
                    assert sha(a.case / name) == digest;shutil.copyfile(a.case / name, raw / name)
                (raw / 'captured.in').write_text(captured)
                child = dict(env);child['SWAP_OPERATIONAL_B2'] = '1' if mode == 'ON' else '0'
                run([str(exe)], 'native', cwd=raw, mode_env=child, timeout=30)
                text = (raw / 'native.stdout').read_text()
                report['variants'][opt][variant + '-' + mode] = {'physical_sha256': sha(raw / 'physical.dat'), 'stdout': text,
                                                               'production_source_sha256': production_sha}
                if mode == 'OFF':
                    diffs = [float(l.split()[-1]) for l in text.splitlines() if 'CAPTURED_SINK_MAXDIFF' in l]
                    assert len(diffs) == 2 and max(diffs) == 0, ('fixture must reproduce actual native pair', diffs)
        assert report['variants'][opt]['reference-OFF']['physical_sha256'] == report['variants'][opt]['candidate-OFF']['physical_sha256']
        # Exact production getter, isolated scalar policy test: no native state.
        g = root / ('getter-' + opt);g.mkdir(exist_ok=True)
        f = g / 'getter.f90'
        f.write_text('module mode_owner\ncontains\n' + patch.GETTER + 'end module\nprogram mode_test\nuse mode_owner\nprint *,operational_rwu_endpoint_refresh_enabled(),operational_rwu_endpoint_refresh_enabled()\nend program\n')
        cp = subprocess.run([compiler, '-' + opt, '-ffree-line-length-none', str(f), '-o', str(g / 'getter.exe')], cwd=g, env=env, capture_output=True, timeout=30)
        cp.check_returncode()
        for value, expected in [(None, False), ('0', False), ('1', True), ('bad', False), ('1' + 40 * ' ', False)]:
            child = dict(env);child.pop('SWAP_OPERATIONAL_B2', None)
            if value is not None:child['SWAP_OPERATIONAL_B2'] = value
            cp = subprocess.run([str(g / 'getter.exe')], cwd=g, env=child, capture_output=True, timeout=10)
            cp.check_returncode();assert cp.stdout.decode().split() == [str(expected)[0], str(expected)[0]]
        report['variants'][opt]['getter_negative_guards'] = 'PASS absent/0/1/bad/truncated-char32; repeated-call stable'
    assert retained_sha == {str(p): sha(p) for p in retained}
    report['status'] = 'PASS'
    (root / 'RECEIPT.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'status': 'PASS', 'receipt': str(root / 'RECEIPT.json')}))


if __name__ == '__main__':main()
