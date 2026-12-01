"""Actual source-only emitter inverse for the separate AQ29 daily trial policy."""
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
from ria12_aquifer_dtmax_trial import POLICY, ANCHOR, TRIAL
from ria12_aquifer_terminal_water import POLICY as OLD
SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def main():
    p = argparse.ArgumentParser()
    for name in ['inputs', 'reference-work', 'output']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args(); a.output.mkdir()
    git = lambda *v: subprocess.check_output(['git', *v], cwd=R)
    head = git('rev-parse', 'HEAD').decode().strip()
    assert not git('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    manifest = json.loads(git('show', head + ':integration/f-ci/nomacro-complete01/AQUIFER_EXCHANGE29_DTMAX_ADAPTER_EDITS_V1.json'))
    for name, item in manifest['files'].items():
        assert git('show', manifest['parent'] + ':' + name).decode() == item['whole_parent_text']
        assert git('show', head + ':' + name).decode() == item['whole_new_text']
    assert not git('diff', '--name-only', manifest['parent'], head, '--', 'src', 'reference',
                   'app/hybrid_water/ria12_aquifer_terminal_water.py', 'app/hybrid_water/ria12_water_polish.py')
    records = []; real = subprocess.run
    for case in ['soil-transfer', 'box-release']:
        captures = {}
        for label, policy in [('original', OLD), ('new', POLICY)]:
            project = experimental.load(a.inputs / case, original_output=True, water_polish_policy=policy)
            target = a.output / (case + '-' + label); target.mkdir()
            def no_compiler(command, *args, **kwargs):
                assert Path(command[0]).name.lower() in ['git', 'git.exe'], ('Source-only subprocess', command[0])
                return real(command, *args, **kwargs)
            subprocess.run = no_compiler
            try:
                q = host.build(a.reference_work, target, budget_retry=True, shared_pond_transfer=False,
                               refresh_macro_final=False, runtime_checkpoint=True, donor_opt='O0', kernel_opt='O0',
                               project=project, source_only=True)
            finally:
                subprocess.run = real
            assert q['compiler_executions'] == q['model_executions'] == 0 and not list(target.glob('*.o'))
            (target / 'RESULT.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
            captures[label] = (project, target, q)
        old, new = captures['original'], captures['new']
        assert old[0].case != new[0].case and old[2]['generated'].keys() == new[2]['generated'].keys()
        changed = []
        for name in old[2]['generated']:
            before, after = (old[1] / name).read_bytes(), (new[1] / name).read_bytes()
            if before != after:
                assert name == 'timecontrol.f90'
                assert before.decode('cp1252').count(ANCHOR) == 1
                assert before.decode('cp1252').replace(ANCHOR, TRIAL).encode('cp1252') == after
                changed.append(name)
        assert changed == ['timecontrol.f90']
        for field in ['donor_flags', 'unchanged_donor_objects', 'donor_modules', 'ttutil_modules', 'ttutil_library']:
            assert old[2][field] == new[2][field], field
        records.append(dict(case=case, changed_generated_files=changed, all_other_generated_bytes_flags_SDK_literal=True,
                            original_case=old[0].case, distinct_new_case=new[0].case,
                            compiler_executions=0, model_executions=0))
    q = dict(status='TWO_ACTUAL_SOURCE_EMISSIONS_ONLY_ONE_DAILY_SEED_ASSIGNMENT_CHANGED_ALL_CRITERIA_LITERAL_NO_COMPILER',
             actual_source=head, actual_controller_sha256=SHA(Path(__file__).read_bytes()), contexts=records,
             water_chemical_clock_nonlinear_limits_relaxed=False, compiler_executions=0, model_executions=0)
    (a.output / 'RESULT.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
    print(q['status'], flush=True)


if __name__ == '__main__': main()
