"""Preserve actual local native/state/I/O/energy proof once, then read Git bytes."""
import argparse
import io
import json
from pathlib import Path
import subprocess
import zipfile
from tests.nomacro_science71.git_bytes import git, H, RetainedArchive
from tests.nomacro_science122.inspect_application import inspect
from app.joint_native122.host import source_composition122
R = Path(__file__).resolve().parents[2]


def retain(work, output):
    assert not git('status', '--porcelain')
    actor = git('rev-parse', 'HEAD').decode().strip()
    audit = work / 'science122-original-publication-audit-v1'
    raw = work / 'science122-original-application-raw-v1'
    independent = inspect(work, raw, audit / 'INDEPENDENT_APPLICATION_RETENTION122.json')
    cold = json.loads((raw / 'COLD122.json').read_bytes())
    assert cold['status'] == 'ACTUAL_NEW_NATIVE_COLD_TWO_PROFILES_FULL_DECLARED_PREFIX_ENERGY_PASS'
    local = json.loads((work / 'science122-runtime-seam-raw-v1/RUNTIME_DRIVER122.json').read_bytes())
    faults = json.loads((work / 'science122-publisher-faults-raw-v1/PUBLISHER_FAULTS122.json').read_bytes())
    assert local['status'] == 'REAL_RUNTIME_SEAM_TWO_PROFILES_PASS_NOT_NEW_PHYSICS_QUALIFICATION'
    assert faults['status'] == 'ACTUAL_C_PUBLISHER_FAILURE_STAGES_AND_SAME_ACCEPTED_PAIR_RETRY_PASS'
    files, bodies, physical = {}, {}, {}
    def add(name, body, path=None):
        assert name not in files
        digest = H(body)
        files[name] = dict(member='bodies/' + digest, bytes=len(body), sha256=digest)
        bodies.setdefault(digest, body)
        if path is not None:
            physical[name] = path
    for label, root in [('application', raw), ('runtime', work / 'science122-runtime-seam-raw-v1'),
                        ('publisher-faults', work / 'science122-publisher-faults-raw-v1')]:
        for path in sorted(root.rglob('*')):
            if path.is_file():
                add(label + '/' + path.relative_to(root).as_posix(), path.read_bytes(), path)
    for opt in ['O0', 'O2']:
        root = work / ('science122-publisher-' + opt + '-v1')
        for path in sorted(root.iterdir()):
            if path.is_file():
                add('products/' + opt + '/' + path.name, path.read_bytes(), path)
    for name in ['INDEPENDENT_APPLICATION122.json', 'INDEPENDENT_APPLICATION_RETENTION122.json', 'SOURCE_COMPOSITION122.json']:
        path = audit / name
        add('independent/' + name, path.read_bytes(), path)
    for root, name in [('science121-retained-energy112-cache-v1', 'MATERIALIZATION116.json'),
                       ('science122-retained-kernel116-cache-v1', 'MATERIALIZATION122.json')]:
        path = work / root / name
        add('input-binding/' + root + '/' + name, path.read_bytes(), path)
    for prefix in ['app/joint_native122', 'tests/nomacro_science122', 'integration/nomacro-science122']:
        for name in git('ls-tree', '-r', '--name-only', actor, prefix).decode().splitlines():
            add('actual-retention-source/' + name, git('show', actor + ':' + name))
    _, _, inverse = source_composition122()
    previous = dict(data='6681bf5d14fd40c9ba9f9978791a068edc25478a',
        path='integration/nomacro-science121/ACTUAL_FINAL_RECOVERY_V1.json',
        sha256='3fcc546f60eb20edc3c5add54ee8f0c64c5a8e5dd1fa9e02c49a725a9fcab7f7')
    assert H(git('show', previous['data'] + ':' + previous['path'])) == previous['sha256']
    mf = dict(schema='SCIENCE122_LOCAL_ORIGINAL_NATIVE_PUBLICATION_AND_FULL_DECLARED_ENERGY_V1',
        actual_retention_source=actor, files=files, independent_read=independent,
        actual_cold=cold, runtime_seam=local, actual_C_publisher_faults=faults,
        complete_original_controller_inverses=inverse, previous_science121_final=previous,
        source_authority='Original E112 heat worker and SCIENCE116 abortable water kernel, no physical recompilation',
        original_failure_and_tentative_and_accepted_but_not_durable_roles_preserved=True,
        historical_scientific_equivalence='NOT_QUALIFIED', whole_SWAP_energy_qualified=False,
        canonically_admitted=False, excluded_pair_actual_selections=0, root_task_active=True)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr('MANIFEST.json', json.dumps(mf, indent=2) + '\n')
        for digest, body in sorted(bodies.items()):
            z.writestr('bodies/' + digest, body)
    body = buffer.getvalue()
    assert len(body) < 32 * 1024**2
    name = 'SCIENCE122_LOCAL_ORIGINAL_NATIVE_PUBLICATION_AND_FULL_DECLARED_ENERGY_V1.zip'
    archive_path = 'integration/nomacro-science122/RAW/' + name
    ref = 'refs/heads/codex/nomacro-science122-local-native-publication-data-v1'
    assert not git('for-each-ref', '--format=%(refname)', ref)
    def g(*args, body=None):
        return subprocess.check_output(['git', *args], cwd=R, input=body)
    blob = g('hash-object', '-w', '--stdin', body=body).decode().strip()
    tree = g('mktree', body=f'100644 blob {blob}\t{name}\n'.encode()).decode().strip()
    for directory in ['RAW', 'nomacro-science122', 'integration']:
        tree = g('mktree', body=f'040000 tree {tree}\t{directory}\n'.encode()).decode().strip()
    parents = {actor, previous['data']}
    for path in ['science121-retained-energy112-cache-v1/MATERIALIZATION116.json',
                 'science122-retained-kernel116-cache-v1/MATERIALIZATION122.json']:
        parents.add(json.loads((work / path).read_bytes())['retained']['data'])
    args = ['commit-tree', tree]
    for parent in sorted(parents):
        args += ['-p', parent]
    data = g(*args, body=b'Retain actual original native preparation abort, accepted publication retry, own cold continuation and complete unchanged warm energy; no whole historical equivalence claim\n').decode().strip()
    g('update-ref', ref, data, '0' * 40)
    pin = dict(data=data, ref=ref, path=archive_path,
        blob=blob, bytes=len(body), sha256=H(body), logical_files=len(files),
        actual_original_thermal_prefixes=independent['actual_original_thermal_prefixes'] + cold['thermal_prefixes'],
        actual_preparation_aborts=2, actual_accepted_publication_failures_and_retries=2,
        accepted_changed_suffix_days=6, physical_units_compiled=0, C_publisher_test_compiles=2,
        whole_SWAP_energy_qualified=False, canonically_admitted=False)
    archive = RetainedArchive(pin)
    for logical, row in files.items():
        actual = archive.read(logical)
        assert len(actual) == row['bytes'] and H(actual) == row['sha256']
        if logical in physical:
            assert actual == physical[logical].read_bytes()
    pin['all_actual_Git_and_physical_bytes_read_back'] = True
    output.write_text(json.dumps(pin, indent=2) + '\n')
    g('push', 'origin', ref + ':' + ref)
    print(json.dumps(pin))
    return pin


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--work', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    retain(a.work, a.output)
