"""Preserve actual compact actors once, typed bytes and negative attempts included."""
import argparse,hashlib,json,subprocess,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',action='append',type=Path,required=True);p.add_argument('--name',required=True);a=p.parse_args()
 assert a.name.replace('_','').isalnum()and not(D/(a.name+'.json')).exists()
 j=dict(actor_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),members={},objects={},parts={},scope='Exact existing file bytes including builds, native output, failures and negative controls. CAS is storage deduplication, not regenerated evidence.')
 part=None;count=0
 def close():
  if part is not None:
   path=Path(part.filename);part.close();j['parts'][path.name]=dict(sha256=H(path.read_bytes()),bytes=path.stat().st_size)
 try:
  for root in a.root:
   assert root.is_dir()
   for path in sorted(root.rglob('*')):
    if not path.is_file():continue
    name=root.name+'/'+path.relative_to(root).as_posix();body=path.read_bytes();sha=H(body);assert name not in j['members'];j['members'][name]=dict(sha256=sha,bytes=len(body))
    if sha in j['objects']:continue
    if part is None or part.fp.tell()>24*1024*1024:
     close();count+=1;target=D/(a.name+f'_{count:03d}.zip');assert not target.exists();part=zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=9)
    member='objects/'+sha;part.writestr(member,body);j['objects'][sha]=dict(part=Path(part.filename).name,member=member)
 finally:close()
 for name in j['parts']:
  with zipfile.ZipFile(D/name)as z:
   assert z.testzip()is None
   for sha,row in j['objects'].items():
    if row['part']==name:assert H(z.read(row['member']))==sha
 j.update(all_members_CRC_and_SHA256_read_back=True,logical_bytes=sum(x['bytes']for x in j['members'].values()),unique_objects=len(j['objects']),stored_bytes=sum(x['bytes']for x in j['parts'].values()))
 (D/(a.name+'.json')).write_text(json.dumps(j,indent=2)+'\n');print(json.dumps({k:j[k]for k in('unique_objects','logical_bytes','stored_bytes')}))
if __name__=='__main__':main()
