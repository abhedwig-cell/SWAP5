"""Pure original78 nested native bytes; no model, compiler, or closed owner."""
import io,json,os,zipfile
from tests.nomacro_science71.git_bytes import RetainedArchive,H
PIN=dict(data='0b790015072a0463c9e0cb5d3cb9cbcc38755bb5',path='integration/nomacro-science78/RAW/SCIENCE78_FOUR_ORIGINAL_NATIVE_HTTP_AND_FRESH_LOCAL_READ_V1.zip',sha256='e8d2a1d3cd115ca4b8977986a8474f918273577fe2e48c055e3a566bfc2eb47f')
PRODUCER='819e052161abdc8c3ec9bf285c869f6297847883'
PACKAGES={16596881735:('posix','O0','3a37c873af7fd9d1f614405d64091255b05da6fa2c3ee2a5038610255e7cd6b6'),16596721960:('posix','O2','875a0d834cb2799427ade1bec505be58d02c4a0aef9a9690431b024e9c3d05df'),16596528036:('nt','O2','e1d8b5086e9453d0de249e80d0c407d16414ed15b245dce261744b34c072cd8d'),16596084262:('nt','O0','49d081431b60dd38fd59b68b23e2095baa16bdc84689ce4e07603355cb8827ab')}

class OriginalNative78Cache:
 def __init__(self,opt,artifact=None):
  if artifact is None:
   ids=[aid for aid,(host,optimization,_) in PACKAGES.items() if host==os.name and optimization==opt];assert len(ids)==1;artifact=ids[0]
  host,optimization,sha=PACKAGES[artifact];assert optimization==opt
  ar=RetainedArchive(PIN);assert ar.manifest['actual_producer']==ar.manifest['actual_independent_reader']==PRODUCER and ar.manifest['actual_run']==48928193882
  name='original-http/'+str(artifact)+'.zip';body=ar.read(name);assert H(body)==sha
  self.z=zipfile.ZipFile(io.BytesIO(body));assert self.z.testzip() is None
  self.manifest=dict(files=ar.manifest['original_HTTP_members'][str(artifact)]);assert set(self.manifest['files'])=={v.filename for v in self.z.infolist() if not v.is_dir()}
  self.pin={**PIN,'original_artifact':artifact,'original_HTTP_member':name,'original_HTTP_sha256':sha,'original_native_host':host,'actual_source':PRODUCER,'original_run':48928193882}
  self.read_rows={};b=json.loads(self.read('BUILD.json'));assert b['actual_source']==PRODUCER and b['native_actor'] and b['optimization']==opt
 def read(self,name):
  row=self.manifest['files'][name];body=self.z.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256'] and row['nested_member']==name and row['original_HTTP_member']==self.pin['original_HTTP_member']
  self.read_rows[name]=dict(bytes=len(body),sha256=H(body),original_HTTP_member=self.pin['original_HTTP_member'],nested_member=name,decode='Read exact retained whole original HTTP ZIP, decompress exact original member, check CRC/SHA256.')
  return body
