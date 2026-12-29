"""One prospective original microscopic/oxygen Newton refusal; no model period."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import time

ROOT = Path(__file__).resolve().parents[2]
H = lambda b: hashlib.sha256(b).hexdigest()


def run(provider, output, reuse_build=None, retry=False, opt='O0'):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=ROOT)
    assert not git('status', '--porcelain')
    actual = git('rev-parse', 'HEAD').decode().strip()
    compiler = Path(shutil.which('gfortran'))
    prep = json.loads((provider/'PREPARED.json').read_bytes())
    assert H(compiler.read_bytes()) == prep['toolchain']['gfortran']['sha256']
    pins = {}
    for name, pin in prep['provider_files'].items():
        if name.endswith(('.o', '.mod', '.a')):
            assert H((provider/name).read_bytes()) == pin, name
            pins[name] = pin
    output.mkdir(exist_ok=True)
    assert not list(output.iterdir())
    case = output/'case'
    shutil.copytree(ROOT/'reference/swap-4.3.1/projects/1.hupselbrook', case)
    inputs = {p.name:H(p.read_bytes()) for p in case.iterdir() if p.is_file()}
    swp = case/'swap.swp'
    before = swp.read_bytes()
    assert before.count(b'SWCSV = 1') == 1
    after = before.replace(b'SWCSV = 1', b'SWCSV = 0', 1)
    assert after.replace(b'SWCSV = 0', b'SWCSV = 1', 1) == before
    assert after.count(b'TSTART = 2002-01-01') == 1
    after = after.replace(b'TSTART = 2002-01-01', b'TSTART = 2004-01-01', 1)
    assert after.count(b'SWIRFIX = 1') == 1
    after = after.replace(b'SWIRFIX = 1', b'SWIRFIX = 0', 1)
    assert after.replace(b'SWIRFIX = 0', b'SWIRFIX = 1', 1).replace(b'TSTART = 2004-01-01', b'TSTART = 2002-01-01', 1).replace(b'SWCSV = 0', b'SWCSV = 1', 1) == before
    swp.write_bytes(after)
    original = provider/'build/swap-selected/headcalc.f90'
    source = original.read_text(encoding='cp1252')
    anchor = '!     reset soil state variables\n'
    hook = "      call science54_record('dirty-trial.bin')\n"
    assert source.count(anchor) == 1 and 'science54' not in source
    observed = source.replace(anchor, anchor+hook, 1)
    assert observed.replace(hook, '', 1) == source
    head = output/'headcalc.f90'
    head.write_text(observed, encoding='cp1252', newline='\n')
    wrapper = ROOT/'tests/nomacro_science54/newton_wrapper.f90'
    wrapper_base_sha = H(wrapper.read_bytes())
    retry_edits = None
    if retry:
        from retry_wrapper import render
        rendered, retry_edits = render(wrapper.read_text(encoding='utf8'))
        wrapper = output/'newton_wrapper.f90'
        wrapper.write_text(rendered,encoding='utf8',newline='\n')
    objects = sorted((provider/'build/swap-obj').glob('*.o'))
    assert len(objects) == 63 and len([p for p in objects if p.name == 'headcalc.o']) == 1
    objects = [p for p in objects if p.name != 'headcalc.o']
    recipe = dict(actual_source=actual, optimization=opt, original_PREPARED_sha256=H((provider/'PREPARED.json').read_bytes()),
                  compiler_sha256=H(compiler.read_bytes()), inherited_provider_files=pins,
                  inherited_original_O2_objects=62, original_input_inventory=inputs,
                  output_only_SWCSV_disable_inverse_exact=True,
                  manufactured_start_at_original_grass_cropstart='2004-01-01',
                  manufactured_fixed_irrigation_disabled=True,
                  complete_input_edit_inverse_exact=True,
                  original_head_sha256=H(original.read_bytes()), observed_head_sha256=H(head.read_bytes()),
                  observation_hook=hook, observation_complete_inverse=True,
                  wrapper_sha256=H(wrapper.read_bytes()),
                  wrapper_base_sha256=wrapper_base_sha, retry_observation_selected=retry,
                  retry_derivation_edits=retry_edits,
                  prospective_sha256=H((ROOT/'tests/nomacro_science54'/('RETRY_SELECTION_V1.json' if retry else 'NEWTON_SELECTION_V1.json')).read_bytes()),
                  executions=[], accepted_model_intervals=0, excluded_pair_actual_selections=0)
    def execute(argv, label, cwd):
        start = time.monotonic()
        proc = subprocess.run(list(map(str, argv)), cwd=cwd, capture_output=True, timeout=30)
        (output/(label+'.stdout')).write_bytes(proc.stdout)
        (output/(label+'.stderr')).write_bytes(proc.stderr)
        recipe['executions'].append(dict(argv=list(map(str, argv)), label=label,
                                        exit_code=proc.returncode, seconds=time.monotonic()-start))
        (output/'BUILD.json').write_bytes((json.dumps(recipe, indent=2)+'\n').encode())
        assert proc.returncode == 0, (label, proc.stderr.decode(errors='replace')[-1000:])
    flags = ['-'+opt, '-cpp', '-Dlinux', '-finit-local-zero', '-ffree-line-length-none',
             '-fallow-argument-mismatch', '-ffp-contract=off', '-march=x86-64', '-mtune=generic']
    exe = output/'micro-oxygen-refusal.exe'
    if reuse_build:
        prior = json.loads((reuse_build/'BUILD.json').read_bytes())
        assert prior.get('optimization','O0') == opt
        reuse_head = reuse_build/'headcalc.o'
        if not reuse_head.is_file():
            assert retry and prior.get('observed_head_reuse')
            reuse_head = reuse_build.parent/'science54-micro-oxygen-refusal-O0-v1/headcalc.o'
            assert H(reuse_head.read_bytes()) == prior['observed_head_reuse']['object_sha256']
        for key in ('compiler_sha256', 'inherited_provider_files', 'original_head_sha256',
                    'observed_head_sha256'):
            assert prior[key] == recipe[key], key
        assert [x['exit_code'] for x in prior['executions'][:3]] == [0,0,0]
        if prior['wrapper_sha256'] == recipe['wrapper_sha256']:
            shutil.copyfile(reuse_build/exe.name, exe)
            assert exe.read_bytes() == (reuse_build/exe.name).read_bytes()
            recipe['actual_binary_source'] = prior['actual_source']
            recipe['binary_reuse'] = dict(original_BUILD_sha256=H((reuse_build/'BUILD.json').read_bytes()),
                                         executable_sha256=H(exe.read_bytes()), new_compiler_executions=0)
        else:
            old = git('show', prior['actual_source']+':tests/nomacro_science54/newton_wrapper.f90').replace(b'\r', b'')
            new = wrapper.read_bytes().replace(b'\r', b'')
            if retry:
                assert prior['wrapper_sha256'] == wrapper_base_sha
                assert old == (ROOT/'tests/nomacro_science54/newton_wrapper.f90').read_bytes().replace(b'\r', b'')
                change = 'inverse-exact retry/clean-reference caller extension only'
            else:
                assert old.count(b'h(1:numnod)=-4400') == 1
                assert new == old.replace(b'h(1:numnod)=-4400', b'h(1:numnod)=-100', 1)
                change = 'manufactured origin h=-4400 to -100 cm'
            recipe['actual_binary_source'] = actual
            recipe['observed_head_reuse'] = dict(actual_source=prior.get('observed_head_reuse',{}).get('actual_source',prior['actual_source']),
                original_BUILD_sha256=H((reuse_build/'BUILD.json').read_bytes()),
                object_sha256=H(reuse_head.read_bytes()),
                wrapper_change_only=change)
            execute([compiler, *flags, '-I', provider/'build/swap-obj', '-I', provider/'build/ttutil-obj',
                     '-J', output, '-c', wrapper], 'compile-newton_wrapper', output)
            execute([compiler, '-Wl,--wrap=headcalc_', '-o', exe, *objects, reuse_head,
                     output/'newton_wrapper.o', provider/'build/ttutil-obj/libttutil.a'], 'link', output)
    else:
        recipe['actual_binary_source'] = actual
        for file in (head, wrapper):
            execute([compiler, *flags, '-I', provider/'build/swap-obj', '-I', provider/'build/ttutil-obj',
                     '-J', output, '-c', file], 'compile-'+file.stem, output)
        execute([compiler, '-Wl,--wrap=headcalc_', '-o', exe, *objects, output/'headcalc.o',
                 output/'newton_wrapper.o', provider/'build/ttutil-obj/libttutil.a'], 'link', output)
    execute([exe, './swap.swp'], 'component', case)
    marker = (case/'actual-refusal.txt').read_text().split()
    assert marker[0] == 'T' and int(marker[1]) == 2
    snapshots = {}
    values = {}
    for name in ('accepted-origin', 'dirty-trial', 'original-refusal', 'caller-restored', 'root-revalidated'):
        b = (case/(name+'.bin')).read_bytes()
        n, = struct.unpack_from('<q', b)
        assert n == 34 and len(b) == 8+(14*n+14)*8, (name, n, len(b))
        snapshots[name] = dict(bytes=len(b), sha256=H(b))
        values[name] = struct.unpack_from('<'+str(14*n+14)+'d', b, 8)
    a, d, b, c, r = (values[k] for k in ('accepted-origin', 'dirty-trial', 'original-refusal', 'caller-restored', 'root-revalidated'))
    physical = 2*n+2
    assert d[:2*n] != a[:2*n], 'No reachable dirty primary trial'
    assert b[:physical] == c[:physical] == a[:physical]
    # Record observations first; a surviving microscopic residual or a failed
    # revalidation must remain a result, never be converted into a build failure.
    result = dict(status='REAL_ORIGINAL_MICRO_OXYGEN_REFUSAL_OBSERVED_INDEPENDENT_READER_PENDING',
                  actual_method_source=actual, actual_binary_source=recipe['actual_binary_source'],
                  executable_sha256=H(exe.read_bytes()), snapshots=snapshots,
                  actual_original_fldecdt=True, actual_MaxIt=1,
                  physical_restore_exact=True,
                  trial_outputs_survive_original_restore=b[physical:]==c[physical:]==d[physical:],
                  trial_outputs_differ_from_origin=b[physical:]!=a[physical:],
                  maximum_observed_derived_output_difference=max(abs(x-y) for x,y in zip(b[physical:],a[physical:])),
                  literal_root_revalidation_observed_image_exact=r==a,
                  full_private_inventory_qualified=False, public_revalidation_guard_qualified=False,
                  compiler_executions=len(recipe['executions'])-1, component_processes=1, real_Newton_attempts=1,
                  accepted_model_intervals=0, accepted_model_days=0,
                  manufactured_context_not_historical_case=True,
                  whole_SWAP_energy_qualified=False, historical_scientific_equivalence='NOT_QUALIFIED',
                  excluded_pair_actual_selections=0)
    if retry:
        result['retry_observation_selected'] = True
        result['real_Newton_attempts'] = 3
        for name in ('revalidated-retry','clean-direct-origin','clean-direct-result'):
            b = (case/(name+'.bin')).read_bytes()
            result['snapshots'][name] = dict(bytes=len(b),sha256=H(b))
        result['clean_direct_origin_observed_image_exact'] = (case/'clean-direct-origin.bin').read_bytes() == (case/'accepted-origin.bin').read_bytes()
        result['retry_and_clean_direct_observed_image_exact'] = (case/'clean-direct-result.bin').read_bytes() == (case/'revalidated-retry.bin').read_bytes()
        result['actual_retry_marker'] = (case/'actual-retry.txt').read_text().split()
    (output/'RESULT.json').write_bytes((json.dumps(result, indent=2)+'\n').encode())
    print(json.dumps({k:v for k,v in result.items() if k != 'snapshots'}))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--provider', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--reuse-build', type=Path)
    p.add_argument('--retry',action='store_true')
    p.add_argument('--opt',choices=['O0','O2'],default='O0')
    a = p.parse_args()
    run(a.provider, a.output, a.reuse_build,a.retry,a.opt)
