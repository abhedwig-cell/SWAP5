"""Extract ONE retained supported composition; preserve archive member identity."""
import sys,json,hashlib
from pathlib import Path
from contextlib import ExitStack
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests/nomacro_drainage'))
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
revision='cfb0527cbe653c075ae9bd41ebe6e2ae66858d71'
stem='TILLAGE48_DISCOVERY_AND_REFERENCE_COMPONENT_RAW_V1'
prefix='work/tillage48-inputs-v1/'
out=Path(sys.argv[1]);out.mkdir()
with ExitStack() as stack:
 archive=Archive(GitArchiveSource(ROOT,revision),stem,stack)
 source=archive.get(prefix+'SOURCE.json');rows=json.loads(source)['rows']
 candidates=[r for r in rows if r['drainage']==1 and r['bottom']==6 and 'model1-redist2' in r['case']]
 assert len(candidates)==1,[(v['case']) for v in candidates]
 row=candidates[0];target=out/'input';target.mkdir()
 for name,digest in row['inventory'].items():
  raw=archive.get(prefix+row['case']+'/'+name)
  assert hashlib.sha256(raw).hexdigest()==digest
  p=target/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
 (out/'SOURCE.json').write_bytes(source)
 (out/'SELECTION.json').write_text(json.dumps(dict(retained_revision=revision,archive=stem,archive_manifest_sha256=archive.manifest_sha256,selection=row),indent=2))
 print(row['case'])
