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
DEST = 'integration/nomacro-science55/RAW/SCIENCE55_LOCAL_RETRY_AND_CONSTITUTIVE_RAW_V1.zip'
REF = 'refs/heads/codex/nomacro-science55-local-retry-data'


def main(work, output, energy=False):
    def git(*args, body=None, env=None):
        return subprocess.check_output(['git', *args], cwd=ROOT, input=body, env=env)
    assert not git('status', '--porcelain')
    actual = git('rev-parse', 'HEAD').decode().strip()
    output.mkdir(exist_ok=True)
    assert not list(output.iterdir())
    dest,ref=DEST,REF
    names=['science55-original-unrevalidated-retry-O0-v1',
           'science55-original-retry-read-v1',
           'science55-original-retry-equations-O0-v1',
           'science55-local-equation-read-v1',
           'science55-independent-constitutive-read-v1']
    if energy:
        names=['science55-original-energy-scope-v1']
        dest='integration/nomacro-science55/RAW/SCIENCE55_ENERGY_SOURCE_CONTRACT_RAW_V1.zip'
        ref='refs/heads/codex/nomacro-science55-energy-source-data'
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
    for p in sorted((ROOT/'tests/nomacro_science55').glob('*')):
        if p.is_file():
            b = p.read_bytes(); digest = H(b)
            files['methods/'+p.name] = dict(bytes=len(b), sha256=digest, member='bodies/'+digest)
            bodies[digest] = b
    contract = ROOT/'integration/nomacro-science54/ENERGY_CONTRACT.md'
    b = contract.read_bytes(); digest = H(b)
    files['methods/ENERGY_CONTRACT.md'] = dict(bytes=len(b), sha256=digest, member='bodies/'+digest)
    bodies[digest] = b
    roles={} if energy else {names[0]:'Actual original unrevalidated retry and clean direct original solve, one local context, no accepted full intervals',
           names[1]:'Independent finite and unit-specific 490-word comparison, exact original reference prefix and clean solution',
           names[2]:'Read-only original equation/material observation; all eight native snapshots exact to first build',
           names[3]:'Independent same-origin 100-digit actual local balance, gradients, material and local-error negative control',
           names[4]:'Independent analytical ordinary MvG retention, conductivity and same-thickness face relations; actual observed boundary/source/root operands only'}
    manifest=dict(schema='SCIENCE55_LOCAL_ORIGINAL_RETRY_CUSTODY_V1',actual_storage_source=actual,
        role='Local GNU16.2 O0 diagnostic only; not native4, not a public repair, not full energy or historical equivalence',
        original_roles=roles,files=files,
        inherited_original_head_data='651e3472b06800bda5e5ff7f6e8d9193466dcabe',
        inherited_original_retry_reference_data='0e4349eb53d281b643ee886feb001b955d70140a',
        inherited_energy_data='b488b39acf365a54e43f3fe1764042235a83919c',
        model_processes=2,original_HeadCalc_calls=6,compiler_and_link_commands=4,
        accepted_full_model_intervals=0,excluded_pair_actual_selections=0)
    if energy:
        manifest.update(role='Literal original conductive source and exact symbolic stock identity; first source selector failure retained as operator failure, no new thermal qualification',original_roles={names[0]:'Read-only source/symbolic contract plus explicit source-reader selector failure, zero compiler/model executions'},model_processes=0,original_HeadCalc_calls=0,compiler_and_link_commands=0)
        contract=ROOT/'integration/nomacro-science55/ENERGY_BOUNDARY_CONTRACT.md'
        data=contract.read_bytes();digest=H(data)
        files['methods/ENERGY_BOUNDARY_CONTRACT.md']=dict(bytes=len(data),sha256=digest,member='bodies/'+digest)
        bodies[digest]=data
    else:
        cache=work/'science55-original-retry-git-cache-v1/CACHE_CUSTODY.json'
        data=cache.read_bytes();digest=H(data)
        files['inherited-cache/CACHE_CUSTODY.json']=dict(bytes=len(data),sha256=digest,member='bodies/'+digest)
        bodies[digest]=data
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
    assert subprocess.run(['git','show-ref','--verify','--quiet',ref],cwd=ROOT).returncode == 1
    index = output/'retained.index'
    env = dict(os.environ, GIT_INDEX_FILE=str(index))
    git('read-tree','--empty',env=env)
    oid = git('hash-object','-w','--stdin',body=archive).decode().strip()
    git('update-index','--add','--cacheinfo','100644,'+oid+','+dest,env=env)
    tree = git('write-tree',env=env).decode().strip()
    commit = git('commit-tree',tree,'-p',actual,
                 '-p',manifest['inherited_original_head_data'],
                 '-p',manifest['inherited_original_retry_reference_data'],
                 '-p',manifest['inherited_energy_data'],
                 body=b'Retain Science55 actual local original retry, equation and independent constitutive observations\n').decode().strip()
    git('update-ref',ref,commit,'0'*40)
    retained = git('show',commit+':'+dest)
    assert retained == archive
    with zipfile.ZipFile(io.BytesIO(retained)) as z:
        for name,row in files.items():
            b = z.read(row['member'])
            assert len(b)==row['bytes'] and H(b)==row['sha256']
    receipt = dict(data=commit,ref=ref,path=dest,bytes=len(archive),sha256=H(archive),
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
    p.add_argument('--energy',action='store_true')
    a = p.parse_args()
    main(a.work,a.output,a.energy)
