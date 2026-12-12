"""Derive explicitly synthetic thermal compositions from exact retained tillage seeds."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,re,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource

DATA='216200b6e900e5a70afe9e8f66cc04635e1d3acb'
STEM='TILLAGE50_WINDOWS_EIGHT_INLINE_CONTEXTS_NATIVE_PUBLIC_AND_TWELVE_BASE_PUBLIC_SEAMS_RAW_V1'
SHA='c3aeaee6d726fc6021945a7dae8e365f67ab8e0d0a85a486946289e6050b74f9'
H=lambda b:hashlib.sha256(b).hexdigest()

def materialize(repository,output):
    repository,output=Path(repository),Path(output)
    assert output.is_dir() and not list(output.iterdir())
    rows=[]
    with ExitStack() as stack:
        archive=Archive(GitArchiveSource(repository,DATA),STEM,stack)
        assert archive.record['sha256']==SHA
        original=archive.get('work/t50tilliv2/SOURCE.json');source=json.loads(original)
        for seed in source['rows']:
            for mode in ('constant','analytical'):
                short=seed['short']+('c' if mode=='constant' else 'a');root=output/short
                for name,digest in seed['inventory'].items():
                    raw=archive.get('work/t50tilliv2/'+seed['short']+'/'+name)
                    assert H(raw)==digest
                    target=root/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
                path=root/'swap.swp';raw=path.read_bytes();text=raw.decode('cp1252')
                def replace(text,key,value):
                    text,count=re.subn(r'(?mi)^(\s*'+key+r'\s*=\s*)[^!\r\n]+',lambda m:m[1]+str(value)+' ',text)
                    assert count==1,key
                    return text
                text=replace(text,'SWHEA',0 if mode=='constant' else 1)
                if mode=='analytical':
                    text=replace(text,'SWCALT',1)
                    assert not re.search(r'(?mi)^\s*(TAMPLI|TMEAN|TIMREF|DDAMP)\s*=',text)
                    text+='\r\n* Software forcing from retained temperature25 fixture, not field calibration.\r\nTAMPLI = 10.0\r\nTMEAN = 15.0\r\nTIMREF = 90.0\r\nDDAMP = 50.0\r\n'
                path.write_bytes(text.encode('cp1252'))
                inventory={p.relative_to(root).as_posix():H(p.read_bytes()) for p in root.rglob('*') if p.is_file()}
                rows.append(dict(short=short,case=seed['case']+'-'+mode,mode=mode,seed=seed['short'],seed_inventory=seed['inventory'],inventory=inventory,model=seed['model']))
    q=dict(status='EIGHT_RETAINED_MANAGEMENT_SEEDS_WITH_EXPLICIT_ORIGINAL_VALID_THERMAL_SOFTWARE_COMPOSITIONS',data=DATA,archive=STEM,archive_sha256=SHA,original_SOURCE_sha256=H(original),coefficient_source='b9eee0f17cf45791e5a772d3ac9a4a75bba00c42:HYDRAULIC25_WINDOWS_PREFLIGHT_RAW_V1:analytical-Snow-feedback/O0/v3/analytical-water-snow1-mean6-i1-h1-v1/trajectory/original/swap.swp',synthetic_software_inputs_not_historical_calibration=True,rows=rows,model_executions=0,compiler_executions=0)
    (output/'SOURCE.json').write_text(json.dumps(q,indent=2)+'\n')
    return q
