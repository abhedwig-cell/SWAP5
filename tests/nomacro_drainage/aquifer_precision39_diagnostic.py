"""Observe actual persisted V3 retry eligibility on only failed Linux day1054."""
from contextlib import ExitStack
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

R = Path(os.environ['SWAP5_AQ39_ORIGINAL_CONTROLLER']).resolve()
sys.path[:0] = [str(R / 'tests/nomacro_drainage'), str(R / 'tests/nomacro_scheduled_subsurface'),
               str(R / 'app/hybrid_water')]
from aquifer_exchange29_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from explicit_bottom9_runtime import m

PRODUCER = 'efe54107a920d83d94690126c2853491b07d0a43'
SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--reference-work', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    git = lambda *v: subprocess.check_output(['git', *v], cwd=R)
    head = git('rev-parse', 'HEAD').decode().strip()
    assert head == PRODUCER
    observer_source=os.environ['SWAP5_AQ39_OBSERVER_SOURCE']
    assert len(observer_source)==40
    assert not git('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    assert not git('diff', '--name-only', PRODUCER, head, '--', 'app', 'src', 'tools', 'reference')
    args.output.mkdir()
    original = Path('/home/runner/work/_temp/exchange29-bracket')
    assert not original.exists() and str(original.parent) == os.environ['RUNNER_TEMP']
    with ExitStack() as stack:
        artifact = Archive(GitArchiveSource(R, '243a3d325c626645c107ae18da86510afa786c32'), 'AQUIFER_EXCHANGE29_BRACKET_FIRST_UBUNTU_O0_ORIGINAL_V1', stack)
        assert artifact.record['sha256'] == '50c6ddd0e65ad6645653552694ea4643ebe046c1be20ea22d492ba05787c4900'
        for name in artifact.names:
            relative = PurePosixPath(name)
            assert not relative.is_absolute() and '..' not in relative.parts
            target = original / name
            assert target.resolve().is_relative_to(original)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(artifact.get(name))
            if target.name.startswith('day_') or target.name == 'original_aquifer_reader':
                target.chmod(0o755)
    profile = original / 'runtime/soil-transfer-first35'
    first = json.loads((profile / 'RESULT.json').read_bytes())
    assert first['actual_source'] == first['actual_binary_producer_source'] == PRODUCER
    project = m.e.load(first['input_root'], original_output=True,
                       time_step_policy=first['time_step_policy'],
                       water_polish_policy=first['water_polish_policy'])
    bundle = Path(first['build_root'])
    meta, case = m.validate_bundle(bundle, args.reference_work, project)
    assert SHA((bundle / 'BUILD.json').read_bytes()) == first['actual_BUILD_sha256']
    origin = original / 'runtime/soil-transfer-full/continuation/accepted-column-1-day-1053.zip'
    origin_sha = SHA(origin.read_bytes())
    receipt = m.h.verify_checkpoint(origin, 1053, meta['binding'], args.output / 'origin1053')
    assert receipt['day'] == 1053 and receipt['committed'] is True
    q = dict(status='RUNNING_BOUNDED_ORIGINAL_FAILED_DAY1054_TERMS_DIAGNOSTIC', actual_observer=observer_source, actual_original_controller=head,
             actual_original_binary_producer=PRODUCER, original_official_run=46726858897,
             original_official_artifact=15530048420, original_BUILD_sha256=first['actual_BUILD_sha256'],
             original_checkpoint_day=1053, original_checkpoint_sha256=origin_sha,
             original_source_BUILD_or_native_envelopes_rewritten=False,
             original_executable_file_or_physical_state_rewritten=False,
             debugger_breakpoint_instrumentation=True, compiler_executions=0,
             qualified_original_primary_days_repeated=0, selected_attempted_model_days=1, contexts=[])
    save = lambda: (args.output / 'RESULT.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
    save()
    donor = m.h.executable(bundle, 'day_donor')
    donor_sha = SHA(donor.read_bytes())
    gdb = shutil.which('gdb')
    assert gdb
    (args.output / 'actual-gdb-version.txt').write_bytes(subprocess.check_output([gdb, '--version']))
    observer = Path(__file__).with_name('aquifer_precision39_terms_gdb_observer.py')
    assert observer.read_bytes()==git('show',observer_source+':tests/nomacro_drainage/aquifer_precision39_terms_gdb_observer.py')
    assert Path(__file__).read_bytes()==git('show',observer_source+':tests/nomacro_drainage/aquifer_precision39_diagnostic.py')
    commands = args.output / 'observation.gdb'
    commands.write_text('python\nexec(compile(open(' + json.dumps(str(observer)) +
                        ', "rb").read(), ' + json.dumps(str(observer)) +
                        ', "exec"))\nend\n', encoding='utf8')
    real_start = m.h.start_process
    for label, instrumented in [('original-cold-gdb-terms-observation', True)]:
        out = args.output / label
        out.mkdir()
        trace = out / 'actual-persisted-v3-exported28terms.jsonl'
        os.environ['SWAP5_AQ29_TERMS_OUTPUT'] = str(trace)
        def start(stack, command, directory, name, *, direct_identity=None):
            if instrumented and Path(command[0]).resolve() == donor.resolve():
                assert direct_identity is None
                command = [gdb, '--quiet', '--batch', '--nx', '--return-child-result',
                           '-x', str(commands),
                           '--args', *command]
            return real_start(stack, command, directory, name, direct_identity=direct_identity)
        started = time.perf_counter()
        m.h.start_process = start
        observed = dict(kind=label, instrumented=instrumented)
        try:
            result, seconds = m.bounded(120, lambda: m.h.run(
                donor, m.h.executable(bundle, 'day_kernel'), case, out, 1054,
                checkpoint_day=1053, origin=args.output / 'origin1053', origin_receipt=receipt,
                runtime=True, publish_day=1054, checkpoint_binding=meta['binding'],
                model=project.model, project=project))
            observed.update(original_process_returned=True, actual_result=result, seconds=seconds)
        except Exception as error:
            observed.update(original_process_returned=False, error=repr(error))
        finally:
            m.h.start_process = real_start
            observed['seconds'] = time.perf_counter() - started
            observed['actual_observation_records'] = len(trace.read_bytes().splitlines()) if trace.exists() else 0
            q['contexts'].append(observed)
            save()
        assert SHA(donor.read_bytes()) == donor_sha and SHA(origin.read_bytes()) == origin_sha
        assert SHA((bundle / 'BUILD.json').read_bytes()) == first['actual_BUILD_sha256']
        assert b'HYBRID_READY' in (out / 'original/donor.stdout').read_bytes()
    assert q['contexts'][0]['actual_observation_records'] > 0, 'No original candidate terms observed'
    q['status'] = 'CENSORED_OR_FAILED_ORIGINAL_DAY1054_EXPORTED28TERMS_DIAGNOSTIC_NOT_MODEL_QUALIFICATION'
    save()
    assert head == git('rev-parse', 'HEAD').decode().strip()
    print(q['status'], flush=True)


if __name__ == '__main__':
    main()
