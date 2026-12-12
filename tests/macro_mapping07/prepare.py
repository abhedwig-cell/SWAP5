"""Reconstruct exact test inputs and read independent immutable original oracles."""
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
BASE = '1eea023439958f565400395c7822d38f7d01eb3b'
DATA = '4358898220ef6753088e1e295bb422d5df518844'


def git(*args):
    # The fresh isolated Actions clone may need exactly the immutable data
    # commit and selected blobs. Never fetch into the large shared Windows store.
    ci=os.environ.get('GITHUB_ACTIONS')=='true'
    if ci and args[0]=='show':
        ref=args[1].split(':',1)[0]
        known=subprocess.run(['git','cat-file','-e',ref+'^{commit}'],cwd=ROOT,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'})
        if known.returncode:
            assert ref in (BASE,DATA)
            subprocess.run(['git','fetch','--no-tags','--depth=1','--filter=blob:none','origin',ref],cwd=ROOT,check=True,timeout=60)
    env={**os.environ}
    if not ci:env['GIT_NO_LAZY_FETCH']='1'
    else:env.pop('GIT_NO_LAZY_FETCH',None)
    return subprocess.check_output(['git', *args], cwd=ROOT, env=env)


def sha(b): return hashlib.sha256(b).hexdigest()


def prepare(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=False)
    envelope = json.loads((ROOT/'app/hybrid_water/macro_v5_envelope07.json').read_text(encoding='utf-8'))
    case = out/'case'; case.mkdir()
    for name, digest in envelope['original_inputs'].items():
        b = git('show', BASE + ':' + envelope['source_directory'] + name)
        assert sha(b) == digest
        dest=case/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
    original = (case/'swap.swp').read_bytes()
    projected = (ROOT/'tests/macro_mapping07/fixtures/swap-water.swp').read_bytes().replace(b'\r\n',b'\n')
    assert sha(projected) == envelope['projected_swp_sha256']
    # Exact inverse proves no undisclosed source-input projection.
    assert projected.replace(b'  SWHEA = 0 ',b'  SWHEA = 1 ',1) == original
    (case/'swap.swp').write_bytes(projected)
    declaration = dict(physical_operator=envelope['physical_operator'],
                       active_v5_sorptivity=envelope['active_v5_sorptivity'],projection=envelope['projection'])
    (out/'declaration.json').write_text(json.dumps(declaration,indent=2)+'\n')
    oracle = out/'oracle'; oracle.mkdir()
    custody = []
    archives = [
        ('PRIORITY04_HYDRAULIC_WALL_ORIGINAL_O0_EVIDENCE.zip',
         '6e04b189753e8873d3965ab5ea4ccf776ec540945a874e7600f45adbc5cc8735',
         'raw/original-initialization-003/'),
        ('PRIORITY04_SURFACE_INPUT_EVIDENCE.zip',
         '2ea96319b43a6f7f9010efa825f8ab35fc583742231b593462da25bf8691cde5',
         '/original-request-surface-007/'),
    ]
    for name, digest, prefix in archives:
        b = git('show', DATA + ':integration/macro-complete01/' + name)
        assert sha(b) == digest
        z = zipfile.ZipFile(io.BytesIO(b)); manifest = json.loads(z.read('manifest.json'))
        rows = manifest.get('files', []) or [dict(v,path=k.replace('\\','/')) for k,v in manifest['identities'].items()]
        selected = []
        for row in rows:
            path = row['path']
            if prefix not in path or Path(path).name not in ('initial-context.bin','result.json','root-context.bin','demand-context.bin','surface-result.bin','first-request.bin'):
                continue
            data = z.read(row['member']); assert sha(data)==row['sha256'] and len(data)==row['bytes']
            dest = ('initial-' if 'original-initialization' in path else 'forcing-') + Path(path).name
            (oracle/dest).write_bytes(data); selected.append(dict(row,export=dest))
        custody.append(dict(commit=DATA,archive=name,sha256=digest,selected_members=selected))
    (out/'oracle-custody.json').write_text(json.dumps(custody,indent=2)+'\n')
    return case, declaration


if __name__ == '__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();prepare(a.output)
