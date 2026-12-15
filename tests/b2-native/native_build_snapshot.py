"""Freeze exact native compile inputs inside the caller's allocated build."""
import hashlib,json
from pathlib import Path
def snapshot_sources(root,out,closure,label):
 files=[];manifest={}
 for name in closure:
  source=(root/name).resolve();raw=source.read_bytes()
  try:relative=source.relative_to(root.resolve())
  except ValueError:relative=Path('external')/hashlib.sha256(str(source).encode()).hexdigest()[:16]/source.name
  target=out/(label+'_sources')/relative;target.parent.mkdir(exist_ok=True,parents=True);target.write_bytes(raw)
  files.append(str(target));manifest[name]=hashlib.sha256(raw).hexdigest()
 (out/(label+'_source_manifest.json')).write_text(json.dumps(manifest,indent=2))
 return files,manifest
