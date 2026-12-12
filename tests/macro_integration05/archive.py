"""Byte-preserving single-copy capsule. Manifest records original paths/roles."""
import argparse,hashlib,json,zipfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert a.raw.is_dir()and not a.output.exists();seen=set();rows=[]
 with zipfile.ZipFile(a.output,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for path in sorted(a.raw.rglob('*')):
   if not path.is_file():continue
   assert not path.is_symlink();b=path.read_bytes();digest=H(b);name=path.relative_to(a.raw).as_posix()
   role='original observed candidate native/build/source/input evidence'
   if name.startswith(('named-grass-006','initial-sparse','cold-initial','canonical69-source-baseline-setup')):role='original technical refusal before model; never PASS'
   if 'baseline69-'in name or 'BASELINE69_'in name:role='original canonical69 admission/source authority; not a new execution'
   rows.append(dict(path=name,original_path=str(path),bytes=len(b),sha256=digest,member='bodies/'+digest,role=role))
   if digest not in seen:z.writestr('bodies/'+digest,b);seen.add(digest)
  manifest=dict(scope='Exact original candidate observations, including failed setup and unchanged predecessor authority; no automatic admission.',files=rows)
  z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
 with zipfile.ZipFile(a.output)as z:
  assert z.testzip()is None
  for x in rows:
   b=z.read(x['member']);assert len(b)==x['bytes']and H(b)==x['sha256']
 print(json.dumps(dict(path=str(a.output),bytes=a.output.stat().st_size,sha256=H(a.output.read_bytes()),paths=len(rows),unique_bodies=len(seen)),indent=2))
if __name__=='__main__':main()
