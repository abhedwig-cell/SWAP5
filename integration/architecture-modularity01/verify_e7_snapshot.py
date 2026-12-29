"""Preserve the frozen E7 publication and check the modular application independently."""
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile

import verify_scope as scope

ROOT = scope.R
PUBLICATION = '520922add5b2e35aac2e54bb52585b23e83de44a'
ORACLE = 'tests/publication/validate_pub_gc_e7_current_canonical_reconciliation.py'
MANIFEST = 'docs/publication/PUB_GC_REPRODUCIBILITY_MANIFEST.json'
LIVE = 'tests/publication/validate_pub_gc_e7_component_domain.py'
DRAFT = 'docs/publication/PUB_GC_COUPLE_MANUSCRIPT_DRAFT.md'
PROGRAMME = 'docs/publication/PUBLICATION_PROGRAMME.md'
WU04 = 'integration/audits/PPA_WU04_STATUS.json'
BOOTSTRAP = 'src/runtime/mod_fmr_production_application_bootstrap.f90'
BACKEND = 'src/runtime/mod_fmr_serialized_reference_backend.f90'
TEMPORAL = 'src/solver/mod_reference_richards_temporal_indicator.f90'


def frozen_paths():
    # The original oracle uses literal input paths and manifest indirection.
    script = scope.git('show', PUBLICATION + ':' + ORACLE)
    manifest = json.loads(scope.git('show', PUBLICATION + ':' + MANIFEST))
    paths = set(re.findall(r'"((?:docs|src|tests|integration)/[^"]+?)"', script.decode()))
    paths.update(asset['path'] for asset in manifest['publication_assets'].values()
                 if isinstance(asset, dict) and 'path' in asset)
    paths.update((ORACLE, manifest['E7']['result']['narrative_path']))
    assert len(paths) == 47
    return sorted(paths)


def verify_delta(old, current, envelope, entries):
    # The complete live tree, including these six postimages, is pinned by
    # verify_scope. Keep every other historical input identical.
    assert old.keys() == current.keys()
    for path, data in current.items():
        assert scope.entry(data) == entries[path], path
    assert {p for p in old if old[p] != current[p]} == {
        BOOTSTRAP, BACKEND, TEMPORAL, DRAFT, PROGRAMME, WU04}
    for path in (DRAFT, PROGRAMME):
        lines = iter(current[path].splitlines())
        assert all(line in lines for line in old[path].splitlines()), path
    for path in envelope['anti_drift_paths']:
        text = current[path].decode().lower()
        assert all(phrase.lower() not in text for phrase in envelope['forbidden']), path
    authority = json.loads(current[WU04])
    update = authority.pop('bounded_int12c_application_admission_20261016')
    assert authority == json.loads(old[WU04])
    assert update['pr'] == 1009 and 'mode2' in update['scope']
    assert update['general_SWINTER_envelope_changed'] is False
    assert update['full_legacy_capability_closure'] is False
    # The separate mode-1 prescribed groundwater route was added after E7.
    # Check the now distinct profiles in addition to the live rejection guards.
    source = re.sub(r'[\s&]+', '', re.sub(r'!.*', '', current[BOOTSTRAP].decode())).lower()
    for profile, mode in [('groundwater', 5), ('prescribed_qbot', 2)]:
        assert f'{profile}_profile={profile}_profile.and.config%tiles(i)%parameters%bottom_mode=={mode}' in source
    assert ('standalone_profile=standalone_profile.and.(config%tiles(i)%parameters%bottom_mode==7.or.'
            '(config%tiles(i)%parameters%bottom_mode==1.and.config%tiles(i)%parameters%prescribed_groundwater_active))') in source
    assert 'tile%parameters%boesten_evaporation_active' in source
    assert 'if(tile%parameters%bottom_mode==5)return' in source


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    source = scope.check()
    scope.require_commit(PUBLICATION)
    paths = frozen_paths()
    with tempfile.TemporaryDirectory() as temp:
        prior = Path(temp) / 'published'
        subprocess.run(['git', 'worktree', 'add', '--no-checkout', '--detach', str(prior), PUBLICATION],
                       cwd=ROOT, check=True)
        try:
            subprocess.run(['git', 'sparse-checkout', 'set', '--no-cone', '--stdin'], cwd=prior,
                           input=''.join('/' + p + '\n' for p in paths), text=True, check=True)
            subprocess.run(['git', 'checkout', '--quiet', '--detach', PUBLICATION], cwd=prior, check=True)
            print('Historical E7 publication check only', PUBLICATION, flush=True)
            envelope = runpy.run_path(str(prior / ORACLE))
            historical = {p: (prior / p).read_bytes() for p in paths}
        finally:
            subprocess.run(['git', 'worktree', 'remove', str(prior)], cwd=ROOT, check=True)
    print('Current E7 component-domain check', source['actual_head'], flush=True)
    current = {p: (ROOT / p).read_bytes() for p in paths}
    verify_delta(historical, current, envelope, scope.tree(source['actual_head']))
    subprocess.run([sys.executable, '-B', LIVE], cwd=ROOT, check=True)
    print('E7_CURRENT_COMPONENT_LIMIT_PRESERVED_PUBLICATION_MANIFEST_HISTORICAL_ONLY')


if __name__ == '__main__':
    main()
