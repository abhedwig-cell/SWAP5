"""Preserve original CI custody and actual reuse controls without rewriting evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

R = Path(__file__).resolve().parents[2]
SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def seal(evidence, output):
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip()
    assert not subprocess.check_output(['git', 'status', '--porcelain=v1', '--untracked-files=all'], cwd=R)
    custody_name = 'HISTORICAL_TSPACK_STATE18_ORIGINAL_PORTABLE_CI_CUSTODY_V1.json'
    custody = json.loads((evidence/custody_name).read_text())
    assert custody['actual_scientific_producer'] == 'a876490545d53709dc3c995d353436515f99f051'
    names = [custody_name, 'HISTORICAL_TSPACK_STATE18_UBUNTU_INDEPENDENT_V3.json']
    names += [p.name for p in evidence.glob('HISTORICAL_TSPACK_STATE18_FIRST_UBUNTU_*')
              if p.suffix in ('.json', '.log')]
    files = {'original-ci/' + name: evidence/name for name in names}
    controls = evidence/'historical-tspack18-reuse-controls-v1'
    files.update({'actual-reuse-controls/' + p.name: p for p in controls.iterdir() if p.is_file()})
    q = json.loads((controls/'RESULT.json').read_text())
    assert len(q['controls']) == 6 and q['original_build_unchanged'] and q['actual_clone_positive']
    for job in custody['jobs']:
        raw = (evidence/job['log']).read_bytes()
        assert len(raw) == job['bytes'] and SHA(raw) == job['sha256']
    members = {}
    with zipfile.ZipFile(output, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, path in sorted(files.items()):
            raw = path.read_bytes()
            members[name] = dict(bytes=len(raw), sha256=SHA(raw))
            archive.writestr(name, raw)
    with zipfile.ZipFile(output) as archive:
        assert archive.testzip() is None and set(archive.namelist()) == set(members)
        for name, item in members.items():
            raw = archive.read(name)
            assert len(raw) == item['bytes'] and SHA(raw) == item['sha256']
    raw = output.read_bytes()
    record = dict(status='ORIGINAL_CI_AND_ACTUAL_REUSE_CONTROL_BYTES_SEALED_NOT_CANONICAL_ADMISSION',
                  archive=output.name, bytes=len(raw), sha256=SHA(raw),
                  parts=[dict(file=output.name, bytes=len(raw), sha256=SHA(raw))], members=members,
                  actual_packaging_observer=head, actual_scientific_producer=custody['actual_scientific_producer'],
                  actual_reuse_control_observer=q['actual_observer'], original_bytes_normalized=False,
                  compiler_executions=0, model_executions=0)
    with output.with_suffix('.json').open('x', encoding='utf8') as stream:
        json.dump(record, stream, indent=2); stream.write('\n')
    print(record['sha256'], len(members), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    seal(args.evidence, args.output)
