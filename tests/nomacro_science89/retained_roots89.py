"""Pure immutable87 root/phase packets; never execute an old source owner."""
import json
from tests.nomacro_science71.git_bytes import H,RetainedArchive
from tests.nomacro_science75.read_cold75 import parse,binary64
from tests.nomacro_science87.original_native87 import OriginalNative87
from tests.nomacro_science87.read_persistent87 import native,physical

class RetainedRoots89:
 def __init__(self,context,bindings):
  self.context=context;self.binding=bindings['contexts'][context];packet=self.binding['original_packet'];self.logs={}
  if context.startswith('local-'):
   self.ar=RetainedArchive(packet['retained_local87']);self.prefix=context+'/';self.original_source='224a1cb41eb62609701825f3498cd1a81f850871'
  else:
   identity=packet['original87'];aid=identity['original_artifact']['id'];self.ar=OriginalNative87(self.binding['optimization'],aid);self.prefix='';self.original_source='7c66ccd7c478dd05b52efdec02e3c267051b7370'
   # The stored host-match flag describes the original input materializer host;
   # it is not rewritten or treated as an immutable scientific source identity.
   assert self.ar.descriptor['original_artifact']==identity['original_artifact'] and self.ar.descriptor['original_source']==identity['original_source']==self.original_source
   assert self.ar.descriptor['original_job_conclusion']=='failure' and self.ar.descriptor['original_model_and_independent_read_steps']=='success'
  b=json.loads(self.ar.read(self.prefix+'BUILD.json'));assert b['actual_source']==self.original_source==self.binding['original_source'] and b['optimization']==self.binding['optimization']
 def case(self,index):
  binding=self.binding['rows'][index];locator=binding['original_packet_and_state'];scenario=binding['scenario'];step=binding['step']
  name=locator['logical_stdout_member'];raw=self.ar.read(name);assert H(raw)==locator['stdout_sha256']
  if name not in self.logs:self.logs[name]=parse(raw.decode())
  row=self.logs[name][step];before=self.ar.read(locator['before_member']);after=self.ar.read(locator['accepted_member']);assert H(before)==locator['before_sha256'] and H(after)==locator['accepted_sha256']
  bw,bi,bp,bs,bc,bv=native(before);aw,ai,ap,as_,ac,av=native(after)
  root=binary64(row['ACTUAL_ROOT_SINK_MASS']);temp=binary64(row['T1']);out=binary64(row['CALORIC_SOURCE_OUT'])
  assert row['SCENARIO']==[scenario] and row['n']==2 and row['generation']==step-1 and row['STATUS'][:4]==['0','1','0','0']
  assert bi==ai and bc[3]==step-1 and ac[3]==step
  assert temp==binary64(row['CALORIC_T1'])==[av(25+9*j) for j in range(2)]
  assert root==out[0::3] and out[1::3]==[0,0] and all(v>0 for v in root)
  assert [float(v).hex() for v in root]==binding['root_mass_kg_m2_hex'] and [float(v).hex() for v in temp]==binding['actual_root_donor_temperature_C_hex']
  return dict(binding=binding,row=row,before=before,after=after,bw=bw,bi=bi,bp=bp,bs=bs,bc=bc,bv=bv,aw=aw,ai=ai,ap=ap,as_=as_,ac=ac,av=av,root=root,temp=temp)
