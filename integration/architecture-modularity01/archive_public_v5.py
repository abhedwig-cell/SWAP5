"""Retain complete completed public actors once, with content-addressed raw bytes.

No running actor is archived. Optional bases must already be literal Git payloads.
Every logical member is read back through the completed manifest before success.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import zipfile

R = Path(__file__).resolve().parents[2]
P = Path(__file__).resolve().parent
H = lambda b: hashlib.sha256(b).hexdigest()


def git(*args, **kwargs):
    return subprocess.check_output(['git', *args], cwd=R, **kwargs)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--actor', action='append', required=True, help='logical-label=absolute-path')
    p.add_argument('--name', required=True)
    p.add_argument('--base-manifest', action='append', type=Path, default=[])
    a = p.parse_args()
    assert a.name.replace('_', '').isalnum()
    manifest_path = P / (a.name + '.json')
    assert not manifest_path.exists(), 'Never overwrite retained custody'
    head = git('rev-parse', 'HEAD').decode().strip()
    members, objects, parts, sources, actors = {}, {}, {}, [], {}
    bases = []
    for path in a.base_manifest:
        path = path.resolve()
        rel = path.relative_to(R).as_posix()
        body = path.read_bytes()
        retained = git('show', head + ':' + rel)
        assert retained == body or retained == body.replace(b'\r\n', b'\n'), 'Changed retained manifest beyond checkout line endings'
        body = retained
        base = json.loads(body)
        assert base['all_logical_members_read_back'] is True
        bases.append(dict(path=rel, retained_ref=head, git_blob=git('rev-parse', head + ':' + rel).decode().strip(), sha256=H(body)))
        for label, meta in base['parts'].items():
            raw = (P / label).read_bytes()
            assert H(raw) == meta['sha256']
            assert git('show', head + ':' + (P / label).relative_to(R).as_posix()) == raw
            assert label not in parts or parts[label] == meta
            parts[label] = meta
        for digest, locator in base['objects'].items():
            objects.setdefault(digest, locator)
    opened, new_bytes, omitted = {}, 0, 0
    writer, part_path = None, None

    def close_part():
        nonlocal writer
        if writer is not None:
            writer.close()
            raw = part_path.read_bytes()
            parts[part_path.name] = dict(bytes=len(raw), sha256=H(raw))
            writer = None

    def add(name, body):
        nonlocal writer, part_path, new_bytes, omitted
        assert name not in members
        digest = H(body)
        members[name] = dict(sha256=digest, bytes=len(body))
        if digest in objects:
            omitted += len(body)
            return
        if writer is None or writer.fp.tell() >= 24 * 1024 * 1024:
            close_part()
            index = len([x for x in parts if x.startswith(a.name + '_')]) + 1
            part_path = P / (a.name + '_' + str(index).zfill(3) + '.zip')
            assert not part_path.exists()
            writer = zipfile.ZipFile(part_path, 'x', compression=zipfile.ZIP_DEFLATED)
        member = 'objects/' + digest
        writer.writestr(member, body)
        objects[digest] = dict(part=part_path.name, member=member)
        new_bytes += len(body)

    requests = []
    try:
        for item in a.actor:
            label, root = item.split('=', 1)
            assert label.replace('_', '').replace('-', '').isalnum()
            root = Path(root).resolve()
            record = json.loads((root / 'V5_REGRESSION.json').read_text())
            assert record['status'] != 'RUNNING'
            recovery = root / 'controller-recovery/CONTROLLER_RECOVERY.json'
            if recovery.exists():
                assert json.loads(recovery.read_text())['status'] != 'RUNNING'
            actors[label] = dict(path=str(root), original_status=record['status'])
            for path in sorted(root.rglob('*')):
                if path.is_file():
                    add(label + '/' + path.relative_to(root).as_posix(), path.read_bytes())
            build = json.loads((root / 'bundle/native-build/BUILD.json').read_text())
            for row in build['compile']:
                requests.append((label, build['source_head'], row['source'], row['source_sha256']))
        keys = list(dict.fromkeys(ref + ':' + path for _, ref, path, _ in requests))
        raw = git('cat-file', '--batch', input=('\n'.join(keys) + '\n').encode())
        stream, bodies = io.BytesIO(raw), {}
        for key in keys:
            header = stream.readline().decode().strip().split()
            assert header[1] == 'blob', (key, header)
            body = stream.read(int(header[2])); assert stream.read(1) == b'\n'
            bodies[key] = (header[0], body)
        for label, ref, path, expected in requests:
            blob, body = bodies[ref + ':' + path]
            transform = 'Git blob bytes'
            if H(body) != expected:
                body = body.replace(b'\n', b'\r\n')
                transform = 'Git LF to CRLF checkout view'
            assert H(body) == expected, ('Compiled source custody mismatch', label, path)
            name = label + '/compiled-source/' + path
            add(name, body)
            sources.append(dict(member=name, retained_ref=ref, git_blob=blob, sha256=expected, decoding=transform))
        close_part()
        for name, meta in members.items():
            location = objects[meta['sha256']]
            part = location['part']
            if part not in opened:
                opened[part] = zipfile.ZipFile(P / part)
                assert opened[part].testzip() is None
            body = opened[part].read(location['member'])
            assert len(body) == meta['bytes'] and H(body) == meta['sha256'], name
        result = dict(actors=actors, source_actor=head, members=members, objects=objects,
                      parts=parts, source_views=sources, central_bases=bases,
                      all_logical_members_read_back=True, new_unique_payload_bytes=new_bytes,
                      repeated_payload_bytes_stored_only_once=omitted)
        manifest_path.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        print(json.dumps(dict(manifest=manifest_path.name, logical_members=len(members),
                              unique_objects=len(objects), parts=len(parts), new_bytes=new_bytes,
                              duplicate_bytes_not_stored=omitted, all_readbacks=True)))
    finally:
        close_part()
        for z in opened.values():
            z.close()


if __name__ == '__main__':
    main()
