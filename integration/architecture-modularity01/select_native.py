"""Reuse a retained native qualification only for unchanged execution inputs."""
import json
import os
from pathlib import Path
import subprocess

R = Path(__file__).resolve().parents[2]
QUALIFIED = '7b2c57d8371dfc7e81928f58015eb2fa50e91ffc'
WORKFLOW = '.github/workflows/architecture-modularity01.yml'
RECIPE = { 'integration/architecture-modularity01/' + name for name in
           ('run_probes.py', 'run_linked_probe.py', 'run_native_checks.py') }
SOURCE_DISPATCH_ONLY = {'tests/fci/verify_fsi35_macro_gated_successor.py'}
# These Python normal-project owners are absent from this actual fixture/native
# compile and execution closure. Their own original-provider public35/cold gates
# remain mandatory; unchanged core CPP proof does not qualify that application.
PUBLIC_APP_OWNERS={'app/hybrid_water/daily_host.py','app/hybrid_water/daily_coupling.py',
                   'app/hybrid_water/original_typed_build.py','app/hybrid_water/private_process_state10.py',
                   'integration/architecture-modularity01/private_owner_probe10.f90',
                   'integration/architecture-modularity01/season_witness11.f90'}


def requires_native(changed, old_workflow, new_workflow):
    # Source dispatch changes are independently exact/inverse guarded. They do
    # not appear in the actual native compilation or execution closure.
    for path in changed:
        if path in SOURCE_DISPATCH_ONLY or path in PUBLIC_APP_OWNERS:
            continue
        if path.startswith(('src/', 'app/', 'tests/')) or path.endswith('.f90') or path in RECIPE:
            return True
        if path == WORKFLOW:
            if old_workflow.split(b'  native:\n', 1)[1] != new_workflow.split(b'  native:\n', 1)[1]:
                return True
    return False


def main():
    from verify_scope import require_commit
    require_commit(QUALIFIED)
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=R)

    # The source guard runs immediately before selection and refuses unrelated
    # additions, altered prior workflows and all unqualified production changes.
    receipt = json.loads(git('show', 'HEAD:integration/architecture-modularity01/CI09_QUALIFIED_RECEIPT.json'))
    assert receipt['head'] == QUALIFIED
    assert next(row for row in receipt['runs'] if row['id']==49600660483)['conclusion']=='success'
    native = [row for row in receipt['artifacts'] if row['path'].endswith(('O0_RAW.zip', 'O2_RAW.zip'))]
    assert len(native) == 2
    for row in native:
        reports = row['reports']
        model = next(value for path, value in reports.items() if path.endswith('REPORT.json'))
        restart = next(value for path, value in reports.items() if path.endswith('NATIVE_CHECKS.json'))
        assert model['status'] == 'ALL_PASS' and restart['status'] == 'PASS'
    changed = git('diff', '--name-only', QUALIFIED, 'HEAD').decode().splitlines()
    selected = requires_native(changed, git('show', QUALIFIED + ':' + WORKFLOW), git('show', 'HEAD:' + WORKFLOW))
    result = {'qualified_native_head': QUALIFIED, 'changed_since_qualified_native': changed,
              'native_required': selected,
              'role': 'SELECTED_CHANGED_EXECUTION_INPUT' if selected else 'INHERITED_UNCHANGED_NATIVE_INPUTS; no fresh native PASS',
              'source_guard_and_FSI35_original_native_preservation_remain_separate': True}
    result['normal_public_original_provider_gates_qualified_by_this_selector']=False
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
            output.write('native_required=' + str(selected).lower() + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
