"""Retain actual forward-clock proof, products and original scientific roles."""
import argparse
import io
import json
import subprocess
import zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git, H, RetainedArchive
from tests.nomacro_science121.forward_gate import inspect

R = Path(__file__).resolve().parents[2]


def retain(work, raw, output):
    assert not git('status', '--porcelain')
    actor = git('rev-parse', 'HEAD').decode().strip()
    files, bodies, physical, reports = {}, {}, {}, {}
    def add(name, body, path=None):
        assert name not in files
        sha = H(body)
        files[name] = dict(member='bodies/'+sha, bytes=len(body), sha256=sha)
        bodies.setdefault(sha, body)
        if path is not None:
            physical[name] = path
    for path in sorted(raw.rglob('*')):
        if path.is_file():
            add('raw/'+path.relative_to(raw).as_posix(), path.read_bytes(), path)
    for opt in ('O0', 'O2'):
        base = work/('science121-forward-'+opt+'-v1')
        q = json.loads((raw/opt/'EXECUTION121.json').read_bytes())
        for path in sorted(base.rglob('*')):
            if path.is_file():
                add('products/'+opt+'/'+path.relative_to(base).as_posix(), path.read_bytes(), path)
        for path, sha in q['actual_source_sha256'].items():
            body = git('show', q['actual_source']+':'+path)
            assert H(body) == sha and body == git('show', actor+':'+path)
            name = 'actual-source/'+path
            if name not in files:
                add(name, body)
        reports[opt] = inspect(lambda n: (raw/opt/n).read_bytes())
        assert reports[opt] == json.loads((raw/opt/'INDEPENDENT121.json').read_bytes())
    prepared = work/'science121-clock-core-cache-v1/PREPARED121.json'
    add('input-binding/PREPARED121.json', prepared.read_bytes(), prepared)
    for path in ('tests/nomacro_science121/retain_forward.py', 'integration/nomacro-science121/CLOCK_INPUTS_V1.json'):
        add('actual-source/'+path, git('show', actor+':'+path))
    original = json.loads(git('show', actor+':integration/nomacro-science121/FORWARD_CLOCK_SOURCE_INVERSE_V1.json'))['original_clock_refusal']
    old = RetainedArchive(original)
    for name in old.manifest['files']:
        old.read(name)
    mf = dict(schema='SCIENCE121_OPTIONAL_EXACT_FORWARD_CLOCK_COMPONENT_PROOF_V1', files=files,
              actual_retention_source=actor, reports=reports, original_clock_refusal=original,
              original_clock_refusal_role_preserved=True, unchanged_physical_dt=True,
              manufactured_stocks_and_calorics=True, original_application_models=0,
              whole_SWAP_energy_qualified=False, root_task_active=True)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        archive.writestr('MANIFEST.json', json.dumps(mf, indent=2)+'\n')
        for sha, body in sorted(bodies.items()):
            archive.writestr('bodies/'+sha, body)
    body = buffer.getvalue()
    name = 'SCIENCE121_OPTIONAL_EXACT_FORWARD_CLOCK_COMPONENT_PROOF_V1.zip'
    path = 'integration/nomacro-science121/RAW/'+name
    ref = 'refs/heads/codex/nomacro-science121-forward-clock-data-v1'
    assert not git('for-each-ref', '--format=%(refname)', ref)
    def g(*args, body=None):
        return subprocess.check_output(['git', *args], cwd=R, input=body)
    oid = g('hash-object', '-w', '--stdin', body=body).decode().strip()
    tree = g('mktree', body=f'100644 blob {oid}\t{name}\n'.encode()).decode().strip()
    for part in ('RAW', 'nomacro-science121', 'integration'):
        tree = g('mktree', body=f'040000 tree {tree}\t{part}\n'.encode()).decode().strip()
    data = g('commit-tree', tree, '-p', actor, '-p', original['data'],
             body=b'Retain actual optional forward-clock component proof without application or historical promotion\n').decode().strip()
    g('update-ref', ref, data, '0'*40)
    pin = dict(data=data, ref=ref, path=path, blob=oid, bytes=len(body), sha256=H(body), logical_files=len(files))
    retained = RetainedArchive(pin)
    for name, row in files.items():
        value = retained.read(name)
        assert H(value) == row['sha256'] and len(value) == row['bytes']
        assert name not in physical or physical[name].read_bytes() == value
    for opt in reports:
        assert inspect(lambda n: retained.read('raw/'+opt+'/'+n)) == reports[opt]
    pin.update(all_Git_member_bytes_and_independent_energy_read_back=True,
               original_application_models=0, whole_SWAP_energy_qualified=False)
    output.write_text(json.dumps(pin, indent=2)+'\n')
    g('push', 'origin', ref+':'+ref)
    print(json.dumps(pin))
    return pin


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('work', 'raw', 'output'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    retain(args.work, args.raw, args.output)
