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


def main(work, output, native=False):
    def git(*args, body=None, env=None):
        return subprocess.check_output(['git', *args], cwd=ROOT, input=body, env=env)
    assert not git('status', '--porcelain')
    actual = git('rev-parse', 'HEAD').decode().strip()
    output.mkdir(exist_ok=True)
    assert not list(output.iterdir())
    dest = DEST if not native else 'integration/nomacro-science54/RAW/SCIENCE54_NATIVE_MICRO_OXYGEN_PROTOCOL_RAW_V1.zip'
    ref = REF if not native else 'refs/heads/codex/nomacro-science54-native-protocol-data'
    names = (['science54-original-private-state-audit-v1'] + [
        'science54-micro-oxygen-refusal-O0-v'+str(i) for i in range(1,5)]) if not native else [
            'science54-original-private-state-audit-v1','science54-micro-oxygen-retry-O0-v1',
            'science54-micro-oxygen-retry-O0-v2','science54-original-native-http-v1']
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
    roles = {names[0]:'Source/retained-energy audit; FIRST_UNFROZEN is diagnostic only',
             names[1]:'Three successful compile/link commands, selector guard refusal before selected HeadCalc',
             names[2]:'Exact binary reuse, original irrigation-input initialization refusal, no selected HeadCalc',
             names[3]:'Exact binary reuse, actual dry original Newton call converged, NOT a refusal result'}
    if not native:
        roles[names[4]]='Two compile/link commands reusing original observed head; actual wet refusal and explicit observed revalidation'
    else:
        roles={names[0]:'Fresh independent source/local/native4 readings; inherited source audit and original unsuccessful roles unchanged',
               names[1]:'Actual wet refusal/revalidation, then operator timestep assertion544 refused before successful retries; NOT physical failure',
               names[2]:'Correct original factor3, actual wet refusal, original TimeControl5 and two successful exact same-origin HeadCalc calls; local O0 only',
               names[3]:'Four authentic native SCI93 HTTP ZIPs, terminal API custody, unchanged source/provider bytes and independent native4 reader'}
    manifest = dict(schema='SCIENCE54_ORIGINAL_LOCAL_STATE_RAW_CUSTODY_V1', actual_storage_source=actual,
        role='Source audit plus manufactured local ownership observation, NOT a public repair/native4/whole-energy/historical qualification',
        original_roles=roles,
        inherited_energy_data='b488b39acf365a54e43f3fe1764042235a83919c',
        inherited_Feddes_native_data='fc7afadb7bacb138e2c51d27c3c1cdff8c93910e',
        files=files)
    if native:
        manifest['role']='Native4 bounded original microscopic oxygen refusal/revalidation/direct-retry protocol; NOT a public repair or whole-energy/historical qualification'
        manifest['local_original_state_raw']='651e3472b06800bda5e5ff7f6e8d9193466dcabe'
        manifest['actual_science_source']='93f342e84d21784d447e4fe643cb1c1c77c49c76'
        manifest['actual_native_reader']='3789034ccd6d0e0dcff819b229d78441c3397610'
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
    extra = ['-p',manifest['local_original_state_raw']] if native else []
    commit = git('commit-tree',tree,'-p',actual,'-p',manifest['inherited_energy_data'],
                 '-p',manifest['inherited_Feddes_native_data'],
                 *extra,
                 body=b'Retain original Science54 local state observations and unchanged energy contract evidence\n').decode().strip()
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
    p.add_argument('--native',action='store_true')
    a = p.parse_args()
    main(a.work,a.output,a.native)
