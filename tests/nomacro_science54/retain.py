"""Preserve actual source audit, unsuccessful controls and local raw bytes once."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
H = lambda b: hashlib.sha256(b).hexdigest()
DEST = 'integration/nomacro-science54/RAW/SCIENCE54_LOCAL_STATE_AND_ENERGY_AUDIT_RAW_V1.zip'
REF = 'refs/heads/codex/nomacro-science54-state-audit-data'


def main(work, output):
    def git(*args, body=None, env=None):
        return subprocess.check_output(['git', *args], cwd=ROOT, input=body, env=env)
    assert not git('status', '--porcelain')
    actual = git('rev-parse', 'HEAD').decode().strip()
    output.mkdir(exist_ok=True)
    assert not list(output.iterdir())
    names = ['science54-original-private-state-audit-v1'] + [
        'science54-micro-oxygen-refusal-O0-v'+str(i) for i in range(1,5)]
    files, bodies = {}, {}
    for name in names:
        source = work/name
        assert source.is_dir()
        for p in sorted(source.rglob('*')):
            if not p.is_file():
                continue
            assert not p.is_symlink()
            b = p.read_bytes()
            digest = H(b)
            key = p.relative_to(work).as_posix()
            files[key] = dict(bytes=len(b), sha256=digest, member='bodies/'+digest)
            bodies[digest] = b
    # Exact current methods, historical prospective selections and each recorded
    # failure are retained in Git parents as well as a compact archive snapshot.
    for p in sorted((ROOT/'tests/nomacro_science54').glob('*')):
        if p.is_file():
            b = p.read_bytes(); digest = H(b)
            files['methods/'+p.name] = dict(bytes=len(b), sha256=digest, member='bodies/'+digest)
            bodies[digest] = b
    contract = ROOT/'integration/nomacro-science54/ENERGY_CONTRACT.md'
    b = contract.read_bytes(); digest = H(b)
    files['methods/ENERGY_CONTRACT.md'] = dict(bytes=len(b), sha256=digest, member='bodies/'+digest)
    bodies[digest] = b
    manifest = dict(schema='SCIENCE54_ORIGINAL_LOCAL_STATE_RAW_CUSTODY_V1', actual_storage_source=actual,
        role='Source audit plus manufactured local ownership observation, NOT a public repair/native4/whole-energy/historical qualification',
        original_roles={names[0]:'Source/retained-energy audit; FIRST_UNFROZEN is diagnostic only',
            names[1]:'Three successful compile/link commands, selector guard refusal before selected HeadCalc',
            names[2]:'Exact binary reuse, original irrigation-input initialization refusal, no selected HeadCalc',
            names[3]:'Exact binary reuse, actual dry original Newton call converged, NOT a refusal result',
            names[4]:'Two compile/link commands reusing original observed head; actual wet refusal and explicit observed revalidation'},
        inherited_energy_data='b488b39acf365a54e43f3fe1764042235a83919c',
        inherited_Feddes_native_data='fc7afadb7bacb138e2c51d27c3c1cdff8c93910e',
        files=files)
    raw = io.BytesIO()
    def add(z, name, data):
        info = zipfile.ZipInfo(name, (2026,12,10,0,0,0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, data)
    with zipfile.ZipFile(raw, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        add(z,'MANIFEST.json',(json.dumps(manifest,indent=2,ensure_ascii=True)+'\n').encode())
        for digest, b in sorted(bodies.items()):
            add(z,'bodies/'+digest,b)
    archive = raw.getvalue()
    (output/'RAW.zip').write_bytes(archive)
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        assert z.testzip() is None
        for name, row in files.items():
            b = z.read(row['member'])
            assert len(b) == row['bytes'] and H(b) == row['sha256'], name
    assert subprocess.run(['git','show-ref','--verify','--quiet',REF],cwd=ROOT).returncode == 1
    index = output/'retained.index'
    env = dict(os.environ, GIT_INDEX_FILE=str(index))
    git('read-tree','--empty',env=env)
    oid = git('hash-object','-w','--stdin',body=archive).decode().strip()
    git('update-index','--add','--cacheinfo','100644,'+oid+','+DEST,env=env)
    tree = git('write-tree',env=env).decode().strip()
    commit = git('commit-tree',tree,'-p',actual,'-p',manifest['inherited_energy_data'],
                 '-p',manifest['inherited_Feddes_native_data'],
                 body=b'Retain original Science54 local state observations and unchanged energy contract evidence\n').decode().strip()
    git('update-ref',REF,commit,'0'*40)
    retained = git('show',commit+':'+DEST)
    assert retained == archive
    with zipfile.ZipFile(io.BytesIO(retained)) as z:
        for name,row in files.items():
            b = z.read(row['member'])
            assert len(b)==row['bytes'] and H(b)==row['sha256']
    receipt = dict(data=commit,ref=REF,path=DEST,bytes=len(archive),sha256=H(archive),
                   actual_storage_source=actual,logical_files=len(files),unique_bodies=len(bodies),
                   actual_Git_bytes_read_back=True,all_logical_member_SHA256_verified=True,
                   canonical_admitted=False,whole_SWAP_energy_qualified=False,
                   historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    (output/'CUSTODY.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode())
    print(json.dumps(receipt))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a = p.parse_args()
    main(a.work,a.output)
