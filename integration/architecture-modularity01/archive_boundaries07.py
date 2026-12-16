"""Preserve successful and failed boundary actors, inputs and diagnostic copies."""
import hashlib
import io
import json
from pathlib import Path
import subprocess
import zipfile

R = Path(__file__).resolve().parents[2]
P = Path(__file__).resolve().parent
H = lambda b: hashlib.sha256(b).hexdigest()


def main():
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work', type=Path, required=True)
    p.add_argument('--name', default='BOUNDARY07_RAW')
    p.add_argument('--actor', action='append', type=Path)
    p.add_argument('--prior-manifest',type=Path)
    a = p.parse_args()
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R).decode().strip()
    assert a.name.replace('_','').isalnum()
    manifest = P / (a.name+'.json')
    assert not manifest.exists(), 'Never overwrite retained evidence'
    roots = a.actor or (sorted(a.work.glob('arch-mod07-bottom*-*-O*')) + [a.work/'arch-mod07-boundary-inputs', a.work/'arch-mod07-bottom7-causal'])
    members, objects, parts, actors = {}, {}, {}, {}
    prior=None
    if a.prior_manifest:
        prior=json.loads(a.prior_manifest.read_text())
        for part,meta in prior['parts'].items():
            assert H((P/part).read_bytes())==meta['sha256'],('Changed retained prior archive',part)
    writer = None
    unique_bytes = duplicate_bytes = 0
    reused_prior_bytes=0
    new_part_count=0

    def close():
        nonlocal writer
        if writer is not None:
            writer.close()
            parts[target.name] = {'sha256': H(target.read_bytes()), 'bytes': target.stat().st_size}
            writer = None

    def add(name, body):
        nonlocal writer, target, unique_bytes, duplicate_bytes,reused_prior_bytes,new_part_count
        assert name not in members
        digest = H(body)
        members[name] = {'sha256': digest, 'bytes': len(body)}
        if digest in objects:
            duplicate_bytes += len(body)
            return
        if prior is not None and digest in prior['objects']:
            location=prior['objects'][digest]
            objects[digest]=location
            parts[location['part']]=prior['parts'][location['part']]
            reused_prior_bytes+=len(body)
            return
        if writer is None or writer.fp.tell() >= 7*1024*1024:
            close()
            new_part_count+=1
            target = P / (a.name+'_' + str(new_part_count).zfill(3) + '.zip')
            assert not target.exists()
            writer = zipfile.ZipFile(target, 'x', zipfile.ZIP_DEFLATED)
        member = 'objects/' + digest
        writer.writestr(member, body)
        objects[digest] = {'part': target.name, 'member': member}
        unique_bytes += len(body)

    target = None
    try:
        for root in roots:
            records = {}
            for f in root.rglob('BOUNDARY07.json'):
                record = json.loads(f.read_text())
                assert record['status'] != 'RUNNING', str(f)
                records[f.relative_to(root).as_posix()] = record['status']
            for f in root.rglob('REPORT.json'):
                record = json.loads(f.read_text())
                assert record.get('status') != 'RUNNING', str(f)
                records[f.relative_to(root).as_posix()] = record.get('status','NO_MODEL_STATUS_CLAIM')
            actors[root.name] = {'path': str(root), 'actual_actor_statuses': records}
            for f in sorted(root.rglob('*')):
                if f.is_file():
                    # Superseded, incomplete reproducible ZIPs have no unique
                    # model evidence; retain their operational hash receipt.
                    if 'partial-archive' in f.parts and f.suffix == '.zip':
                        continue
                    add(root.name + '/' + f.relative_to(root).as_posix(), f.read_bytes())
        # Preserve source bytes of the actual typed closure, public builder,
        # adapter and kernel; old source actors remain immutable Git ancestors.
        paths = set()
        for root in roots:
            for f in root.rglob('ORIGINAL_TYPED_CLOSURE.json'):
                paths.update(x['source'] for x in json.loads(f.read_text())['events'])
            for f in root.rglob('BUILD.json'):
                j = json.loads(f.read_text())
                if 'identity' in j:
                    paths.update(x[0] for x in j['identity']['kernel_sources'])
        for root in roots:
            for f in root.rglob('REPORT.json'):
                j=json.loads(f.read_text())
                if 'source_sha256' in j:paths.update(j['source_sha256'])
            for f in root.glob('ADDITIONAL_*.json'):
                j=json.loads(f.read_text())
                if 'driver' in j:paths.add(j['driver'])
        paths.update(x.relative_to(R).as_posix() for x in (R/'app/hybrid_water').glob('*') if x.is_file())
        paths.add('tools/solute/run_water.py')
        ordered = sorted(paths)
        payload = subprocess.check_output(['git', 'cat-file', '--batch'], cwd=R,
                                         input=('\n'.join(head+':'+x for x in ordered)+'\n').encode())
        stream = io.BytesIO(payload)
        for path in ordered:
            header = stream.readline().decode().strip().split()
            assert header[1] == 'blob', (path, header)
            raw = stream.read(int(header[2]))
            assert stream.read(1) == b'\n'
            add('current-source-git/' + path, raw)
            local = (R/path).read_bytes()
            assert local in (raw, raw.replace(b'\n', b'\r\n')), path
            add('current-source-checkout/' + path, local)
        close()
        for part, meta in parts.items():
            assert H((P/part).read_bytes()) == meta['sha256']
            with zipfile.ZipFile(P/part) as z:
                assert z.testzip() is None
                for digest, location in objects.items():
                    if location['part'] == part:
                        assert H(z.read(location['member'])) == digest
        assert all(m['sha256'] in objects for m in members.values())
        result = dict(source_actor=head, actors=actors, members=members, objects=objects,
                      parts=parts, all_logical_members_read_back=True,
                      new_unique_payload_bytes=unique_bytes,
                      repeated_payload_bytes_stored_only_once=duplicate_bytes,
                      failed_actors_and_unaccepted_diagnostic_tangent_preserved=True,
                      diagnostic_copy_does_not_qualify_production=True)
        if prior is not None:
            result['retained_prior_manifest']={'path':a.prior_manifest.name,'sha256':H(a.prior_manifest.read_bytes()),
                'source_actor':prior['source_actor'],'unique_prior_payload_bytes_referenced_not_duplicated':reused_prior_bytes}
        manifest.write_text(json.dumps(result, indent=2)+'\n')
        print(json.dumps({'logical_members':len(members),'objects':len(objects),
                          'parts':len(parts),'unique_bytes':unique_bytes,
                          'duplicate_bytes_not_stored':duplicate_bytes}))
    finally:
        close()


if __name__ == '__main__':
    main()
