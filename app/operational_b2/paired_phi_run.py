"""Bounded native module word proof and optional ONE healthy-day pair, no full run."""
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
import paired_phi_patch as patch

APP = Path(__file__).resolve().parent
NAME = 'mod_b2_atmospheric_transfer'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write(p, value):
    p.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def command(argv, cwd, label):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    env['PATH'] = 'C:/msys64/ucrt64/bin;' + env['PATH']
    cp = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, timeout=120)
    (cwd / (label + '.stdout')).write_bytes(cp.stdout)
    (cwd / (label + '.stderr')).write_bytes(cp.stderr)
    if cp.returncode:
        raise RuntimeError((label, cp.returncode, cp.stderr[-2200:]))
    return cp.stdout.decode(errors='replace')


def components(base, allocated, proof):
    b = json.loads((base / 'BUILD_OPERATIONAL.json').read_text())
    src = base / 'gnu/source' / (NAME + '.f90')
    compiler = b['compiler']
    r = dict(scope='NATIVE_PAIRED_PHI_COMMON_SUBEXPRESSION_ONLY_NOT_FIELD_GO',
             source_ref=b['source_ref'], base_build_sha256=sha(base/'BUILD_OPERATIONAL.json'),
             original_source_sha256=sha(src), sources={n: sha(APP/n) for n in
             ['paired_phi_patch.py', 'paired_phi_driver.f90', 'paired_phi_run.py']}, runs={})
    for opt in ['O0', 'O2']:
        variants = {}
        for variant in ['old', 'new']:
            d = allocated / (opt + '-' + variant)
            d.mkdir()
            path = d / src.name
            shutil.copyfile(src, path)
            original = sha(path)
            patch.patch_transfer(path)
            assert sha(path) == original
            if variant == 'new':
                patch.patch_transfer(path, enabled=True)
                before = sha(path)
                try:
                    patch.patch_transfer(path, enabled=True)
                    raise AssertionError('duplicate accepted')
                except ValueError:
                    assert sha(path) == before
            post = path.read_bytes()
            flags = ['-' + opt, '-ffree-line-length-none', '-fcheck=all', '-J', str(d), '-I', str(d)]
            command([compiler, *flags, '-c', str(path), '-o', str(d/'production.o')], d, 'production')
            abi = sha(d/(NAME + '.mod'))
            # Test-only visibility, identical on both copies. Production export
            # bytes were compiled/hashed above and remain separate from this.
            text = path.read_text().replace('contains\n', ' public::phi,log_integrals,at_stability\ncontains\n', 1)
            path.write_text(text)
            command([compiler, *flags, '-c', str(path), '-o', str(d/'unit.o')], d, 'unit')
            exe = d / 'unit.exe'
            command([compiler, *flags, str(APP/'paired_phi_driver.f90'), str(d/'unit.o'), '-o', str(exe)], d, 'driver')
            stdout = command([str(exe), 'bench'], d, 'words')
            # Also exercise the existing actual-anchor/native root regression.
            root = d / 'root.exe'
            command([compiler, *flags, str(APP/'transfer_root_continuation_driver.f90'), str(d/'unit.o'), '-o', str(root)], d, 'root-driver')
            root_stdout = command([str(root)], d, 'root')
            variants[variant] = dict(production_source_sha256=hashlib.sha256(post).hexdigest(),
                                    module_sha256=abi, payload_sha256=sha(d/'words.dat'),
                                    payload_bytes=(d/'words.dat').stat().st_size,
                                    stdout=stdout, root_stdout=root_stdout)
        assert variants['old']['module_sha256'] == variants['new']['module_sha256']
        assert variants['old']['payload_sha256'] == variants['new']['payload_sha256']
        assert variants['old']['root_stdout'] == variants['new']['root_stdout']
        r['runs'][opt] = variants
        write(proof/'COMPONENT.json', r)
    r['status'] = 'PASS_COMPONENT_ONLY'
    write(proof/'COMPONENT.json', r)
    return r


def field_pair(base, allocated, proof, config):
    component = json.loads((proof/'COMPONENT.json').read_text())
    assert component['status'] == 'PASS_COMPONENT_ONLY'
    assert component['sources'] == {n: sha(APP/n) for n in component['sources']}
    b = json.loads((base/'BUILD_OPERATIONAL.json').read_text())
    assert sha(base/'BUILD_OPERATIONAL.json') == component['base_build_sha256']
    assert sha(b['executable']) == b['executable_sha256']
    c = json.loads(config.read_text())
    assert c['source_ref'] == b['source_ref']
    assert c['executable']['sha256'] == b['executable_sha256']
    case = next(x for x in c['cases'] if x['cell_id'] == 'lemvig_4204_3702')
    objects = [Path(x.strip('"')) for x in (base/'link_objects.rsp').read_text().splitlines() if x.strip()]
    original_objects = {str(p): sha(p) for p in objects}
    d = allocated/'native';d.mkdir()
    source = d/(NAME+'.f90')
    old_command = next(x for x in b['commands'] if '-c' in x and Path(x[x.index('-c')+1]).name == source.name)
    shutil.copyfile(old_command[old_command.index('-c')+1], source)
    patch.patch_transfer(source, enabled=True)
    cc = list(old_command)
    cc[cc.index('-c')+1] = str(source)
    cc[cc.index('-o')+1] = str(d/(NAME+'.o'))
    cc[cc.index('-J')+1] = str(d)
    command(cc, d, 'native-compile')
    assert sha(d/(NAME+'.mod')) == sha(base/'gnu'/(NAME+'.mod'))
    rewritten = [d/p.name if p.name == NAME+'.o' else p for p in objects]
    assert sum(a != z for a, z in zip(objects, rewritten)) == 1
    rsp = d/'objects.rsp';rsp.write_text('\n'.join('"'+p.as_posix()+'"' for p in rewritten)+'\n')
    exe = d/'paired.exe'
    command([b['compiler'], '@'+str(rsp), '-o', str(exe)], d, 'native-link')
    r = dict(scope='ONE_BARE_HEALTHY_DAY_PAIR_NOT_FULLCELL_OR_POPULATION_SPEED',
             base_build_sha256=sha(base/'BUILD_OPERATIONAL.json'), base_source_ref=b['source_ref'],
             base_executable_sha256=b['executable_sha256'], candidate_executable_sha256=sha(exe),
             changed_source_sha256=sha(source), same_public_module=True, unchanged_objects=len(objects)-1,
             all_original_object_sha256=original_objects, config_sha256=sha(config), runs={})
    worker = Path(config).parent/'worker'
    sys.path.insert(0, str(worker))
    import b2_operational_native_validator as validator
    schema = Path(c['schema_pin']['path'])
    assert sha(schema) == c['schema_pin']['sha256']
    validator.bind_schema(json.loads(schema.read_text()), sha(schema))
    for label, image in [('old', Path(b['executable'])), ('new', exe)]:
        raw = proof/label;raw.mkdir()
        shutil.copyfile(case['original_manifest']['path'], raw/'input_manifest.json')
        shutil.copyfile(case['master_manifest']['path'], raw/'MASTER_CASE_MANIFEST.json')
        pins = {}
        for name, pin in case['inputs'].items():
            assert sha(pin['path']) == pin['sha256']
            shutil.copyfile(pin['path'], raw/name);pins[name] = pin['sha256']
        for name, pin in case['packets'].items():
            assert sha(pin['path']) == pin['sha256']
            dest = 'operational_b2_'+name
            shutil.copyfile(pin['path'], raw/dest);pins[dest] = pin['sha256']
        env = dict(os.environ, SWAP_OPERATIONAL_B2='1', OMP_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
        for key in ['SWAP_OPERATIONAL_TRACE', 'SWAP_OPERATIONAL_FAILURE_TRACE']:
            env.pop(key, None)
        env['PATH'] = 'C:/msys64/ucrt64/bin;' + env['PATH']
        started = time.monotonic();prefix = None
        with (raw/'stdout.txt').open('wb') as stdout, (raw/'stderr.txt').open('wb') as stderr:
            proc = subprocess.Popen([str(image)], cwd=raw, env=env, stdout=stdout, stderr=stderr)
            while proc.poll() is None:
                daily = raw/'operational_b2_daily.csv'
                if daily.exists():
                    lines = daily.read_bytes().splitlines(keepends=True)
                    if len(lines) >= 3 and lines[2].endswith(b'\n'):
                        prefix = b''.join(lines[:3])
                        rows = validator.parse_daily(prefix, expected_days=1)
                        gates = validator.inspect_rows(rows)
                        assert not gates['native_component_failures']
                        proc.terminate();proc.wait();break
                if time.monotonic()-started > 120:
                    proc.kill();proc.wait();raise RuntimeError('one-day host bound')
                time.sleep(.005)
        assert prefix is not None, 'native refusal before healthy day'
        assert all(sha(raw/n) == value for n, value in pins.items())
        boundary = (raw/'operational_b2_boundary.csv').read_bytes().splitlines(keepends=True)
        accepted = [boundary[0]] + [line for line in boundary[1:] if line.endswith(b'\n') and float(line.split(b',')[0]) < 86400]
        (raw/'HEALTHY_DAY.csv').write_bytes(prefix)
        (raw/'HEALTHY_BOUNDARY.csv').write_bytes(b''.join(accepted))
        # Native day1 cumulative timings; wall also includes launch/poll/stop.
        timing = {};active = False
        for line in (raw/'stdout.txt').read_text().splitlines():
            words = line.split()
            if not words:continue
            if words[0] == 'OPERATIONAL_B2_ACCEPTED_TIMING_CLOCK':
                active = float(words[1]) == 86400
            elif active and (words[0].startswith('OPERATIONAL_B2_TIMING_') or words[0] == 'evaluate_inclusive'):
                timing[words[0]] = words[1:]
        r['runs'][label] = dict(status='CONTROLLED_HEALTH_PREFIX_NOT_NATIVE_NORMAL',
            returncode=proc.returncode, wall_seconds=time.monotonic()-started, native_day1_timing=timing,
            executable_sha256=sha(image), inputs_unchanged=True, input_sha256=pins,
            daily_sha256=sha(raw/'HEALTHY_DAY.csv'), boundary_sha256=sha(raw/'HEALTHY_BOUNDARY.csv'),
            accepted_steps=len(accepted)-1, component_gates=gates)
        write(proof/'FIELD.json', r)
    assert r['runs']['old']['daily_sha256'] == r['runs']['new']['daily_sha256']
    assert r['runs']['old']['boundary_sha256'] == r['runs']['new']['boundary_sha256']
    assert original_objects == {str(p): sha(p) for p in objects}
    r['status'] = 'PASS_ONE_DAY_BYTEEXACT_NOT_FULL_RUNTIME'
    write(proof/'FIELD.json', r)
    return r


def main():
    ap = argparse.ArgumentParser()
    for name in ['base', 'allocated', 'proof']:
        ap.add_argument('--'+name, type=Path, required=True)
    ap.add_argument('--field-only', action='store_true')
    ap.add_argument('--config', type=Path)
    a = ap.parse_args();a.proof.mkdir(exist_ok=True)
    if a.field_only:
        assert a.config is not None
        r = field_pair(a.base, a.allocated, a.proof, a.config)
    else:
        r = components(a.base, a.allocated, a.proof)
    print(json.dumps({'status': r['status'], 'proof': str(a.proof)}))


if __name__ == '__main__':
    main()
