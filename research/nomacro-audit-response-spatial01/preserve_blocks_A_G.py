"""Preserve actual unique research observations, including failed controllers."""
from pathlib import Path
import hashlib, json, shutil, zipfile

R=Path(__file__).resolve().parents[2]
W=Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600')
E=W/'evidence/audit-response-spatial01'
P=Path(__file__).resolve().parent
SHA=lambda b:hashlib.sha256(b).hexdigest()

def main():
    raw=P/'evidence/A_G_RAW_V1.zip';index=P/'evidence/A_G_RAW_V1.index.json'
    assert not raw.exists() and not index.exists();raw.parent.mkdir(exist_ok=True)
    blocks=[p for p in sorted(E.iterdir()) if p.is_dir() and p.name.startswith(tuple('block-'+k+'-' for k in 'ABCDEFG'))]
    assert [p.name for p in blocks]==['block-A-v1','block-B-v1','block-B-v2','block-C-v1','block-C-v2','block-C-v3','block-D-v1','block-D-v2','block-E-v1','block-E-v2','block-F-v1','block-F-v2','block-G-v1']
    meta=E/'retained-build-metadata-v1';assert not meta.exists();meta.mkdir()
    allocations=[]
    for block in blocks:
        for path in block.rglob('*-allocation.json'):
            data=json.loads(path.read_bytes());build=Path(data['path']).resolve()
            assert build.is_relative_to(W.resolve()) and build!=W.resolve()
            allocations.append(dict(allocation_record=str(path),path=str(build)))
            if not build.exists():continue
            files=[p for p in build.rglob('*') if p.is_file() and (p.name in ['BUILD.json','component-errors.log'] or p.suffix.lower() in ['.log','.stdout','.stderr'])]
            for source in files:
                target=meta/build.name/source.relative_to(build);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
    (meta/'allocations.json').write_text(json.dumps(allocations,indent=2)+'\n')
    selected=[(p.relative_to(E).as_posix(),p) for root in [*blocks,meta] for p in sorted(root.rglob('*')) if p.is_file()]
    selected += [(p.name,p) for p in sorted(E.glob('*.json'))]
    assert len({name for name,path in selected})==len(selected)
    members={}
    with zipfile.ZipFile(raw,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,path in selected:
            data=path.read_bytes();members[name]=dict(bytes=len(data),sha256=SHA(data));z.writestr(name,data)
    with zipfile.ZipFile(raw) as z:
        assert z.testzip() is None and sorted(z.namelist())==sorted(members)
        for name,expected in members.items():
            data=z.read(name);assert len(data)==expected['bytes'] and SHA(data)==expected['sha256']
    result=dict(archive=raw.name,bytes=raw.stat().st_size,sha256=SHA(raw.read_bytes()),members=members,
        included_blocks=[p.name for p in blocks],member_count=len(members),
        role='UNIQUE_RESEARCH_EVIDENCE_ORIGINAL_AND_CORRECTED_ROLES_SEPARATE_NO_CANONICAL_ADMISSION',
        original_audit=dict(commit='60527ce30ef106ba37dda708d5c56769e49ed6e7',
            raw_archive_sha256='b29cac8b884f840291185f664283f76ab8f07401f5adca9d02751047c9173f7a',not_duplicated_or_replaced=True),
        failures_preserved=['B-v1 allocator schema zero executions','B-v2 terminal HEAD guard research-only commit',
            'C-v1 missing archive-path assumption zero executions','C-v2 selected-vs-literal compiler source custody zero executions',
            'D-v1 CRLF insertion-anchor preflight zero executions','E-v1 TTUTIL diagnostic-unit collision (zero scientific node outputs)',
            'F-v1 controller process-local revision assertion; actual physical continuation retained exactly',
            'All original failed units-oracle nodes and all old/remaining noncontracting norms'],
        excluded_reproducible_build_products='Compiler executables/objects/modules remain registered with actual source, recipe and hashes; unique source/input/output retained here',
        verification='Full member CRC, inventory, byte length and SHA256 reread; source bytes untouched')
    index.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k in ['archive','bytes','sha256','member_count','included_blocks']},indent=2))

if __name__=='__main__':main()
