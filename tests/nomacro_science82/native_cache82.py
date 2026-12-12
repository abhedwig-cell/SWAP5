"""Read exact retained SCI81 native object bytes, never execute a closed owner."""
import io,json,os,zipfile
from tests.nomacro_science71.git_bytes import RetainedArchive,H
PIN=dict(data='d09d46c813bba79d7d5ce995b4dbc6bed7af63c9',path='integration/nomacro-science81/RAW/SCIENCE81_FOUR_ORIGINAL_NATIVE_HTTP_AND_FRESH_LOCAL_READ_V1.zip',sha256='734dfeb98cdd458ac04584ae32fa69f13f7a1a7ad24b24ef78917276c38d6134')
PRODUCER='e0e3c267b1ffaf2f52275520041f1b7b9fa5114d'
PACKAGES={16608843466:('posix','O2','4be66e831446e49849fc11435d5fb9d953161336da18b5a46870c435abe7458c'),16608624111:('posix','O0','4fccc7ea879afa2336e964155ef52077ed9d5e0508e3886e783c34db68871c71'),16608014333:('nt','O2','86610103ebd586b4072f733a67124d859f17bb5812b222981344786877df8433'),16607864584:('nt','O0','4706c4a19a42bab6cf8ef636c6ce8644c526e60cf76e40a695475bc3a340d7f2')}
class OriginalNative81Cache:
 def __init__(self,opt,artifact=None):
  if artifact is None:
   ids=[aid for aid,(host,optimization,_) in PACKAGES.items() if host==os.name and optimization==opt];assert len(ids)==1;artifact=ids[0]
  host,optimization,sha=PACKAGES[artifact];assert optimization==opt
  ar=RetainedArchive(PIN);assert ar.manifest['actual_producer']==ar.manifest['actual_independent_reader']==PRODUCER and ar.manifest['actual_run']==48955601976
  name='original-http/'+str(artifact)+'.zip';body=ar.read(name);assert H(body)==sha
  self.z=zipfile.ZipFile(io.BytesIO(body));assert self.z.testzip() is None
  self.manifest=dict(files=ar.manifest['original_HTTP_members'][str(artifact)]);assert set(self.manifest['files'])=={v.filename for v in self.z.infolist() if not v.is_dir()}
  self.pin={**PIN,'original_artifact':artifact,'original_HTTP_member':name,'original_HTTP_sha256':sha,'original_native_host':host,'actual_source':PRODUCER,'original_run':48955601976};self.read_rows={}
  b=json.loads(self.read('BUILD.json'));assert b['actual_source']==PRODUCER and b['native_actor'] and b['optimization']==opt
 def read(self,name):
  row=self.manifest['files'][name];body=self.z.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256'] and row['nested_member']==name and row['original_HTTP_member']==self.pin['original_HTTP_member']
  self.read_rows[name]=dict(bytes=len(body),sha256=H(body),original_HTTP_member=self.pin['original_HTTP_member'],nested_member=name,decode='Read retained whole original HTTP ZIP; decompress exact member and verify CRC, SHA256.')
  return body
