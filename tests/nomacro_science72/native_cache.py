"""Read exact native71 compiler products, retaining original scientific roles.

This is byte custody, not execution/projection of an old scientific owner.
Only source/compiler/flags/ABI compatible objects can be consumed by builder72.
"""
import io,json,sys,zipfile
from tests.nomacro_science71.git_bytes import H,git
DATA='c19898a252b0e91c29875be5bfdec315619d762e'
PATH='integration/nomacro-science71/RAW/SCIENCE71_FIRST_ORIGINAL_NATIVE_HTTP_V1.zip'
SHA='dc879bee820ff7483491772dada2a787294cc475fcf4fcbcc4f23fe43520e37c'
class NativeCompilerArchive:
 def __init__(self,opt,artifact_id=None):
  raw=git('show',DATA+':'+PATH);assert H(raw)==SHA
  outer=zipfile.ZipFile(io.BytesIO(raw));assert outer.testzip() is None
  host='windows-latest' if sys.platform=='win32' else 'ubuntu-latest'
  name='SCIENCE71-'+host+'-'+opt
  row,=[r for r in json.loads(outer.read('MANIFEST.json'))['artifacts'] if (r['artifact']['id']==artifact_id if artifact_id is not None else r['artifact']['name']==name)]
  artifact=row['artifact'];body=outer.read('artifacts/'+str(artifact['id'])+'.zip')
  assert artifact['name'].endswith('-'+opt)
  assert len(body)==artifact['size_in_bytes'] and 'sha256:'+H(body)==artifact['digest']
  self.original=zipfile.ZipFile(io.BytesIO(body));assert self.original.testzip() is None
  self.pin=dict(data=DATA,path=PATH,sha256=SHA,original_artifact=artifact['id'],original_artifact_sha256=H(body),original_matrix_conclusion='failure',original_scientific_actor='d005c07054d30cfbd0e611b1441ca50769e965d4',original_Windows_O2_individual_N4_SIGSEGV_still_unresolved=True)
  self.manifest=dict(files={p:dict(member=p,bytes=i.file_size) for p in self.original.namelist() for i in [self.original.getinfo(p)] if not i.is_dir()});self.read_rows={}
  b=json.loads(self.read('trajectory/BUILD.json'))
  assert b['actual_source']==self.pin['original_scientific_actor'] and b['status']=='ACTUAL_JOINT_SURFACE71_HOT_AND_PROCESS_COLD_TRAJECTORY_EXECUTED_INDEPENDENT_READ_PENDING'
  assert all(e['returncode']==0 for e in b['events'])
 def read(self,name):
  value=self.original.read(name);row=self.manifest['files'][name];assert len(value)==row['bytes']
  self.read_rows[name]=dict(**row,sha256=H(value),original_artifact=self.pin['original_artifact'],original_artifact_sha256=self.pin['original_artifact_sha256'])
  return value
