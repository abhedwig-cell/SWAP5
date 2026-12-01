"""Actual source emissions versus genuine compiled original/terminal bundles."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'app/hybrid_water')]
import daily_host as host
import experimental_project as experimental
import ria12_aquifer_terminal_water as terminal
from implicit_conductivity_retry import headcalc_source, time_source

SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    for key in ('input', 'reference-work', 'original-profiles', 'terminal-profiles', 'source-root', 'output'):
        parser.add_argument('--' + key, type=Path, required=True)
    args = parser.parse_args()
    git = lambda *values: subprocess.check_output(['git', *values], cwd=R)
    head = git('rev-parse', 'HEAD').decode().strip()
    assert not git('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    reports = []
    real_run = subprocess.run
    compile_commands = []

    def observe(command, *values, **keywords):
        if Path(command[0]).name.lower() in ('gfortran', 'gfortran.exe', 'gcc', 'gcc.exe'):
            compile_commands.append(command)
            raise AssertionError(('Source-only invoked compiler', command))
        return real_run(command, *values, **keywords)

    try:
        subprocess.run = observe
        for opt in ('O0', 'O2'):
            original = json.loads((args.original_profiles / (opt + '-soil-transfer-v3') / 'RESULT.json').read_bytes())
            current = json.loads((args.terminal_profiles / (opt + '-soil-transfer-full35') / 'RESULT.json').read_bytes())
            old_build, new_build = Path(original['build_root']), Path(current['build_root'])
            old_meta = json.loads((old_build / 'BUILD.json').read_bytes())['identity']
            new_meta = json.loads((new_build / 'BUILD.json').read_bytes())['identity']
            emissions = {}
            for label, policy, actual in (('default', host.ALWAYS_WATER_POLISH, old_meta),
                                          ('terminal', terminal.POLICY, new_meta)):
                project = experimental.load(args.input, original_output=True, water_polish_policy=policy)
                target = args.source_root / (opt + '-' + label)
                target.mkdir()
                record = host.build(args.reference_work, target, budget_retry=True,
                                    shared_pond_transfer=False, refresh_macro_final=False,
                                    runtime_checkpoint=True, donor_opt=opt, kernel_opt=opt,
                                    project=project, source_only=True)
                assert record['compiler_executions'] == record['model_executions'] == 0
                assert not list(target.glob('*.o')) and not list(target.glob('*.exe'))
                assert record['generated'] == actual['donor_generated']
                for key in ('donor_flags', 'donor_modules', 'ttutil_modules', 'ttutil_library'):
                    assert record[key] == actual[key], (opt, label, key)
                assert record['unchanged_donor_objects'] == actual['donor_objects']
                emissions[label] = record
            old_names = set(old_meta['donor_generated'])
            assert set(new_meta['donor_generated']) == old_names | {terminal.MODULE + '.f90', 'timecontrol.f90'}
            changed = {name for name in old_names if (old_build / name).read_bytes() != (new_build / name).read_bytes()}
            assert changed == {'headcalc.f90'}, changed
            before = (old_build / 'headcalc.f90').read_text(encoding='cp1252')
            anchor = '   use hybrid_step_budget, only: projected_water_residual'
            assert before.count(anchor) == 1
            expected = before.replace(anchor, '   use ' + terminal.MODULE + ',only:terminal_water_residual\n' + anchor, 1)
            anchor = '         if (abs(budget_total+budget_step)>1d-10*(t1900-budget_start+dt)) flnonconv=.true.'
            assert expected.count(anchor) == 1
            expected = expected.replace(anchor, anchor + '\n         if(abs(terminal_water_residual())>1d-10*(t1900-budget_start+dt))flnonconv=.true.', 1)
            expected = headcalc_source(expected).replace('swmacro==0.and.swkimpl==1', 'swmacro==0.and.swkimpl==0')
            assert expected == (new_build / 'headcalc.f90').read_text(encoding='cp1252')
            original_time = args.reference_work / 'build/swap-selected/timecontrol.f90'
            assert SHA((args.reference_work / 'build/swap-obj/timecontrol.o').read_bytes()) == old_meta['donor_objects']['timecontrol.o']
            expected = time_source(original_time.read_text(encoding='cp1252')).replace('swmacro==0.and.swkimpl==1', 'swmacro==0.and.swkimpl==0')
            assert expected == (new_build / 'timecontrol.f90').read_text(encoding='cp1252')
            assert terminal.source() == (new_build / (terminal.MODULE + '.f90')).read_text(encoding='cp1252')
            reports.append(dict(optimization=opt, actual_original_binary_producer=original['actual_binary_producer_source'],
                                actual_terminal_binary_producer=current['actual_binary_producer_source'],
                                original_BUILD_sha256=SHA((old_build / 'BUILD.json').read_bytes()),
                                terminal_BUILD_sha256=SHA((new_build / 'BUILD.json').read_bytes()),
                                all_other_generated_bytes_exact=True, complete_source_inverse=True,
                                actual_source_emissions=emissions))
    finally:
        subprocess.run = real_run
    assert not compile_commands
    result = dict(status='FOUR_ACTUAL_EMISSIONS_EXACT_TO_ORIGINAL_AND_TERMINAL_COMPILED_IMAGES_NO_COMPILER_OR_MODEL_PASS',
                  actual_observer=head, actual_controller_sha256=SHA(Path(__file__).read_bytes()),
                  contexts=reports, compiler_executions=0, model_executions=0,
                  actual_compiled_producer_BUILD_or_native_identity_rewritten=False)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf8')
    assert head == git('rev-parse', 'HEAD').decode().strip()
    print(result['status'], flush=True)


if __name__ == '__main__':
    main()
