"""Preserve actual unique raw outputs before releasing reproducible working copies."""
import argparse,hashlib,json,zipfile
from pathlib import Path
SHA=lambda b:hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--work',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 root=a.work.resolve();assert root.name=='audit-O2';out=a.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
 assert not out.exists();index={};products={}
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p in sorted(root.rglob('*')):
   if not p.is_file():continue
   assert not p.is_symlink() and p.resolve().is_relative_to(root)
   b=p.read_bytes();name=p.relative_to(root).as_posix();entry=dict(bytes=len(b),sha256=SHA(b))
   if p.suffix.lower() in ['.exe','.dll','.o','.mod','.smod','.a','.pyc']:
    products[name]=entry;continue
   info=zipfile.ZipInfo(name,date_time=(2026,12,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,b);index[name]=entry
 with zipfile.ZipFile(out) as z:
  assert z.testzip() is None
  for name,item in index.items():assert SHA(z.read(name))==item['sha256']
 manifest=dict(archive=out.name,sha256=SHA(out.read_bytes()),bytes=out.stat().st_size,source_root=str(root),members=index,
   excluded_reproducible_build_products=products,
   rule='All actual raw source/input/results/logs, including failed/censored attempts, retained. Only reproducible compiler products excluded; their identities remain bound.',
   historical_evidence='Existing pinned repository archives are referenced, not copied into this capsule.')
 out.with_suffix('.index.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(dict(bytes=manifest['bytes'],members=len(index),sha256=manifest['sha256'])))
if __name__=='__main__':main()
