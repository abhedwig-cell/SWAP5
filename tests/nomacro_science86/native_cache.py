"""Read exact same-host/optimization original85 compiler products from retained Git bytes."""
import io,json,os,zipfile
from tests.nomacro_science71.git_bytes import H,RetainedArchive
PIN=dict(data='8239a4c475412895edcdf8dde8a37a400a2633ae',path='integration/nomacro-science85/RAW/SCIENCE85_FOUR_ORIGINAL_NATIVE_HTTP_AND_FRESH_LOCAL_READ_V1.zip',sha256='c7da22acbfdd768a665834e5a619882497906b5d2cb0d7f466d22a841ed614c0')
PRODUCER='dfa4d14c64d96a7a7c286faa287fa10cc9b994dd'
RUN=48984498870

class OriginalNative85Cache:
 def __init__(self,opt,artifact=None):
  assert opt in ['O0','O2'];self.ar=RetainedArchive(PIN);mf=self.ar.manifest
  assert mf['actual_run']==RUN and mf['actual_producer']==mf['actual_independent_reader']==PRODUCER and mf['selected_jobs_terminal_success']==4
  run=json.loads(self.ar.read('audit/ORIGINAL_RUN85.json'));jobs=json.loads(self.ar.read('audit/ORIGINAL_JOBS85.json'));arts=json.loads(self.ar.read('audit/ORIGINAL_ARTIFACTS85.json'))
  assert run['id']==RUN and run['head_sha']==PRODUCER and run['conclusion']=='success'
  assert len(jobs['jobs'])==len(arts['artifacts'])==4 and all(j['head_sha']==PRODUCER and j['conclusion']=='success' for j in jobs['jobs'])
  name='SCIENCE85-'+('windows-latest' if os.name=='nt' else 'ubuntu-latest')+'-'+opt
  selected=[a for a in arts['artifacts'] if a['id']==artifact] if artifact is not None else [a for a in arts['artifacts'] if a['name']==name]
  assert len(selected)==1;original=selected[0];aid=original['id']
  assert original['workflow_run']['id']==RUN and original['workflow_run']['head_sha']==PRODUCER
  raw=self.ar.read('original-http/'+str(aid)+'.zip');assert len(raw)==original['size_in_bytes'] and 'sha256:'+H(raw)==original['digest']
  self.z=zipfile.ZipFile(io.BytesIO(raw));assert self.z.testzip() is None
  names=[v.filename for v in self.z.infolist() if not v.is_dir()];assert len(names)==len(set(names))
  self.manifest=dict(files=mf['original_HTTP_members'][str(aid)]);assert set(names)==set(self.manifest['files'])
  self.pin=PIN;self.read_rows={};self.descriptor=dict(retained_native85=PIN,original_artifact=original,original_HTTP_member='original-http/'+str(aid)+'.zip',original_HTTP_sha256=H(raw),original_producer=PRODUCER,original_run=RUN)
  b=json.loads(self.read('BUILD.json'));assert b['optimization']==opt and b['native_actor'] and b['actual_source']==PRODUCER
 def read(self,name):
  row=self.manifest['files'][name];body=self.z.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256'];self.read_rows[name]=row;return body
