"""Read exact native43 compiler objects from original admitted73 HTTP packages."""
import io,json,sys,zipfile
from tests.nomacro_science71.git_bytes import RetainedArchive,H
PIN=dict(data='84de1f0ade454773ad6039e1907b02e362da0a36',path='integration/nomacro-science73/RAW/SCIENCE73_ORIGINAL_NATIVE_HTTP_AND_FRESH_READ_V1.zip',sha256='32a835814aaa98ccc123a3f0ac62c69e98c19e179b39fcb9578469be106a1b06')
ACTORS={
 ('linux','O0'):(16571208663,'e82820f13cf5b72264691cf7f03afc50a3ef4ddf561b554fef1b052befd598ca'),
 ('linux','O2'):(16570544876,'b2319f7d59cff823c0e54e956707f26f2169aa3efdb0b25fbb09adf2949794cb'),
 ('win32','O0'):(16572230323,'8d40cb1130198da37020110c5932abf0cd6f6a0023eb06fc476f74d08e00a247'),
 ('win32','O2'):(16570108598,'a0e6ea9066eebe2865514e551f8037a0dd702994ca6549f6adb3d48da6837f8e')}
class OriginalNative73Cache:
 def __init__(self,opt,artifact=None):
  if artifact is None:artifact,sha=ACTORS[(sys.platform,opt)]
  else:sha=next(h for (_,o),(i,h) in ACTORS.items() if o==opt and i==artifact)
  self.pin=dict(PIN,original73_artifact=artifact,original_HTTP_sha256=sha)
  self.outer=RetainedArchive(PIN);self.locator='original-http/'+str(artifact)+'.zip';raw=self.outer.read(self.locator);assert H(raw)==sha
  self.z=zipfile.ZipFile(io.BytesIO(raw));assert self.z.testzip() is None
  names=[v.filename for v in self.z.infolist() if not v.is_dir()];assert len(names)==len(set(names))
  assert all(not n.startswith('/') and '\\' not in n and '..' not in n.split('/') for n in names)
  self.manifest=dict(files={n:dict(member=n,bytes=self.z.getinfo(n).file_size) for n in names});self.read_rows={}
  b=json.loads(self.read('BUILD.json'));assert b['actual_source']=='2c426c2b282a6750aee53b773cc06614ec5c5d47' and b['optimization']==opt
  assert b['status']=='ACTUAL_MATERIAL73_JOINT_HOT_COLD_EXECUTED_INDEPENDENT_READ_PENDING'
 def read(self,name):
  b=self.z.read(name);self.read_rows[name]=dict(original_HTTP_member=self.locator,member=name,bytes=len(b),sha256=H(b));return b
