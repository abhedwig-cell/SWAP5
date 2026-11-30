"""Seal the focused authority review; existing model raw remains in BLOCK39_42."""
from pathlib import Path
import json,hashlib,zipfile,subprocess
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01'
review=Path('C:/Users/Veldh012/SWAP5-work/01a1d419-6607-7c12-b0dc-f8ae427e8330-3bef53d8/contact-contract43')
files={'review/'+p.name:p for p in review.iterdir() if p.is_file()}
for rel in ['tests/macro_complete01/assess_contact_contract43.py','tests/macro_complete01/seal_contact_contract43.py','app/hybrid_water/macro_attached_contact.py','app/hybrid_water/macro_effective_flow_zone.f90','app/hybrid_water/macro_contact_gradient.f90','integration/macro-complete01/BLOCK43_CONTACT_CONTRACT.json','integration/macro-complete01/CONTRACT.md']:
 files['source/'+rel]=ROOT/rel
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest={name:dict(sha256=sha(p),bytes=p.stat().st_size) for name,p in files.items()}
archive=R/'BLOCK43_EVIDENCE.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for name,p in files.items():z.write(p,name)
 z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(archive) as z:
 for name,m in manifest.items():
  data=z.read(name);assert len(data)==m['bytes'] and hashlib.sha256(data).hexdigest()==m['sha256']
q=dict(sha256=sha(archive),bytes=archive.stat().st_size,members=len(manifest),all_members_read_and_hash_verified=True,source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),models_launched=0,physics_or_solver_changes=0,raw_model_evidence='BLOCK39_42_EVIDENCE.zip',raw_model_archive_sha256=json.loads((R/'BLOCK39_42_EVIDENCE.json').read_text())['sha256'],manual_source_sha256='1cf1c350870fc7f7923dc17878fefa0dd2dc58b40fffb34b8d255d5a7fd2a82e',scope='Focused original-equation/manual/source contract review and exact comparison of already-existing O0/O2 witnesses; not a corrected-rate model qualification')
(R/'BLOCK43_EVIDENCE.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q))
