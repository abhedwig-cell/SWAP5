"""Deterministic, self-contained two-profile RC source package; no release/tag."""
import argparse,hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def package(ref,output):
    output=Path(output)
    if output.exists():raise FileExistsError(output)
    commit=subprocess.check_output(['git','rev-parse',ref+'^{commit}'],cwd=ROOT,text=True).strip()
    paths=['app','src','tools/solute','tools/vq','tests/nomacro_drainage','tests/nomacro_scheduled_subsurface',
           'tests/macro_core','tests/macro_release06','tests/macro_integration05','tests/macro_general07',
           'tests/macro_project08','tests/support','reference/swap-4.3.1/projects',
           'reference/swap-4.3.1/source-archives','reference/swap-4.3.1/patches',
           'integration/release-consolidation01/examples','integration/release-consolidation01/STATUS.json',
           'docs/science/RELEASE06_PRACTICAL_USER_ROUTE.md','docs/science/MACRO_V5_PUBLIC_PROJECT06.md','SWAP5_RC1_GUIDE.md','README.md']
    # Compact qualification records travel with the source; raw proof parts
    # remain separately addressable, avoiding recursive package inclusion.
    records=subprocess.check_output(['git','ls-tree','-r','--name-only',commit,'integration/release-consolidation01'],cwd=ROOT,text=True).splitlines()
    paths.extend(n for n in records if n.count('/')==2 and (n.endswith('.json')or n.endswith('.md')) and n not in paths and not n.endswith(('/FINAL_SOURCE.json','/FINAL_PACKAGE_READBACK.json')))
    if 'integration/release-consolidation01/raw/MANIFEST.json' in records:paths.append('integration/release-consolidation01/raw/MANIFEST.json')
    raw=subprocess.check_output(['git','archive','--format=zip',commit,*paths],cwd=ROOT)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:files={n:z.read(n) for n in z.namelist() if not n.endswith('/')}
    # Source-bound examples must retain their original bytes across Git/text
    # attributes. Check these before any model or compiler can be selected.
    example='integration/release-consolidation01/examples/macro-normalized/'
    project=json.loads(files[example+'project.json'])
    for row in project['inputs'].values():
        assert hashlib.sha256(files[example+row['path']]).hexdigest()==row['sha256'],row['path']
    manifest=dict(release_candidate='SWAP5-JOINT-RC1',source_commit=commit,
                  profiles=['SWAP5 Water','SWAP5 Water + Macro v5'],
                  release_decision='CANDIDATE_ONLY_REQUIRES_OWNER_APPROVAL_FOR_FINAL_RELEASE_OR_TAG',
                  files={n:hashlib.sha256(v).hexdigest()for n,v in sorted(files.items())})
    files['RELEASE_MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED)as z:
        for n,v in sorted(files.items()):
            info=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,v)
    with zipfile.ZipFile(output)as z:
        assert z.testzip()is None
        for n,v in files.items():assert z.read(n)==v
    result=dict(source_commit=commit,archive=output.name,sha256=hashlib.sha256(output.read_bytes()).hexdigest(),bytes=output.stat().st_size,members=len(files),all_members_verified=True)
    output.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--ref',default='HEAD');p.add_argument('--output',type=Path,required=True);a=p.parse_args();package(a.ref,a.output)
