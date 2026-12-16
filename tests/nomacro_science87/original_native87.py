"""Exact original87 HTTP bytes with original final-inventory failures preserved."""
import io,json,os,zipfile
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
SOURCE='7c66ccd7c478dd05b52efdec02e3c267051b7370';RUN=48998246720
PIN=dict(data='798b51861010ede9ae25d8bab95299cccdbfdac0',path='integration/nomacro-science87/RAW/SCIENCE87_ORIGINAL_FOUR_NATIVE_HTTP_WITH_FINAL_CONTROL_INVENTORY_FAILURE_V1.zip',sha256='4feb63fe989c8a243bac64eb59707b7f189eebe70ecd3d23c42ed527e0697061')

class OriginalNative87:
 def __init__(self,opt,artifact=None):
  assert opt in ['O0','O2'];self.ar=RetainedArchive(PIN);mf=self.ar.manifest
  assert mf['actual_run']==RUN and mf['actual_producer']==SOURCE and mf['original_run_conclusion']=='failure'
  assert mf['original_selected_jobs_terminal_success']==0 and mf['original_selected_jobs_terminal_failure']==4
  assert mf['original_model_steps_terminal_success']==mf['original_independent_full_energy_read_steps_terminal_success']==4 and mf['original_control_inventory_steps_terminal_failure']==4
  run=json.loads(self.ar.read('audit/ORIGINAL_RUN87.json'));jobs=json.loads(self.ar.read('audit/ORIGINAL_JOBS87.json'));arts=json.loads(self.ar.read('audit/ORIGINAL_ARTIFACTS87.json'))
  assert run['head_sha']==SOURCE and run['id']==RUN and run['conclusion']=='failure' and len(jobs['jobs'])==len(arts['artifacts'])==4
  assert all(j['head_sha']==SOURCE and j['run_id']==RUN and j['conclusion']=='failure' for j in jobs['jobs'])
  for j in jobs['jobs']:
   steps={s['name']:s for s in j['steps']};assert steps['Actual root dynamic-surface hot and chained-cold full energy']['conclusion']==steps['Independent every-cell phase surface and fixed-origin complete energy']['conclusion']=='success'
   assert steps['Thirty six physical recovery and cold corruptions without models']['conclusion']=='failure'
  name='SCIENCE87-'+('windows-latest' if os.name=='nt' else 'ubuntu-latest')+'-'+opt
  selected=[a for a in arts['artifacts'] if a['id']==artifact] if artifact is not None else [a for a in arts['artifacts'] if a['name']==name];assert len(selected)==1;original=selected[0]
  assert original['workflow_run']['id']==RUN and original['workflow_run']['head_sha']==SOURCE and original['name'].endswith('-'+opt)
  raw=self.ar.read('original-http/'+str(original['id'])+'.zip');assert len(raw)==original['size_in_bytes'] and 'sha256:'+H(raw)==original['digest']
  self.z=zipfile.ZipFile(io.BytesIO(raw));assert self.z.testzip() is None
  self.members=mf['original_HTTP_members'][str(original['id'])];names=[v.filename for v in self.z.infolist() if not v.is_dir()];assert len(names)==len(set(names))==151 and set(names)==set(self.members)
  self.descriptor=dict(retained_original_native87=PIN,original_artifact=original,original_source=SOURCE,original_run=RUN,original_job_conclusion='failure',original_model_and_independent_read_steps='success',original_final_control_inventory_step='failure',original_profile_matches_current_host=original['name']==name)
  b=json.loads(self.read('BUILD.json'));assert b['native_actor'] and b['actual_source']==SOURCE and b['optimization']==opt
  a=json.loads(self.read('PRODUCER_INDEPENDENT_READ87.json'));before=json.loads(self.read('PRODUCER_READER_CONTROLS87-BASELINE.json'));after=json.loads(self.read('PRODUCER_READER_CONTROLS87-AFTER.json'));assert a==before==after
 def read(self,name):
  body=self.z.read(name);row=self.members[name];assert len(body)==row['bytes'] and H(body)==row['sha256'];return body
