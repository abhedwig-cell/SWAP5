"""Exact successful72 native compiler bytes; no old owner execution/projection."""
import io,json,sys,zipfile
from tests.nomacro_science71.git_bytes import RetainedArchive,H
PIN=dict(data='d33ecd69c61b61a100ecc9c78915cb98e1232bc1',
 path='integration/nomacro-science72/RAW/SCIENCE72_ORIGINAL_NATIVE_HTTP_AND_FRESH_READ_V1.zip',
 sha256='b9e3d19f6bf19625b688554d5763c9988f9b7efcac340c026dcdf1a5cf6f9ea4')
ACTOR='3455cf1cc399eeb05ab0aa000a70c4b9a4212ca0'
ARTIFACTS={
 ('ubuntu-latest','O0'):(16559229759,'1f6e35ccd0b1331316ca5a2c64bfbd3b786b57a956e41a3f6a674cedcd65d72f'),
 ('ubuntu-latest','O2'):(16559858649,'1e476722b2257a74cc339d0804d6bddb5ccd60778e6ad3c401c4b52f3cc745c9'),
 ('windows-latest','O0'):(16561365384,'b9fb8298015ee43f8afeb55bb4b109750d6b3df49d99bf8a0555ce519793e4f2'),
 ('windows-latest','O2'):(16559928816,'e8b63888209853cb077a0f1e9982da2f2136ad7a9214561fa0fe1036e8222833')}
class NativeCompilerArchive73:
 def __init__(self,opt,artifact_id=None):
  host='windows-latest' if sys.platform=='win32' else 'ubuntu-latest'
  if artifact_id is None:artifact_id=ARTIFACTS[host,opt][0]
  (host,selected_opt),(expected_id,sha)=next((k,v) for k,v in ARTIFACTS.items() if v[0]==artifact_id)
  assert opt==selected_opt
  retained=RetainedArchive(PIN);body=retained.read('original-http/'+str(artifact_id)+'.zip');assert H(body)==sha
  self.original=zipfile.ZipFile(io.BytesIO(body));assert self.original.testzip() is None
  self.pin=dict(**PIN,original72_artifact=artifact_id,original72_artifact_sha256=sha,original72_scientific_actor=ACTOR,
   original72_host=host,original72_optimization=opt,original72_matrix_conclusion='success',
   original_Windows71_SIGSEGV_still_unresolved=True,original_Ubuntu72_one_ULP_pressure_finding_unchanged=True)
  self.manifest=dict(files={p:dict(member=p,bytes=i.file_size) for p in self.original.namelist() for i in [self.original.getinfo(p)] if not i.is_dir()});self.read_rows={}
  b=json.loads(self.read('BUILD.json'))
  assert b['actual_source']==ACTOR and b['optimization']==opt
  assert b['status']=='ACTUAL_ORIGINAL_PROFILE72_ROBIN_HOT_COLD_EXECUTED_INDEPENDENT_READ_PENDING'
  assert b['completed_variants']==['original'] and all(e['returncode']==0 for e in b['events'])
  r=json.loads(self.read('PRODUCER_INDEPENDENT_READ72.json'))
  assert r['status']=='ORIGINAL_PROFILE72_INDEPENDENT_LOCAL_EXTERIOR_NATIVE_READ_PASS'
  assert r['actual_producer']==ACTOR and r['positive_intervals']==2 and not r['whole_SWAP_energy_qualified']
 def read(self,name):
  value=self.original.read(name);row=self.manifest['files'][name];assert len(value)==row['bytes']
  self.read_rows[name]=dict(**row,sha256=H(value),original72_artifact=self.pin['original72_artifact'],original72_artifact_sha256=self.pin['original72_artifact_sha256'])
  return value
