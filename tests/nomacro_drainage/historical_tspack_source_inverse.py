"""Complete physical-source inverse to admitted M16, with explicit new-policy branches.

This proves unchanged old-policy source, not rebinding of an old BUILD identity
to the current host. Current host identity requirements remain effective.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess

R = Path(__file__).resolve().parents[2]
PARENT = 'bd9b3b2e74e93fccb8bbcc8b06822efcd740f349'
SCIENTIFIC = '35df9496e03dd99f334d416b99e7cf976e64dafb'
SURFACES = ('app', 'src', 'tools', 'reference')
ADDED = {
    'app/hybrid_water/corrected_tspack.py',
    'app/hybrid_water/original_tillage_checkpoint.py',
    *('reference/swap-4.3.1/patches/' + patch + '/' + file
      for patch in ('NOMACRO-TSPACK-OPTIONAL-COSH-01', 'NOMACRO-TSPACK-WORKSPACE-01')
      for file in ('manifest.json', 'source.py')),
}
CHANGED = {'app/hybrid_water/daily_host.py', 'app/hybrid_water/daily_coupling.py'}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=R)


def replace_once(raw, after, before):
    assert raw.count(after.encode()) == 1
    return raw.replace(after.encode(), before.encode(), 1)


def inverse(path, raw):
    if path.endswith('/daily_host.py'):
        raw = replace_once(raw,
            'from corrected_tspack import POLICY as CORRECTED_TSPACK_SOIL_TABLE_POLICY\n'
            'SOIL_TABLE_POLICIES = (ORIGINAL_SOIL_TABLE_POLICY,PCHIP_SOIL_TABLE_POLICY,CORRECTED_TSPACK_SOIL_TABLE_POLICY)\n',
            'SOIL_TABLE_POLICIES = (ORIGINAL_SOIL_TABLE_POLICY,PCHIP_SOIL_TABLE_POLICY)\n')
        raw = replace_once(raw,
            '    if project.soil_table_policy == CORRECTED_TSPACK_SOIL_TABLE_POLICY:\n'
            '        from corrected_tspack import source as corrected_table_source\n'
            "        (output/'sptabulated.f90').write_bytes(corrected_table_source((donor_build/'swap-selected/sptabulated.f90').read_bytes()))\n"
            "        patched.insert(0,'sptabulated')\n", '')
        raw = replace_once(raw,
            '        if project.soil_table_policy == CORRECTED_TSPACK_SOIL_TABLE_POLICY:\n'
            '            from corrected_tspack import identity as corrected_table_identity\n'
            "            build_identity['soil_table_correction'] = corrected_table_identity()\n", '')
    elif path.endswith('/daily_coupling.py'):
        raw = replace_once(raw,
            '        if project.soil_table_policy == h.CORRECTED_TSPACK_SOIL_TABLE_POLICY:\n'
            '            from corrected_tspack import identity as corrected_table_identity\n'
            "            if identity.get('soil_table_correction') != corrected_table_identity():\n"
            "                raise ValueError('Bundle ordered original TSPACK correction differs')\n", '')
    else:
        raise AssertionError('Unregistered changed physical source: ' + path)
    return raw


def audit():
    head = git('rev-parse', 'HEAD').decode().strip()
    assert not git('status', '--porcelain=v1', '--untracked-files=all')
    assert not git('for-each-ref', '--format=%(refname)', 'refs/replace')
    paths = git('diff', '--name-only', PARENT, head, '--', *SURFACES).decode().splitlines()
    assert set(paths) == ADDED | CHANGED
    entries = {}
    for path in paths:
        raw = git('show', head + ':' + path)
        assert raw == git('show', SCIENTIFIC + ':' + path), 'Changed scientific producer source: ' + path
        working = (R/path).read_bytes()
        assert working.replace(b'\r\n', b'\n') == raw
        if path.endswith('.py'):
            ast.parse(raw, filename=path)
        if path in CHANGED:
            assert inverse(path, raw) == git('show', PARENT + ':' + path)
        entries[path] = dict(git_sha256=hashlib.sha256(raw).hexdigest(),
                             actual_working_sha256=hashlib.sha256(working).hexdigest(),
                             role='complete_literal_inverse' if path in CHANGED else 'explicit_new_source')
    # The tillage component is deliberately not dispatched by any active caller.
    references = subprocess.run(['git', 'grep', '-l', 'original_tillage_checkpoint', head,
                                 '--', 'app', 'src', 'tools'], cwd=R, capture_output=True)
    assert references.returncode == 1 and not references.stdout and not references.stderr
    assert git('rev-parse', 'HEAD').decode().strip() == head
    return dict(status='COMPLETE_CURRENT_PHYSICAL_SOURCE_INVERSE_TO_ADMITTED_M16_PASS',
                actual_observer=head, admitted_parent=PARENT, actual_scientific_producer=SCIENTIFIC,
                changed_physical_files=entries, other_physical_sources_exact_to_parent=True,
                previous_original_and_PCHIP_policy_branches_literal_exact=True,
                old_BUILD_identity_rebound=False, old_raw_scientific_producer_rebound=False,
                inactive_tillage_component_not_frontend_admitted=True,
                source_identity_projection=False, compiler_executions=0, model_executions=0,
                whole_historical_completion='PARTIAL', whole_scientific_equivalence='NOT_QUALIFIED')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = audit()
    with args.output.open('x', encoding='utf8') as stream:
        json.dump(result, stream, indent=2); stream.write('\n')
    print(result['status'], flush=True)
