"""Build only a new driver against exact original objects; observe ownership."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import struct
import subprocess
import time

ROOT = Path(__file__).resolve().parents[2]
H = lambda b: hashlib.sha256(b).hexdigest()


def run(provider, output, opt):
    actual = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT).decode().strip()
    assert not subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT)
    compiler = Path(shutil.which('gfortran'))
    prepared = json.loads((provider/'PREPARED.json').read_bytes())
    assert H(compiler.read_bytes()) == prepared['toolchain']['gfortran']['sha256']
    pins = {}
    for name, pin in prepared['provider_files'].items():
        if name.endswith(('.o', '.mod', '.a')):
            assert H((provider/name).read_bytes()) == pin, name
            pins[name] = pin
    objects = sorted((provider/'build/swap-obj').glob('*.o'))
    symbols = subprocess.check_output(['nm', '-A', '--defined-only', *map(str, objects)]).decode()
    mains = [line.rsplit(':', 1)[0] for line in symbols.splitlines()
             if re.search(r'\s[Tt]\s+main$', line)]
    assert len(mains) == 1
    objects = [p for p in objects if str(p) != mains[0]]
    assert len(objects) == 62
    output.mkdir(exist_ok=True)
    assert not list(output.iterdir())
    driver = ROOT/'tests/nomacro_science53/root_component.f90'
    recipe = dict(actual_source=actual, driver_sha256=H(driver.read_bytes()),
        selection_sha256=H((driver.parent/'ROOT_COMPONENT_SELECTION_V1.json').read_bytes()),
        original_PREPARED_sha256=H((provider/'PREPARED.json').read_bytes()),
        compiler_sha256=H(compiler.read_bytes()), original_provider_optimization='O2',
        new_driver_optimization=opt, inherited_provider_files=pins,
        original_main_excluded=mains, executions=[], model_periods=0,
        Newton_solves=0, accepted_model_intervals=0, excluded_pair_actual_selections=0)
    def execute(argv, label):
        start = time.monotonic()
        r = subprocess.run(list(map(str, argv)), cwd=output, capture_output=True, timeout=30)
        (output/(label+'.stdout')).write_bytes(r.stdout)
        (output/(label+'.stderr')).write_bytes(r.stderr)
        recipe['executions'].append(dict(argv=list(map(str, argv)),
            label=label, exit_code=r.returncode, seconds=time.monotonic()-start))
        (output/'BUILD.json').write_bytes((json.dumps(recipe, indent=2)+'\n').encode())
        assert r.returncode == 0, (label, r.stderr.decode(errors='replace'))
    execute([compiler, '-'+opt, '-fcheck=all', '-ffree-line-length-none',
             '-ffp-contract=off', '-I', provider/'build/swap-obj',
             '-I', provider/'build/ttutil-obj', '-c', driver], 'compile')
    exe = output/'root-ownership.exe'
    execute([compiler, '-o', exe, output/'root_component.o', *objects,
             provider/'build/ttutil-obj/libttutil.a'], 'link')
    execute([exe], 'component')
    raw = (output/'root-ownership.bin').read_bytes()
    assert len(raw) == 16+4*25*8
    assert struct.unpack_from('<qq', raw) == (2, 4)
    rows = [struct.unpack_from('<25d', raw, 16+i*200) for i in range(4)]
    # Independent Feddes values for the exact declared manufactured operands.
    demand = .1
    fraction = .5
    reduction = (-8000.-(-4400.))/(-8000.-(-800.))
    assert reduction == .5
    assert rows[0][6:8] == (fraction*demand,)*2
    assert rows[1][6:8] == (fraction*demand*reduction,)*2
    assert rows[1][12:14] == (fraction*demand*(1-reduction),)*2
    assert rows[2][:6] == rows[0][:6]
    assert rows[2][6:] == rows[1][6:] and rows[2][6:] != rows[0][6:]
    assert raw[16:216] == raw[616:816]
    result = dict(status='ORIGINAL_COMPONENT_ROOT_OUTPUTS_SURVIVE_FOUR_PRIMARY_RESTORE',
        actual_source=actual, compiler_sha256=recipe['compiler_sha256'],
        original_provider_optimization='O2', new_driver_optimization=opt,
        raw_sha256=H(raw), raw_bytes=len(raw),
        executable_sha256=H(exe.read_bytes()), records=[list(row) for row in rows],
        independent_expected_root_cm_day=[fraction*demand, fraction*demand*reduction],
        physical_four_primary_restore_exact=True,
        root_outputs_automatically_restored=False,
        explicit_root_revalidation_observed_vector_exact=True,
        observed_root_vector_components=19,
        full_root_private_state_inventory_qualified=False,
        real_Newton_refusal_executed=False, accepted_model_trajectory_defect_proved=False,
        manufactured_component_not_historical_case=True,
        compiler_executions=2, component_processes=1, model_periods=0,
        historical_scientific_equivalence='NOT_QUALIFIED')
    (output/'RESULT.json').write_bytes((json.dumps(result, indent=2)+'\n').encode())
    print(result['status'], opt, 'compiler=2, component=1, model-periods=0')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--provider', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--opt', choices=['O0', 'O2'], required=True)
    args = parser.parse_args()
    run(args.provider, args.output, args.opt)
