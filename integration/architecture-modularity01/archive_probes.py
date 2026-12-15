"""Preserve actual logs/binaries and exact compiled source views centrally."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import zipfile

R = Path(__file__).resolve().parents[2]


def H(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build', type=Path, required=True)
    p.add_argument('--name', required=True)
    p.add_argument('--base-archive', type=Path)
    a = p.parse_args()
    build = a.build.resolve()
    report = json.loads((build / 'REPORT.json').read_text())
    requests = []
    for path, digest in report['source_sha256'].items():
        ref = report['source_head']
        if report.get('contract_control', {}).get('path') == path:
            ref = report['contract_control']['retained_ref']
        requests.append(('compiled-source/' + path, ref, path, digest))
    for file in sorted(build.glob('*/ABSENCE_CONTROL.json')):
        control = json.loads(file.read_text())
        requests.append(('negative-control-source/' + control['baseline_path'],
                         control['baseline_ref'], control['baseline_path'], control['source_sha256']))
    for file in sorted(build.glob('ADDITIONAL_*.json')):
        d = json.loads(file.read_text())
        path = d.get('driver')
        if path is None:
            path = ('integration/architecture-modularity01/private_poison_probe.f90' if 'private_poison' in file.name else
                    'integration/architecture-modularity01/macro_switch_supported.f90' if 'supported' in file.name else
                    'integration/architecture-modularity01/macro_switch_probe.f90')
        requests.append(('additional-source/' + file.stem + '/' + Path(path).name, d['source_head'], path, d['driver_source_sha256']))
    for later in sorted(build.glob('*/RESULT.json')):
        d = json.loads(later.read_text())
        if 'source_head' not in d:
            continue
        changes = d.get('source_changes')
        if changes is None and 'changed_source' in d:
            changes = {d['changed_source']: {'sha256': d['changed_sha256']}}
        for path, meta in (changes or {}).items():
            requests.append(('updated-source/' + later.parent.name + '/' + path, d['source_head'], path, meta['sha256']))
        for driver in d.get('runs', []):
            requests.append(('updated-source/' + later.parent.name + '/' + driver['driver_path'], d['source_head'], driver['driver_path'], driver['driver_sha256']))
    for file in sorted(build.glob('ADDITIONAL_*.json')):
        d = json.loads(file.read_text())
        for source in d.get('additional_compiles', []):
            requests.append(('additional-module-source/' + file.stem + '/' + source['path'], d['source_head'], source['path'], source['source_sha256']))
    # One cat-file process retrieves all exact raw Git bodies; no source cache
    # or bulk archive extraction is materialized in a unique evidence directory.
    keys = list(dict.fromkeys(ref + ':' + path for _, ref, path, _ in requests))
    raw = subprocess.check_output(['git', 'cat-file', '--batch'], input=('\n'.join(keys) + '\n').encode(), cwd=R)
    stream = io.BytesIO(raw)
    bodies = {}
    for key in keys:
        line = stream.readline().decode().strip().split()
        assert len(line) == 3 and line[1] == 'blob', (key, line)
        body = stream.read(int(line[2])); assert stream.read(1) == b'\n'
        bodies[key] = (line[0], body)
    output = R / 'integration/architecture-modularity01' / (a.name + '.zip')
    manifest = {'build': str(build), 'source_head': report['source_head'], 'members': {}, 'source_views': []}
    base = None
    base_members = {}
    if a.base_archive:
        base_path = a.base_archive.resolve()
        relative = base_path.relative_to(R).as_posix()
        ref = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R).decode().strip()
        retained = subprocess.check_output(['git', 'show', ref + ':' + relative], cwd=R)
        assert retained == base_path.read_bytes(), 'Base archive must actually be retained in Git'
        base = zipfile.ZipFile(io.BytesIO(retained))
        base_manifest = json.loads(base.read('MANIFEST.json'))
        assert not base_manifest.get('inherited_members'), 'Use a complete central base archive'
        base_members = base_manifest['members']
        manifest['central_base'] = {'retained_ref': ref, 'path': relative, 'sha256': H(retained),
            'git_blob': subprocess.check_output(['git', 'rev-parse', ref + ':' + relative], cwd=R).decode().strip()}
        manifest['inherited_members'] = {}
        manifest['recovery'] = 'Read unchanged members from exact central_base Git ZIP blob, overlay this ZIP, verify every logical member hash. Never infer a new executable/native context from relocation.'
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as z:
        def add(name, body):
            if name in manifest['members']:
                assert manifest['members'][name]['sha256'] == H(body)
                return
            manifest['members'][name] = {'sha256': H(body), 'bytes': len(body)}
            if base_members.get(name) == manifest['members'][name]:
                assert base.read(name) == body
                manifest['inherited_members'][name] = name
            else:
                z.writestr(name, body)
        for file in sorted(build.rglob('*')):
            if file.is_file():
                add('build/' + file.relative_to(build).as_posix(), file.read_bytes())
        for name, ref, path, digest in requests:
            blob, body = bodies[ref + ':' + path]
            # Windows original builds use the recorded checkout byte view;
            # never assume raw Git LF equals actual compiled CRLF source.
            choices = [('raw-git-bytes', body), ('LF-to-CRLF-checkout-view', body.replace(b'\n', b'\r\n'))]
            recipe, actual = next((recipe, actual) for recipe, actual in choices if H(actual) == digest)
            add(name, actual)
            manifest['source_views'].append({'member': name, 'ref': ref, 'path': path,
                'git_blob': blob, 'sha256': digest, 'view_recipe': recipe})
        z.writestr('MANIFEST.json', json.dumps(manifest, indent=2) + '\n')
    with zipfile.ZipFile(output) as z:
        assert z.testzip() is None
        if base is not None:
            assert base.testzip() is None
        for name, meta in manifest['members'].items():
            body = base.read(name) if name in manifest.get('inherited_members', {}) else z.read(name)
            assert H(body) == meta['sha256']
    receipt = {'archive': output.name, 'bytes': output.stat().st_size, 'sha256': H(output.read_bytes()),
               'all_member_CRC_and_SHA256_readbacks': True, 'source_head': report['source_head'],
               'source_view_records': len(manifest['source_views']), 'raw_result': report['status']}
    if base is not None:
        receipt['central_base'] = manifest['central_base']
        receipt['unchanged_members_stored_only_in_central_base'] = len(manifest['inherited_members'])
        receipt['unchanged_payload_bytes_not_duplicated'] = sum(manifest['members'][name]['bytes'] for name in manifest['inherited_members'])
        base.close()
    output.with_suffix('.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(receipt), flush=True)


if __name__ == '__main__':
    main()
