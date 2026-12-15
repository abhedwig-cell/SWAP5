"""Compile the shared Task2 service against authentic original-provider modules.

Promoted literal ARCH-MOD04 dependency/compile algorithm. This helper never
executes a model or supplies substitute physical module definitions.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

R = Path(__file__).resolve().parents[2]
MODULE = re.compile(r'^\s*module\s+(?!procedure\b|function\b|subroutine\b)([a-z]\w*)', re.I | re.M)
USE = re.compile(r'^\s*use\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?([a-z]\w*)', re.I | re.M)
INTRINSICS = {'iso_fortran_env', 'iso_c_binding', 'ieee_arithmetic', 'ieee_exceptions', 'ieee_features', 'omp_lib'}
H = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def build_task2(provider, output, opt='O0'):
    from types import SimpleNamespace
    a = SimpleNamespace(provider=Path(provider), output=Path(output), opt=opt)
    if opt not in ('O0','O2'): raise ValueError('Explicit O0/O2 typed closure required')
    import user_prepare
    prepared = user_prepare.validate(a.provider)
    provider = a.provider.resolve()
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    fc = Path(shutil.which('gfortran'))
    module_dirs = [provider / 'build/swap-obj', provider / 'build/ttutil-obj']
    external = {m.stem.lower(): m for folder in module_dirs for m in folder.glob('*.mod')}
    providers, imports = {}, {}
    for path in sorted((R / 'src').rglob('*.f90')):
        source = path.read_text(encoding='utf-8')
        for name in MODULE.findall(source):
            key = name.lower()
            assert key not in providers, ('Duplicate module', key)
            providers[key] = path
        imports[path] = set(x.lower() for x in USE.findall(source)) - INTRINSICS
    ordered, active, seen, bindings = [], set(), set(), {}

    def visit(path):
        if path in seen:
            return
        assert path not in active, ('Module cycle', path)
        source = path.read_text(encoding='utf-8')
        assert not re.search(r'^\s*(?:#|include\b|submodule\b)', source, re.I | re.M)
        active.add(path)
        for name in sorted(imports[path]):
            if name in providers:
                if providers[name] != path:
                    visit(providers[name])
            else:
                assert name in external, ('Missing real original module', name, str(path))
                bindings[name] = {'path': str(external[name]), 'sha256': H(external[name])}
        active.remove(path)
        seen.add(path)
        ordered.append(path)

    visit(R / 'src/adapter/mod_b110_production_soil_water_task2.f90')
    visit(R / 'src/legacy/b1_10_port/headcalc.f90')
    flags = ['-' + a.opt, '-std=f2008', '-ffree-line-length-none', '-ffp-contract=off',
             '-fcheck=all', '-fbacktrace', '-ffpe-trap=invalid,zero,overflow', '-fopenmp',
             '-J' + str(out), '-I' + str(out), *['-I' + str(d) for d in module_dirs]]
    record = {'status': 'COMPILING', 'source_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R).decode().strip(),
        'optimization': a.opt,
        'compiler_sha256': H(fc), 'compiler_version': subprocess.check_output([fc, '--version']).decode(),
        'flags': flags, 'original_provider_prepared_sha256': H(provider / 'PREPARED.json'),
        'original_provider_status': prepared['status'], 'external_module_bindings': bindings,
        'fixture_globals_used': False, 'model_execution_claim': False, 'events': []}

    def save():
        (out / 'ORIGINAL_TYPED_CLOSURE.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')

    save()
    for index, source in enumerate(ordered):
        obj = out / (str(index).zfill(3) + '-' + source.stem + '.o')
        cmd = [str(fc), *flags, '-c', str(source), '-o', str(obj)]
        start = time.monotonic()
        q = subprocess.run(cmd, cwd=out, capture_output=True, timeout=180,
            env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
        row = dict(source=source.relative_to(R).as_posix(), source_sha256=H(source), object=str(obj),
                   argv=cmd, seconds=time.monotonic() - start, returncode=q.returncode,
                   stdout=q.stdout.decode(errors='replace'), stderr=q.stderr.decode(errors='replace'))
        if q.returncode == 0:
            row['object_sha256'] = H(obj)
        record['events'].append(row)
        save()
        if q.returncode:
            record['status'] = 'ACTUAL_ORIGINAL_MODULE_COMPILE_REFUSAL'
            save()
            print(source.name, row['stderr'][-3000:], flush=True)
            raise RuntimeError('Actual original Task2 compilation refused: '+row['source'])
    assert all(H(row['path']) == row['sha256'] for row in bindings.values())
    record['status'] = 'EXISTING_TYPED_SERVICE_COMPILES_WITH_REAL_ORIGINAL_MODULES_NO_MODEL_CLAIM'
    save()
    print(record['status'], len(ordered), flush=True)
    return record

