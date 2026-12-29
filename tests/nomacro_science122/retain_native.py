"""Retain both original native sources and the original Ubuntu refusal role."""
import argparse
import io
import json
from pathlib import Path
import subprocess
import zipfile
from tests.nomacro_science71.git_bytes import git, H, RetainedArchive
R = Path(__file__).resolve().parents[2]


def retain(work, output):
    assert not git('status', '--porcelain')
    actor = git('rev-parse', 'HEAD').decode().strip()
    audit = work / 'science122-original-publication-audit-v1'
    hosts = {system: json.loads((audit / ('INDEPENDENT_' + system.upper() + '_NATIVE122.json')).read_bytes())
             for system in ['Windows', 'Ubuntu']}
    assert all(v['status'] == 'INDEPENDENT_ACTUAL_HTTP_ORIGINAL_NATIVE_PREPARATION_ABORT_PUBLICATION_RETRY_COLD_FULL_DECLARED_ENERGY_PASS' for v in hosts.values())
    files, bodies, physical = {}, {}, {}
    def add(name, body, path=None):
        assert name not in files
        digest = H(body)
        files[name] = dict(member='bodies/' + digest, bytes=len(body), sha256=digest)
        bodies.setdefault(digest, body)
        if path is not None:
            physical[name] = path
    original_custodies = {}
    for label, root, custody in [
            ('first', work / 'science122-native-first-original-http-v1', 'ORIGINAL_HTTP_CUSTODY122_FIRST.json'),
            ('ubuntu', work / 'science122-native-ubuntu-original-http-v1', 'ORIGINAL_HTTP_CUSTODY122_UBUNTU.json')]:
        original_custodies[label] = json.loads((root / custody).read_bytes())
        for path in sorted(root.iterdir()):
            if path.is_file():
                add('original-http/' + label + '/' + path.name, path.read_bytes(), path)
        for row in original_custodies[label]['original_HTTPs']:
            with zipfile.ZipFile(root / (str(row['artifact']) + '.zip')) as z:
                index = json.loads((root / (str(row['artifact']) + '-MEMBERS.json')).read_bytes())
                assert z.testzip() is None
                assert set(index) == {n for n in z.namelist() if not n.endswith('/')}
                for name, item in index.items():
                    body = z.read(name)
                    assert len(body) == item['bytes'] and H(body) == item['sha256']
                result = json.loads(z.read('NATIVE122.json'))
                assert result['actual_source'] == original_custodies[label]['actual_source']
                if row['artifact'] == 16772012576:
                    assert result['status'] == 'NATIVE122_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED'
                    assert 'Unsupported original native122 profile' in result['exception']
                    assert result['application'] == {} and result['runtime_seam']['model_executions'] == 0
                else:
                    assert result['status'].endswith('COMPLETE_DECLARED_ENERGY_PASS')
    for name in ['NATIVE_FIRST_WINDOWS_LOG122.json', 'NATIVE_UBUNTU_FAILURE_LOG122.json',
                 'NATIVE_UBUNTU_EXTENSION_LOG122.json', 'INDEPENDENT_WINDOWS_NATIVE122.json',
                 'INDEPENDENT_UBUNTU_NATIVE122.json', 'INDEPENDENT_NATIVE_FIRST122_SUMMARY.json',
                 'ACTUAL_NATIVE112_PROFILE_IDENTITIES122.json',
                 'INDEPENDENT_WINDOWS_NATIVE122_FIRST_READER_REFUSAL.json']:
        path = audit / name
        add('independent-and-full-logs/' + name, path.read_bytes(), path)
    for prefix in ['app/joint_native122', 'tests/nomacro_science122', 'integration/nomacro-science122']:
        for name in git('ls-tree', '-r', '--name-only', actor, prefix).decode().splitlines():
            add('actual-retention-source/' + name, git('show', actor + ':' + name))
    preservation = json.loads((R / 'integration/nomacro-science122/HOST_PROFILE_EXTENSION_INVERSE_V1.json').read_bytes())
    assert preservation['complete_inverse'] and preservation['actual_preserved_windows_source'] == hosts['Windows']['actual_native_source']
    mf = dict(schema='SCIENCE122_NATIVE_ORIGINAL_HTTP_PUBLICATION_ABORT_RETRY_COLD_FULL_DECLARED_ENERGY_V1',
        actual_retention_source=actor, files=files, original_custodies=original_custodies,
        independent_native_read=hosts, Windows_source_preservation=preservation,
        original_Ubuntu_profile_refusal_retained_not_PASS=True,
        read_only_checkout_line_ending_refusal_preserved=True,
        original_full_job_logs_retained=True, new_physical_units_compiled=0,
        unchanged_Windows_models_reexecuted_for_Ubuntu_extension=False,
        whole_SWAP_energy_qualified=False, canonical_admitted=False, root_task_active=True)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr('MANIFEST.json', json.dumps(mf, indent=2) + '\n')
        for digest, body in sorted(bodies.items()):
            z.writestr('bodies/' + digest, body)
    body = buffer.getvalue()
    assert len(body) < 32 * 1024**2
    name = 'SCIENCE122_NATIVE_ORIGINAL_HTTP_PUBLICATION_ABORT_RETRY_COLD_FULL_DECLARED_ENERGY_V1.zip'
    path = 'integration/nomacro-science122/RAW/' + name
    ref = 'refs/heads/codex/nomacro-science122-native-data-v1'
    assert not git('for-each-ref', '--format=%(refname)', ref)
    def g(*args, body=None):
        return subprocess.check_output(['git', *args], cwd=R, input=body)
    blob = g('hash-object', '-w', '--stdin', body=body).decode().strip()
    tree = g('mktree', body=f'100644 blob {blob}\t{name}\n'.encode()).decode().strip()
    for directory in ['RAW', 'nomacro-science122', 'integration']:
        tree = g('mktree', body=f'040000 tree {tree}\t{directory}\n'.encode()).decode().strip()
    pins = json.loads((R / 'integration/nomacro-science122/CURRENT_CUSTODY_V1.json').read_bytes())
    parents = {actor, *[v['actual_source'] for v in original_custodies.values()],
               *[v['data'] for v in pins.values()]}
    args = ['commit-tree', tree]
    for parent in sorted(parents):
        args += ['-p', parent]
    data = g(*args, body=b'Retain genuine Windows and Ubuntu original native publication fault retry cold and full declared energy; preserve initial Ubuntu identity refusal and actual source roles\n').decode().strip()
    g('update-ref', ref, data, '0' * 40)
    pin = dict(data=data, ref=ref, path=path, blob=blob, bytes=len(body), sha256=H(body),
        logical_files=len(files), actual_original_thermal_prefixes=sum(v['actual_original_thermal_prefixes'] for v in hosts.values()),
        actual_preparation_aborts=4, actual_accepted_publication_failures_and_retries=4,
        accepted_changed_suffix_days=12, physical_units_compiled=0,
        whole_SWAP_energy_qualified=False, original_Ubuntu_refusal_preserved=True)
    archive = RetainedArchive(pin)
    for logical, row in files.items():
        body = archive.read(logical)
        assert len(body) == row['bytes'] and H(body) == row['sha256']
        if logical in physical:
            assert body == physical[logical].read_bytes()
    for label, custody in original_custodies.items():
        for row in custody['original_HTTPs']:
            body = archive.read('original-http/' + label + '/' + str(row['artifact']) + '.zip')
            assert H(body) == row['sha256']
            with zipfile.ZipFile(io.BytesIO(body)) as z:
                index = json.loads(archive.read('original-http/' + label + '/' + str(row['artifact']) + '-MEMBERS.json'))
                for name, item in index.items():
                    value = z.read(name)
                    assert len(value) == item['bytes'] and H(value) == item['sha256']
    pin['all_actual_Git_and_original_HTTP_member_bytes_read_back'] = True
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
