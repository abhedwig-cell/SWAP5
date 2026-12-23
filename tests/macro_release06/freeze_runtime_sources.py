"""Exact immutable source capsule for a live producer's own public cold runs."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();meta=json.loads((a.bundle/'APPLICATION.json').read_text());paths=dict(meta['host_sources'])
for row in meta['build']['compile']:
 if row['source']in paths:assert paths[row['source']]==row['source_sha256']
 paths[row['source']]=row['source_sha256']
a.output.mkdir(parents=True,exist_ok=False)
for name,digest in paths.items():
 body=(ROOT/name).read_bytes();assert H(body)==digest,name;dest=a.output/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(body);assert H(dest.read_bytes())==digest
r=dict(role='Exact source-body capsule for live final006producer own public cold; no new model, execution or build rebinding.',binding=meta['binding'],host_source_head=meta.get('host_source_head'),build_source_head=meta['build']['source_head'],files=paths,bytes=sum((a.output/n).stat().st_size for n in paths),model_calls=0)
(a.output/'SOURCE_CUSTODY.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(role=r['role'],files=len(paths),bytes=r['bytes'])))
