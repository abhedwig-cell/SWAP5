"""Preserve the bounded moving-memory experiment, including negative controls.

Run only after the recorded qualifications; never regenerates model trajectories.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'integration/macro-complete01'
WORK = Path('C:/Users/Veldh012/SWAP5-work/01a1d419-6607-7c12-b0dc-f8ae427e8330-3bef53d8')


def main():
    entries, blobs = [], {}

    def add(label, data):
        digest = hashlib.sha256(data).hexdigest()
        member = 'blobs/' + digest
        blobs[member] = data
        entries.append(dict(path=label, member=member, sha256=digest, bytes=len(data)))

    locations = [('raw', WORK / 'science03-moving-contact')]
    for variant in ('O0', 'O2'):
        for folder in ('worker-science03-memory-reference', 'worker-science03-memory-reference-r1',
                       'worker-science03-causal-euler'):
            locations.append((variant + '/' + folder, WORK / ('macro-complete01-' + variant) / folder))
    for label, directory in locations:
        if not directory.is_dir():
            raise RuntimeError(f'Missing evidence {directory}')
        for path in sorted(directory.rglob('*')):
            if path.is_file():
                add(label + '/' + path.relative_to(directory).as_posix(), path.read_bytes())
    for name in ('science03_contact_memory.py', 'run_science03_memory.py',
                 'science03_memory_reference.f90', 'run_science03_memory_reference.py',
                 'science03_causal_contact_reference.py', 'science03_causal_euler.f90',
                 'run_science03_causal_reference.py', 'seal_science03_memory.py'):
        add('source/' + name, (ROOT / 'tests/macro_complete01' / name).read_bytes())
    old = subprocess.check_output(['git', 'show',
        'b20ee8eff5:tests/macro_complete01/science03_contact_memory.py'], cwd=ROOT)
    add('negative-source/b20ee8eff5/science03_contact_memory.py', old)
    for path in sorted(OUT.glob('SCIENCE03_*CONTACT*.json')):
        add('records/' + path.name, path.read_bytes())
    for name in ('SCIENCE03_MEMORY_BATCH.json', 'SCIENCE03_DECISION.json', 'STATUS.json'):
        add('records/' + name, (OUT / name).read_bytes())
    manifest = dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',
                    source_checkpoint=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                    files=entries)
    archive = OUT / 'SCIENCE03_MOVING_MEMORY_EVIDENCE.zip'
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr('MANIFEST.json', json.dumps(manifest, indent=2))
        for member, data in blobs.items():
            z.writestr(member, data)
    with zipfile.ZipFile(archive) as z:
        saved = json.loads(z.read('MANIFEST.json'))
        for entry in saved['files']:
            data = z.read(entry['member'])
            assert len(data) == entry['bytes']
            assert hashlib.sha256(data).hexdigest() == entry['sha256']
    result = dict(archive=archive.name, sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                  bytes=archive.stat().st_size, logical_files=len(entries), blobs=len(blobs),
                  all_members_read_and_hash_verified=True, source_checkpoint=manifest['source_checkpoint'])
    (OUT / 'SCIENCE03_MOVING_MEMORY_PRESERVATION.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
