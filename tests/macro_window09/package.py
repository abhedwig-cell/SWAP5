"""Preserve actual local primary, negative, failed and build observations once."""
import argparse,hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def H(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);a=p.parse_args()
 files=[(p.relative_to(a.evidence).as_posix(),p)for p in sorted(a.evidence.rglob('*'))if p.is_file()]
 for opt in ('O0','O2'):
  r=json.loads((a.evidence/(opt+'-window004')/'result.json').read_text());assert r['build_complete']
  files.append(('final-executables/'+opt+'.exe',Path(r['executable'])))
 out=ROOT/'integration/macro-window09';entries=[];seen=set();buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for name,path in files:
   b=path.read_bytes();digest=H(b);member='bodies/'+digest
   if member not in seen:z.writestr(member,b);seen.add(member)
   entries.append(dict(path=name,member=member,sha256=digest,bytes=len(b)))
  z.writestr('manifest.json',json.dumps(dict(files=entries,role='Actual original records; failures remain failures; no provenance relabelling'),indent=2)+'\n')
 raw=buf.getvalue();(out/'WINDOW_RAW.zip').write_bytes(raw)
 audit=json.loads((a.evidence/'independent-audit.json').read_text())
 receipt=dict(archive='WINDOW_RAW.zip',sha256=H(raw),bytes=len(raw),members=len(entries),
  science_source='5e2017ea01d4ce5f0379fa2fddfc1f8bd3398796',full_O0_O2_native_exact=audit['all_complete_O0_O2_native_images_exact'],
  independent_audit=audit,canonical_admitted=False,public_scope='one exact original first source boundary plus first wet proposal and own continuation')
 (out/'LOCAL_GATES.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items()if k!='independent_audit'}))
if __name__=='__main__':main()
