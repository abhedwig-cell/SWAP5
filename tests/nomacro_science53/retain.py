"""Preserve literal new observations once, deduplicating only identical bytes."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
PREFIX = 'integration/nomacro-science53/RAW'
REF = 'refs/heads/codex/nomacro-science53-state-audit-data'
H = lambda b: hashlib.sha256(b).hexdigest()


def git(*args, body=None):
    return subprocess.check_output(['git', '-c', 'gc.auto=0', *args], cwd=ROOT, input=body)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, action='append', required=True)
    p.add_argument('--pack', type=Path, required=True)
    p.add_argument('--label', required=True)
    a = p.parse_args()
    actor = git('rev-parse', 'HEAD').decode().strip()
    assert not git('status', '--porcelain')
    files, bodies = {}, {}
    def add(name, body):
        assert name not in files
        digest = H(body)
        bodies[digest] = body
        files[name] = dict(bytes=len(body), sha256=digest, member='bodies/'+digest)
    for root in a.root:
        assert root.is_dir()
        for path in sorted(root.rglob('*')):
            assert not path.is_symlink()
            if path.is_file():
                add(root.name+'/'+path.relative_to(root).as_posix(), path.read_bytes())
    for sub in ['tests/nomacro_science53', 'integration/nomacro-science53',
                'app/soil_energy53']:
        for path in sorted((ROOT/sub).iterdir()):
            if path.is_file():
                add('methods/'+sub+'/'+path.name, path.read_bytes())
    manifest = dict(schema='SCIENCE53_LITERAL_LOCAL_RAW_V1', actual_storage_source=actor,
        role='Literal source/audit/component/refusal evidence or exact original compiler-provider storage views; no accepted trajectory or historical equivalence promotion',
        original_failure_and_superseded_roles_preserved=True,
        original_provider_data='d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048',
        inherited_original_refusal_data='fffd066361d6cd2621e82354d119f16c286803f3',
        inherited_energy_science_data='b488b39acf365a54e43f3fe1764042235a83919c',
        files=files)
    a.pack.mkdir(exist_ok=True)
    name = 'SCIENCE53_'+a.label+'_RAW_V1.zip'
    target = a.pack/name
    assert not target.exists()
    with zipfile.ZipFile(target, 'x', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        z.writestr('MANIFEST.json', json.dumps(manifest, indent=2).encode()+b'\n')
        for digest, body in sorted(bodies.items()):
            z.writestr('bodies/'+digest, body)
    raw = target.read_bytes()
    def verify(blob):
        assert blob == raw
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            assert z.testzip() is None
            m = json.loads(z.read('MANIFEST.json'))
            for entry in m['files'].values():
                b = z.read(entry['member'])
                assert len(b) == entry['bytes'] and H(b) == entry['sha256']
    verify(raw)
    def entries(spec):
        return {n:h for row in git('ls-tree', '-z', spec).split(b'\0') if row
                for h,n in [row.split(b'\t', 1)]}
    def tree(rows):
        return git('mktree', '-z', body=b''.join(h+b'\t'+n+b'\0' for n,h in sorted(rows.items()))).strip()
    current = actor
    existing = subprocess.run(['git', 'rev-parse', '--verify', REF], cwd=ROOT, capture_output=True)
    previous = existing.stdout.decode().strip() if existing.returncode == 0 else None
    if previous:
        current = previous
    # Preserve the data branch's earlier RAW entries without projecting old code.
    try:
        rows = entries(current+':'+PREFIX)
    except subprocess.CalledProcessError:
        rows = {}
    assert name.encode() not in rows
    rows[name.encode()] = b'100644 blob '+git('hash-object', '-w', '--stdin', body=raw).strip()
    subtree = tree(rows)
    parts = PREFIX.split('/')
    for i in range(len(parts)-1, -1, -1):
        parent = '/'.join(parts[:i])
        try:
            rows = entries(actor+':'+parent if parent else actor)
        except subprocess.CalledProcessError:
            rows = {}
        rows[parts[i].encode()] = b'040000 tree '+subtree
        subtree = tree(rows)
    parents = [actor, 'd2ec304d472c2ff7ca1b18a2c4959e8af7fbc048',
               'fffd066361d6cd2621e82354d119f16c286803f3',
               'b488b39acf365a54e43f3fe1764042235a83919c']
    if a.label == 'NATIVE_PROVIDERS':
        parents += ['8539a2462579f317f682fd06612713daddde7133',
                    '9a801a7e0fcb687f9c561612b8551f6c002a53a1']
    if previous:
        parents.append(previous)
    args = ['commit-tree', subtree.decode()]
    for parent in dict.fromkeys(parents):
        args += ['-p', parent]
    data = git(*args, body=b'Preserve literal Science53 original source and refusal ownership observations\n').decode().strip()
    verify(git('show', data+':'+PREFIX+'/'+name))
    git('update-ref', REF, data, previous or '0'*40)
    proof = dict(status='ACTUAL_GIT_RAW_CRC_AND_EVERY_LOGICAL_MEMBER_SHA_READBACK_PASS',
        actual_storage_source=actor, data_commit=data, ref=REF, path=PREFIX+'/'+name,
        bytes=len(raw), sha256=H(raw), logical_files=len(files), unique_bodies=len(bodies),
        original_failure_roles_preserved=True, global_scientific_equivalence='NOT_QUALIFIED')
    (a.pack/'RECEIPT.json').write_bytes((json.dumps(proof, indent=2)+'\n').encode())
    print(json.dumps(proof))


if __name__ == '__main__':
    main()
