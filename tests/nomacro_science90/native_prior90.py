"""Pure original87/89 native providers: source identities and failure roles literal."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science87.original_native87 import OriginalNative87
from tests.nomacro_science90.build_joint90 import BASE

def native_context(opt,platform):return 'native-'+platform+'-'+opt

def check_original_soil_descriptor90(publisher,current):
 """Host-match is an observation, while every original identity/role is fixed."""
 left,right=dict(publisher),dict(current);key='original_profile_matches_current_host'
 a,b=left.pop(key),right.pop(key);assert type(a) is type(b) is bool
 assert left==right,'Changed original87 artifact/source/hash or failure-role identity'
 return dict(publisher_host_match_observation=a,current_reader_host_match_observation=b,all_original_scientific_identity_and_failure_role_fields_exact=True)

class OriginalLeaf89:
 def __init__(self,context):
  pins=json.loads(git('show',BASE+':integration/nomacro-science89/CURRENT_CUSTODY_V1.json'));self.ar=RetainedArchive(pins['native89'])
  mf=self.ar.manifest;assert mf['actual_run']==49014027210 and mf['actual_producer']=='6369e06a4f7bfa30ff4786e5076d8a5a541ffbdd' and mf['selected_jobs_terminal_success']==4
  arts=json.loads(self.ar.read('audit/ORIGINAL_ARTIFACTS89.json'))['artifacts'];found=[]
  for a in arts:
   body=self.ar.read('original-http/'+str(a['id'])+'.zip');assert len(body)==a['size_in_bytes'] and 'sha256:'+H(body)==a['digest'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
   b=json.loads(z.read('BUILD.json'))
   if b['input_context']==context:found.append((a,z,b))
  assert len(found)==1;self.artifact,self.z,self.build=found[0];self.context=context
  assert self.build['actual_source']==mf['actual_producer'] and self.build['native_actor'] and self.build['all_three_objects_fresh_current_compiler']
  self.descriptor=dict(retained_native89=pins['native89'],original_artifact=self.artifact,original_model_source=mf['actual_producer'],input_context=context,role='Actual current-host leaf89 compiler flags recipe and immutable leaf request/result bytes, no compiler product ABI reuse')
 def read(self,name):return self.z.read(name)

def original_soil87(context,opt):
 bindings=json.loads(git('show',BASE+':tests/nomacro_science89/ROOT_PACKET_BINDINGS_V1.json'));identity=bindings['contexts'][context]['original_packet']['original87'];a=OriginalNative87(opt,identity['original_artifact']['id'])
 assert a.descriptor['original_artifact']==identity['original_artifact'] and a.descriptor['original_source']=='7c66ccd7c478dd05b52efdec02e3c267051b7370'
 assert a.descriptor['original_job_conclusion']=='failure' and a.descriptor['original_model_and_independent_read_steps']=='success'
 return a
