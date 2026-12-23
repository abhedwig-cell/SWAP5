"""Read exact original archive schemas with declared legacy part spellings; never rewrite original manifests."""
import hashlib,io,json,zipfile
from pathlib import PurePosixPath
from frost_cde_drainage_science import View
SHA=lambda raw:hashlib.sha256(raw).hexdigest()

class Archive:
 def __init__(self,proof,stem,stack):
  assert '/' not in stem and '..' not in stem
  manifest=(proof/(stem+'.json')).read_bytes();self.record=json.loads(manifest);q=self.record
  archive=q.get('archive',stem+'.zip');assert archive==stem+'.zip'
  if 'parts' in q:parts=q['parts']
  elif 'byte_parts' in q:parts=[dict(file=v['path'],bytes=v['bytes'],sha256=v['sha256']) for v in q['byte_parts']]
  else:parts=[dict(file=archive,bytes=q['bytes'],sha256=q['sha256'])]
  assert parts
  chunks=[]
  for index,part in enumerate(parts,1):
   name=part['file'];assert name in [archive,archive+'.part'+str(index).zfill(3)]
   assert len(parts)==1 or name==archive+'.part'+str(index).zfill(3)
   raw=(proof/name).read_bytes();assert len(raw)==part['bytes'] and SHA(raw)==part['sha256'];chunks.append(raw)
  raw=b''.join(chunks);assert len(raw)==q['bytes'] and SHA(raw)==q['sha256']
  self.z=stack.enter_context(zipfile.ZipFile(io.BytesIO(raw)))
  members=q['members']
  if isinstance(members,list):
   self.names={v['path']:dict(bytes=v['bytes'],sha256=v['sha256']) for v in members};assert len(self.names)==len(members)
  else:self.names=members
  assert len(self.z.namelist())==len(set(self.z.namelist()))==len(self.names) and set(self.z.namelist())==set(self.names)
  assert all(not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts for name in self.names)
  assert self.z.testzip() is None
  self.manifest_sha256=SHA(manifest)
 def get(self,name):
  raw=self.z.read(name);item=self.names[name]
  if isinstance(item,str):
   # Older accepted manifests store member SHA alone; size/CRC remain in ZIP.
   assert len(item)==64 and all(c in '0123456789abcdef' for c in item)
   assert len(raw)==self.z.getinfo(name).file_size and SHA(raw)==item
  else:assert len(raw)==item['bytes'] and SHA(raw)==item['sha256']
  return raw
 def view(self,name):return View(self,name)
