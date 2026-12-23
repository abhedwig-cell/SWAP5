"""Preserve actual compact actors once, typed bytes and negative attempts included."""
import argparse,hashlib,io,json,subprocess,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',action='append',type=Path,required=True);p.add_argument('--name',required=True);p.add_argument('--base-index',type=Path);p.add_argument('--destination',type=Path);a=p.parse_args();destination=a.destination or D;destination.mkdir(parents=True,exist_ok=True)
 assert a.name.replace('_','').isalnum()and not(destination/(a.name+'.json')).exists()
 j=dict(actor_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),members={},objects={},parts={},scope='Exact existing file bytes including builds, native output, failures and negative controls. CAS is storage deduplication, not regenerated evidence.')
 if a.base_index:
  relative=a.base_index.resolve().relative_to(R).as_posix();ref=j['actor_head'];body=subprocess.check_output(['git','show',ref+':'+relative],cwd=R);base=json.loads(body)
  assert a.base_index.read_bytes().replace(b'\r\n',b'\n')==body
  for name,row in base['parts'].items():
   retained=subprocess.check_output(['git','show',ref+':integration/architecture-modularity01/'+name],cwd=R);assert H(retained)==row['sha256']
   if(a.base_index.parent/name).exists():assert retained==(a.base_index.parent/name).read_bytes()
  j.update(base_index=dict(ref=ref,path=relative,git_lf_sha256=H(body)),objects=dict(base['objects']),parts=dict(base['parts']))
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
     close();count+=1;target=destination/(a.name+f'_{count:03d}.zip');assert not target.exists();part=zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=9)
    member='objects/'+sha;part.writestr(member,body);j['objects'][sha]=dict(part=Path(part.filename).name,member=member)
 finally:close()
 for name in j['parts']:
  payload=(destination/name).read_bytes()if(destination/name).exists()else subprocess.check_output(['git','show',j['base_index']['ref']+':integration/architecture-modularity01/'+name],cwd=R)
  with zipfile.ZipFile(io.BytesIO(payload))as z:
   assert z.testzip()is None
   for sha,row in j['objects'].items():
    if row['part']==name:assert H(z.read(row['member']))==sha
 j.update(all_members_CRC_and_SHA256_read_back=True,logical_bytes=sum(x['bytes']for x in j['members'].values()),unique_objects=len(j['objects']),stored_bytes=sum(x['bytes']for x in j['parts'].values()))
 (destination/(a.name+'.json')).write_text(json.dumps(j,indent=2)+'\n');print(json.dumps({k:j[k]for k in('unique_objects','logical_bytes','stored_bytes')}))
if __name__=='__main__':main()
