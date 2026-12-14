"""Compile the two optional clock owners; reuse exact retained physics products.

This manufactured component probe does not select an original application case.
"""
import argparse
import json
import os
import shutil
import struct
import subprocess
import time
from decimal import Decimal
from pathlib import Path
from tests.nomacro_science71.git_bytes import git, H
from tests.nomacro_science120.step_inventory import measure_step

R = Path(__file__).resolve().parents[2]


def inspect(read):
    q = json.loads(read('EXECUTION121.json'))
    assert q['old_physics_compiles'] == q['original_periods_reexecuted'] == q['actual_original_application_models'] == 0
    assert len(q['events']) == 5
    for event in q['events']:
        assert event['status'] == 'TERMINAL' and event['returncode'] == 0 and not event.get('timed_out')
        for stream in ('stdout', 'stderr'):
            assert H(read(event['label'] + '.' + stream)) == event[stream + '_sha256']
    initial = read('STATE_INITIAL.bin')
    assert len(initial) == 472 and initial[:8] == b'S5JT1211'
    lines = iter(read('clock.stdout').decode().splitlines())
    observations, energies = [], []
    for k in range(1, 5):
        row = next(lines).split()
        assert row[:2] == ['CLOCK121', str(k)]
        a, b, dt = (struct.unpack('>d', bytes.fromhex(x))[0] for x in row[2:5])
        expected_dt = [1/128, .04, (29222.0+.04)-29222.0, .04][k-1]
        assert a == 29222 and dt == expected_dt
        assert row[5:7] == [('T' if b == a+dt else 'F'), ('T' if dt == b-a else 'F')]
        assert row[7:] == (['11901', '11901', 'F', 'F', 'F'] if k == 4 else ['0', '0', 'T', 'T', 'T'])
        if k == 4:
            assert b == __import__('math').nextafter(a+dt, float('inf')) and row[5] == 'F'
        else:
            assert row[5] == 'T'
            energies.append(measure_step(lines, k))
        state = next(lines).split()
        assert state == ['UNCHANGED121', str(k), H(initial), H(initial), '1']
        assert read('STATE_AFTER_' + str(k) + '.bin') == initial
        assert read('REQUEST_BEFORE_' + str(k) + '.bin') == read('REQUEST_AFTER_' + str(k) + '.bin')
        observations.append(row)
    assert next(lines, None) is None
    maximum = max(abs(Decimal(v)) for e in energies for v in
                  e['cell_residuals'] + [e['skin_residual'], e['leaf_residual'], e['complete_external_residual']])
    assert maximum <= Decimal('1e-9')
    assert observations[1][4] == '3FA47AE147AE147B' and observations[1][6] == 'F'
    return dict(status='EXACT_FORWARD_CLOCK_AND_INDEPENDENT_DECLARED_SENSIBLE_ENERGY_VERIFIED',
                observations=observations, energy=energies, maximum_local_energy_residual=str(maximum),
                unchanged_actual_state_images=4, unchanged_actual_request_images=4,
                original_application_models=0, accepted_application_periods=0,
                whole_SWAP_energy_qualified=False, counterfactual_duration_not_a_workaround=True)


def run(work, raw, opt):
    assert not git('status', '--porcelain')
    actor = git('rev-parse', 'HEAD').decode().strip()
    cache = work/'science121-clock-core-cache-v1'
    prepared = json.loads((cache/'PREPARED121.json').read_bytes())
    build = work/('science121-forward-'+opt+'-v1')
    assert build.is_dir() and not list(build.iterdir())
    root = raw/opt
    root.mkdir(parents=True)
    compiler = Path(shutil.which('gfortran')).resolve()
    assert H(compiler.read_bytes()) == prepared['compiler']['sha256']
    for name, row in prepared['materialized'].items():
        assert H((cache/name).read_bytes()) == row['sha256']
    for path in prepared['unchanged_component_paths']:
        assert git('show', actor+':'+path) == git('show', prepared['unchanged_component_source']+':'+path)
    flags = ['-'+opt, '-ffree-line-length-none', '-ffp-contract=off', '-fcheck=all', '-march=x86-64', '-mtune=generic']
    q = dict(status='BEFORE_OPTIONAL_FORWARD_CLOCK_PROBE', actual_source=actor, opt=opt,
             compiler=prepared['compiler'], flags=flags, events=[], old_physics_compiles=0,
             original_periods_reexecuted=0, actual_original_application_models=0,
             optional_owner_compiles=2, neutral_caller_compiles=1, links=1, probe_processes=1,
             excluded_pair_actual_selections=0, whole_SWAP_energy_qualified=False)
    def save():
        (root/'EXECUTION121.json').write_text(json.dumps(q, indent=2)+'\n')
    def invoke(args, label, cwd):
        event = dict(label=label, argv=list(map(str, args)), cwd=str(cwd), status='BEFORE_PROCESS')
        q['events'].append(event)
        save()
        start = time.monotonic()
        with subprocess.Popen(event['argv'], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
            event.update(pid=process.pid, status='STARTED')
            save()
            try:
                out, err = process.communicate(timeout=45)
            except subprocess.TimeoutExpired:
                process.kill()
                out, err = process.communicate()
                event['timed_out'] = True
            event.update(status='TERMINAL', returncode=process.returncode,
                         wall_seconds=time.monotonic()-start, stdout_sha256=H(out), stderr_sha256=H(err))
            for stream, body in [('stdout', out), ('stderr', err)]:
                (root/(label+'.'+stream)).write_bytes(body)
            save()
        assert not event.get('timed_out') and event['returncode'] == 0, (label, event['returncode'], err[-3000:].decode(errors='replace'))
    paths = ['src/process/mod_soil_tissue_clock121.f90', 'src/process/mod_joint_soil_tissue_state121.f90',
             'tests/nomacro_energy20/fixture.f90', 'tests/nomacro_science121/forward_driver.f90',
             'tests/nomacro_science120/fixture_identity.inc', 'tests/nomacro_science120/emit119.inc',
             'tests/nomacro_science119/capture119.inc', 'tests/nomacro_science121/forward_gate.py',
             'integration/nomacro-science121/FORWARD_CLOCK_SOURCE_INVERSE_V1.json']
    q['actual_source_sha256'] = {p: H(git('show', actor+':'+p)) for p in paths}
    include = ['-I', build, '-I', cache/opt, '-I', R/'tests/nomacro_science120', '-J', build]
    new_objects = []
    for path in paths[:2]:
        obj = build/(Path(path).stem+'.o')
        invoke([compiler, *flags, *include, '-c', R/path, '-o', obj], Path(path).stem, build)
        new_objects.append(obj)
    q['actual_owner_product_sha256'] = {
        Path(path).stem+ext: H((build/(Path(path).stem+ext)).read_bytes())
        for path in paths[:2] for ext in ('.o', '.mod')}
    caller = build/'forward121.f90'
    caller.write_bytes(git('show', actor+':'+paths[2])+b'\n'+git('show', actor+':'+paths[3]))
    obj = build/'forward121.o'
    invoke([compiler, *flags, *include, '-c', caller, '-o', obj], 'caller', build)
    objects = [*sorted((cache/opt).glob('*.o')), *new_objects, obj]
    assert len(objects) == 14
    q['actual_link_input_sha256'] = {str(p): H(p.read_bytes()) for p in objects}
    exe = build/('forward121.exe' if os.name == 'nt' else 'forward121')
    invoke([compiler, *flags, *objects, '-o', exe], 'link', build)
    q['binary_sha256'] = H(exe.read_bytes())
    invoke([exe], 'clock', root)
    assert H(exe.read_bytes()) == q['binary_sha256']
    q['status'] = 'ACTUAL_FORWARD_CLOCK_TRIALS_COMPLETE_PENDING_INDEPENDENT_READ'
    save()
    result = inspect(lambda n: (root/n).read_bytes())
    (root/'INDEPENDENT121.json').write_text(json.dumps(result, indent=2)+'\n')
    q['status'] = result['status']
    save()
    print(json.dumps(dict(opt=opt, actual_source=actor, status=q['status'],
                         maximum_local_energy_residual=result['maximum_local_energy_residual'],
                         component_trials_produced=3, exact_forward_refusals=1,
                         whole_SWAP_energy_qualified=False)))
    return q


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--raw', type=Path, required=True)
    parser.add_argument('--opt', choices=['O0', 'O2'], required=True)
    args = parser.parse_args()
    run(args.work, args.raw, args.opt)
