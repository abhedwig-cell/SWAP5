"""Preserve original execution/build evidence once centrally, with every member hash."""
import hashlib,json,subprocess,sys,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];W=R.parent;O=R/'integration/nomacro-modularity01'
destination=Path(sys.argv[1]).resolve();destination.mkdir(parents=True,exist_ok=True)
archive=destination/'RAW_EVIDENCE.zip';assert not archive.exists()
entries=[]
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for label in ('modularity-execution','modularity-O0','modularity-O2'):
  for p in sorted((W/label).rglob('*')):
   if not p.is_file():continue
   rel=p.relative_to(W/label).as_posix()
   # Original distribution already exists immutably in repository source archives.
   # Retain exact prepared build/source bytes and all actually executed input copies.
   if label=='modularity-execution' and rel.startswith('provider/distribution/'):continue
   name=label+'/'+rel;raw=p.read_bytes()
   entries.append(dict(path=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
   z.writestr(name,raw)
assert entries
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and len(z.namelist())==len(entries)
 for item in entries:
  raw=z.read(item['path']);assert len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256']
q=dict(status='ORIGINAL_RAW_BYTES_CENTRALLY_PRESERVED_AND_REOPENED_VERIFIED',archive=str(archive),bytes=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),research_method_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),canonical_source='33000391f7a654756ba63d07b06fd9730536bb08',members=entries,original_distribution_source='reference/swap-4.3.1/source-archives at pinned canonical; prepared sources/objects and actual executed inputs retained',scientific_certification=False)
text=json.dumps(q,indent=2)+'\n';(O/'RAW_EVIDENCE.json').write_text(text);(destination/'RAW_EVIDENCE.json').write_text(text)
print(dict(status=q['status'],bytes=q['bytes'],members=len(entries),sha256=q['sha256'],archive=str(archive)))
