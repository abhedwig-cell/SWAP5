"""Read exact retained byte-parts and explicitly located unchanged old bodies."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive

class Archive:
 def __init__(self,pin):
  self.pin=pin;self.previous={}
  if 'parts' in pin:
   manifest=json.loads(git('show',pin['data']+':'+pin['manifest_path']));assert manifest['bytes']==pin['bytes'] and manifest['sha256']==pin['sha256'] and manifest['parts']==pin['parts'];parts=[]
   for row in pin['parts']:
    body=git('cat-file','blob',pin['data']+':'+row['path']);assert len(body)==row['bytes'] and H(body)==row['sha256'];parts.append(body)
   raw=b''.join(parts)
  else:raw=git('cat-file','blob',pin['data']+':'+pin['path'])
  assert len(raw)==pin['bytes'] and H(raw)==pin['sha256'];self.zip=zipfile.ZipFile(io.BytesIO(raw));assert self.zip.testzip() is None;self.manifest=json.loads(self.zip.read('MANIFEST.json'));self.read_rows={}

 def old(self,pin,name):
  key=(pin['data'],pin['path'],pin['sha256'])
  if key not in self.previous:self.previous[key]=RetainedArchive(pin)
  archive=self.previous[key]
  if name in archive.manifest['files']:return archive.read(name)
  row=archive.manifest['external_actual_unchanged_member_locators'][name];return self.old(row['retained'],row['logical'])

 def read(self,name):
  row=self.manifest['files'][name]
  if 'external' in row:body=self.old(row['external']['retained'],row['external']['logical'])
  else:body=self.zip.read(row['member'])
  assert len(body)==row['bytes'] and H(body)==row['sha256'];self.read_rows[name]=row;return body
