"""Read exact selected scientific bytes from bounded retained Git ZIP parts."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H,blobs

class Views:
 def __init__(self,pin):
  self.pin=pin;parts=blobs(pin['data'],[p['path'] for p in pin['parts']]);rows=[]
  for row in pin['parts']:
   b=parts[row['path']];assert H(b)==row['sha256'] and len(b)==row['bytes'];rows.append(b)
  raw=b''.join(rows);assert H(raw)==pin['sha256'] and len(raw)==pin['bytes'];self.z=zipfile.ZipFile(io.BytesIO(raw));assert self.z.testzip() is None;self.manifest=json.loads(self.z.read('MANIFEST.json'));self.read_rows={}
  assert self.manifest['format']=='SCIENCE110_EXACT_SELECTED_SCIENTIFIC_VIEWS_V1' and self.manifest['full_original_HTTP_parts_retained_and_all_member_bytes_read'] is True
 def read(self,name):
  row=self.manifest['files'][name];b=self.z.read(row['member']);assert H(b)==row['sha256'] and len(b)==row['bytes'];self.read_rows[name]=row;return b

class ViewPath:
 def __init__(self,reader,path):self.reader=reader;self.path=path.rstrip('/')
 def __truediv__(self,name):return ViewPath(self.reader,self.path+'/'+str(name))
 def read_bytes(self):return self.reader(self.path)
 def read_text(self,encoding='utf8',**kwargs):return self.read_bytes().decode(encoding)
 def open(self,mode='r',encoding='utf8',**kwargs):
  assert mode in ['r','rb'];return io.BytesIO(self.read_bytes()) if mode=='rb' else io.StringIO(self.read_text(encoding))
