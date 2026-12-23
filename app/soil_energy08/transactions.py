"""Private actual-process energy proposals; durable accept uses the existing publisher."""
from pathlib import Path
import json,zipfile
from . import original_project as model

class EnergyColumn:
 def __init__(self,bundle,case,forcing,output,*,origin=None,day=0):
  self.bundle,self.case,self.forcing,self.output=map(lambda p:Path(p).resolve(),(bundle,case,forcing,output))
  model.preflight(self.case);self.binding=model.identity(self.bundle,self.case,self.forcing)
  if type(day) is not int or day<0 or (origin is None)!=(day==0):raise ValueError('Origin/day mismatch')
  self.output.mkdir(exist_ok=False);self.day=day;self.origin=Path(origin).resolve() if origin else None
  self.origin_hash=model.H(self.origin.read_bytes()) if origin else None
  if origin:model.host.verify_checkpoint(self.origin,day,self.binding,self.output/'initial-origin')
  self.pending=None;self.attempt=0;self.failed=False
  meta=json.loads((self.bundle/'BUILD.json').read_text())
  self.publish=model.host.restart_publisher(self.output,bundle=self.bundle,identity=meta['parent_BUILD']['identity']['restart_publisher'])

 def check(self):
  if self.failed:raise ValueError('Publication failure requires disk recovery')
  if model.identity(self.bundle,self.case,self.forcing)!=self.binding:raise ValueError('Source, input or forcing identity changed')
  if self.origin and model.H(self.origin.read_bytes())!=self.origin_hash:raise ValueError('Accepted origin changed')

 def prepare(self):
  self.check()
  if self.pending is not None:raise ValueError('A proposal is outstanding')
  self.attempt+=1;trial=self.output/('trial-'+str(self.attempt))
  model.run(self.bundle,self.case,self.forcing,trial,self.day+1,restart=self.origin,restart_day=self.day)
  candidate=trial/f'accepted-column-1-day-{self.day+1}.zip'
  with zipfile.ZipFile(candidate) as z:receipt=json.loads(z.read('checkpoint.json'))['receipt']
  ready=trial/'ready';model.host.verify_checkpoint(candidate,self.day+1,self.binding,ready)
  # Physics qualification remains independent of this state/publication adapter.
  proposal=object();self.pending=(proposal,candidate,model.H(candidate.read_bytes()),ready,receipt)
  self.check();return proposal

 def verify(self,proposal):
  self.check()
  if self.pending is None or proposal is not self.pending[0]:raise ValueError('Foreign or consumed proposal')
  _,candidate,digest,ready,_=self.pending
  if model.H(candidate.read_bytes())!=digest:raise ValueError('Private proposal changed')
  with zipfile.ZipFile(candidate) as z:
   for name in model.host.CHECKPOINT_FILES:
    if (ready/name).read_bytes()!=z.read(name):raise ValueError('Prepared physical state changed')

 def discard(self,proposal):
  self.verify(proposal);self.pending=None

 def accept(self,proposal):
  self.verify(proposal);_,candidate,digest,ready,receipt=self.pending
  try:target=model.host.publish_checkpoint(self.output,ready,receipt,self.binding,self.publish)
  except Exception:self.failed=True;raise
  self.day+=1;self.origin=target;self.origin_hash=model.H(target.read_bytes());self.pending=None;return target
