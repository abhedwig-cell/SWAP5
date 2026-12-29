"""Pure exact native75 object-byte provider; never executes a closed owner."""
import io,json,sys,zipfile
from tests.nomacro_science71.git_bytes import RetainedArchive,H
PIN=dict(data='7c49fad64bc4fd12e902ced263f71179b1aa2b20',path='integration/nomacro-science75/RAW/SCIENCE75_FOUR_ORIGINAL_NATIVE_HTTP_AND_FRESH_LOCAL_READ_V1.zip',sha256='35cdcfa58628ba42fdfe85fa054cfc6818326ec4a709158f2f95882868dc5f78')
ACTORS={('linux','O0'):(16585474596,'569c56a9a6bee310a3a28a7ccf11dba653e540a1128bc8e6136c380bb2bd6a83'),('linux','O2'):(16586189149,'9c5e1f08b4c5f1f2aabe08c10a0fd725614d43f5ab564f30961087eb9832d877'),('win32','O0'):(16586889280,'815413a49c11a2e324668fe9f9228ace7f6db4c796ca2dbd5b8b2769290eb4ba'),('win32','O2'):(16587032739,'11558e452fffda85805870dbb9f3d9b5750fbdf52048497056c53fab4121e7e2')}
class OriginalNative75Cache:
 def __init__(self,opt,artifact=None):
  if artifact is None:artifact,sha=ACTORS[(sys.platform,opt)]
  else:sha=next(h for (_,o),(i,h) in ACTORS.items() if o==opt and i==artifact)
  self.pin=dict(PIN,original75_artifact=artifact,original_HTTP_sha256=sha)
  self.outer=RetainedArchive(PIN);self.locator='original-http/'+str(artifact)+'.zip';raw=self.outer.read(self.locator);assert H(raw)==sha
  self.z=zipfile.ZipFile(io.BytesIO(raw));assert self.z.testzip() is None
  names=[v.filename for v in self.z.infolist() if not v.is_dir()];assert len(names)==len(set(names))==153
  assert all(not n.startswith('/') and '\\' not in n and '..' not in n.split('/') for n in names)
  self.manifest=dict(files={n:dict(member=n,bytes=self.z.getinfo(n).file_size) for n in names});self.read_rows={}
  b=json.loads(self.read('BUILD.json'));assert b['actual_source']=='a2e747460efb6f1a3846cc0dcad0f927bf7bf242' and b['optimization']==opt
  assert b['status']=='COLD_REFERENCE_PG62_EXECUTED_INDEPENDENT_READ_PENDING' and b['native_actor']
 def read(self,name):
  b=self.z.read(name);self.read_rows[name]=dict(original_HTTP_member=self.locator,member=name,bytes=len(b),sha256=H(b));return b
