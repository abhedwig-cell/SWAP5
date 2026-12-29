"""One actual original refusal, with explicit manufactured runtime context."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import time

ROOT = Path(__file__).resolve().parents[2]
H = lambda b: hashlib.sha256(b).hexdigest()


def run(provider, output, opt, reuse_build=None, guard=False):
    assert not subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT)
    actual = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT).decode().strip()
    compiler = Path(shutil.which('gfortran'))
    prepared = json.loads((provider/'PREPARED.json').read_bytes())
    assert H(compiler.read_bytes()) == prepared['toolchain']['gfortran']['sha256']
    pins = {}
    for name, pin in prepared['provider_files'].items():
        if name.endswith(('.o', '.mod', '.a')):
            assert H((provider/name).read_bytes()) == pin, name
            pins[name] = pin
    output.mkdir(exist_ok=True)
    assert not list(output.iterdir())
    case = output/'case'
    shutil.copytree(ROOT/'reference/swap-4.3.1/projects/1.hupselbrook', case)
    input_pins = {p.name: H(p.read_bytes()) for p in case.iterdir() if p.is_file()}
    swp = case/'swap.swp'
    original_input = swp.read_bytes()
    assert original_input.count(b'SWCSV = 1') == 1
    updated_input = original_input.replace(b'SWCSV = 1', b'SWCSV = 0', 1)
    assert updated_input.replace(b'SWCSV = 0', b'SWCSV = 1', 1) == original_input
    swp.write_bytes(updated_input)
    original = provider/'build/swap-selected/headcalc.f90'
    source = original.read_text(encoding='cp1252')
    needle = '!     reset soil state variables\n'
    hook = "      call science53_record('dirty-trial.bin')\n"
    assert source.count(needle) == 1 and 'science53' not in source
    observed = source.replace(needle, needle+hook, 1)
    assert observed.replace(hook, '', 1) == source
    head = output/'headcalc.f90'
    head.write_text(observed, encoding='cp1252', newline='\n')
    objects = sorted((provider/'build/swap-obj').glob('*.o'))
    assert len(objects) == 63
    objects = [v for v in objects if v.name != 'headcalc.o']
    wrapper = ROOT/'tests/nomacro_science53/newton_wrapper.f90'
    base_wrapper_sha = H(wrapper.read_bytes())
    guard_edits = None
    if guard:
        from guard_wrapper import render
        rendered, guard_edits = render(wrapper.read_text(encoding='utf8'))
        wrapper = output/'guard_wrapper.f90'
        wrapper.write_text(rendered, encoding='utf8', newline='\n')
    build = dict(actual_source=actual, optimization=opt,
        compiler_sha256=H(compiler.read_bytes()), inherited_provider_files=pins,
        original_PREPARED_sha256=H((provider/'PREPARED.json').read_bytes()),
        original_headcalc_sha256=H(original.read_bytes()),
        observed_headcalc_sha256=H(head.read_bytes()),
        observer_hook=hook, observer_complete_inverse=True,
        wrapper_sha256=H(wrapper.read_bytes()), original_input_inventory=input_pins,
        input_inventory={p.name:H(p.read_bytes()) for p in case.iterdir() if p.is_file()},
        output_only_SWCSV_disable_inverse_exact=True,
        selection_sha256=H((ROOT/'tests/nomacro_science53/NEWTON_OBSERVATION_SELECTION_V1.json').read_bytes()),
        guard_selected=guard, guard_caller_derivation=guard_edits,
        inherited_objects=62, inherited_objects_optimization='O2',
        accepted_model_intervals=0, accepted_model_days=0, executions=[])
    def execute(argv, label, cwd):
        start = time.monotonic()
        r = subprocess.run(list(map(str, argv)), cwd=cwd, capture_output=True, timeout=30)
        (output/(label+'.stdout')).write_bytes(r.stdout)
        (output/(label+'.stderr')).write_bytes(r.stderr)
        build['executions'].append(dict(argv=list(map(str, argv)), label=label,
            exit_code=r.returncode, seconds=time.monotonic()-start))
        (output/'BUILD.json').write_bytes((json.dumps(build, indent=2)+'\n').encode())
        assert r.returncode == 0, (label, r.stdout.decode(errors='replace')[-1000:], r.stderr.decode(errors='replace'))
    flags = ['-'+opt, '-cpp', '-Dlinux', '-finit-local-zero', '-ffree-line-length-none',
             '-fallow-argument-mismatch', '-ffp-contract=off', '-march=x86-64', '-mtune=generic']
    exe = output/'newton-ownership.exe'
    if reuse_build:
        prior = json.loads((reuse_build/'BUILD.json').read_bytes())
        for key in ['optimization', 'compiler_sha256', 'inherited_provider_files',
                    'original_PREPARED_sha256', 'original_headcalc_sha256',
                    'observed_headcalc_sha256']:
            assert prior[key] == build[key], key
        assert prior['wrapper_sha256'] == base_wrapper_sha
        assert [x['exit_code'] for x in prior['executions'][:3]] == [0,0,0]
        if guard:
            build['actual_binary_source'] = actual
            module = ROOT/'app/soil_energy53/root_revalidation.f90'
            build['root_guard_sha256'] = H(module.read_bytes())
            build['inherited_observed_head'] = dict(actual_source=prior['actual_source'],
                original_BUILD_sha256=H((reuse_build/'BUILD.json').read_bytes()),
                object_sha256=H((reuse_build/'headcalc.o').read_bytes()))
            for file in [module, wrapper]:
                execute([compiler, *flags, '-I', output, '-I', provider/'build/swap-obj',
                         '-I', provider/'build/ttutil-obj', '-J', output, '-c', file],
                        'compile-'+file.stem, output)
            execute([compiler, '-Wl,--wrap=headcalc_', '-o', exe, *objects,
                     reuse_build/'headcalc.o', output/'root_revalidation.o', output/'guard_wrapper.o',
                     provider/'build/ttutil-obj/libttutil.a'], 'link', output)
        else:
            shutil.copyfile(reuse_build/exe.name, exe)
            assert exe.read_bytes() == (reuse_build/exe.name).read_bytes()
            build['actual_binary_source'] = prior['actual_source']
            build['binary_reuse'] = dict(path=str(reuse_build),
                original_BUILD_sha256=H((reuse_build/'BUILD.json').read_bytes()),
                executable_sha256=H(exe.read_bytes()), new_compiler_executions=0)
    else:
        build['actual_binary_source'] = actual
        if guard:
            module = ROOT/'app/soil_energy53/root_revalidation.f90'
            build['root_guard_sha256'] = H(module.read_bytes())
            build['observed_head_compiled_current'] = True
            execute([compiler, *flags, '-I', provider/'build/swap-obj',
                     '-I', provider/'build/ttutil-obj', '-J', output, '-c', module],
                    'compile-'+module.stem, output)
        for file in [head, wrapper]:
            execute([compiler, *flags, '-I', output, '-I', provider/'build/swap-obj', '-I', provider/'build/ttutil-obj',
                     '-J', output, '-c', file], 'compile-'+file.stem, output)
        execute([compiler, '-Wl,--wrap=headcalc_', '-o', exe, *objects,
                 output/'headcalc.o', output/(wrapper.stem+'.o'),
                 *([output/'root_revalidation.o'] if guard else []),
                 provider/'build/ttutil-obj/libttutil.a'], 'link', output)
    execute([exe, './swap.swp'], 'component', case)
    refusal = (case/'actual-refusal.txt').read_text().split()
    assert refusal[0] == 'T' and int(refusal[1]) == 2
    def read(name):
        raw = (case/name).read_bytes()
        n, = struct.unpack_from('<q', raw)
        assert n == 34 and len(raw) == 8+(8*n+9)*8
        return raw, n, struct.unpack_from('<'+str(8*n+9)+'d', raw, 8)
    origin, n, a = read('accepted-origin.bin')
    dirty, _, trial = read('dirty-trial.bin')
    rejected, _, b = read('original-refusal.bin')
    caller, _, c = read('caller-restored.bin')
    repaired, _, d = read('root-revalidated.bin')
    physical = 2*n+2
    assert any(v != w for v, w in zip(trial[:2*n], a[:2*n]))
    assert b[:physical] == c[:physical] == a[:physical]
    assert b[physical:] == c[physical:] == trial[physical:]
    assert b[physical:] != a[physical:]
    assert repaired == origin
    result = dict(status='REAL_ORIGINAL_NEWTON_REFUSAL_RESTORES_FOUR_PRIMARIES_BUT_RETAINS_DIRTY_ROOT_OUTPUTS',
        actual_method_source=actual, actual_binary_source=build['actual_binary_source'],
        headcalc_optimization=opt, other_original_objects_optimization='O2',
        compiler_sha256=build['compiler_sha256'], actual_original_fldecdt=True,
        actual_original_MaxIt=1, actual_trial_head_max_change=max(abs(v-w) for v,w in zip(trial[:n], a[:n])),
        actual_trial_theta_max_change=max(abs(v-w) for v,w in zip(trial[n:2*n], a[n:2*n])),
        actual_root_output_max_change=max(abs(v-w) for v,w in zip(b[physical:], a[physical:])),
        original_caller_restored_physical_state_exact=True,
        original_caller_restored_root_state_exact=False,
        explicit_root_revalidation_full_observed_image_exact=True,
        observed_active_Feddes_root_components=6*n+7,
        raw={name:dict(bytes=(case/name).stat().st_size, sha256=H((case/name).read_bytes()))
             for name in ['accepted-origin.bin', 'dirty-trial.bin', 'original-refusal.bin',
                          'caller-restored.bin', 'root-revalidated.bin', 'actual-refusal.txt']},
        compiler_executions=(3 if reuse_build else 4) if guard else (0 if reuse_build else 3),
        component_processes=1, real_Newton_attempts=3 if guard else 1,
        accepted_model_intervals=0, accepted_model_days=0,
        manufactured_context_not_original_field_profile=True,
        accepted_trajectory_defect_proved=False, full_root_private_inventory_qualified=False,
        whole_private_rollback_qualified=False, excluded_pair_actual_selections=0,
        historical_scientific_equivalence='NOT_QUALIFIED')
    if guard:
        read_bytes = lambda name:(case/name).read_bytes()
        assert read_bytes('guard-restored.bin') == origin
        assert read_bytes('unsupported-policy-after.bin') == origin
        assert read_bytes('dirty-guard-before.bin') == read_bytes('dirty-guard-after.bin')
        assert read_bytes('clean-direct-origin.bin') == origin
        assert read_bytes('guard-retry.bin') == read_bytes('clean-direct-result.bin')
        result['root_guard'] = dict(status='REAL_REFUSAL_REVALIDATION_AND_CLEAN_DIRECT_RETRY_EXACT',
            restored_observed_image_sha256=H(origin),
            retry_and_direct_sha256=H(read_bytes('guard-retry.bin')),
            unsupported_policy_and_dirty_state_refusals_inert=True,
            accepted_HeadCalc_results=2, accepted_model_intervals=0,
            production_default_integrated=False, whole_private_rollback_qualified=False)
    (output/'RESULT.json').write_bytes((json.dumps(result, indent=2)+'\n').encode())
    print(result['status'], opt, 'max-root-change', result['actual_root_output_max_change'])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--provider', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--opt', choices=['O0', 'O2'], required=True)
    p.add_argument('--reuse-build', type=Path)
    p.add_argument('--guard', action='store_true')
    a = p.parse_args()
    run(a.provider, a.output, a.opt, a.reuse_build, a.guard)
