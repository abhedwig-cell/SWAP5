"""Bounded read-only view of the explicit14 native crop continuation prefix.

The existing Fortran codec remains the complete semantic decoder. This reader
also checks all reachable biological owner fields against accepted public history
before a new native solve; remaining transaction payload is hash-bound in full.
"""
import hashlib,math,struct
H=lambda b:hashlib.sha256(b).hexdigest()

def read_biology(payload,meta,day,expected=None):
 if len(payload)<72 or len(payload)>1048576:raise ValueError('Bounded complete biology native required')
 pos=0
 def take(fmt):
  nonlocal pos
  size=struct.calcsize('<'+fmt)
  if pos+size>len(payload):raise ValueError('Truncated biological owner')
  v=struct.unpack_from('<'+fmt,payload,pos);pos+=size;return v[0]if len(v)==1 else list(v)
 def logical():
  value=take('i')
  if value not in (0,1):raise ValueError('Malformed native logical')
  return value==1
 def array():
  if not logical():raise ValueError('Missing reachable biological heap')
  n=take('i')
  if not 1<=n<=10000:raise ValueError('Invalid biological heap size')
  return take(str(n)+'d')if n>1 else[take('d')]
 magic,mid,mode,idx,active=take('5q');clock=take('d')
 if magic!=51414 or mid!=meta['project']['material_id']or mode!=meta['project']['mode']or not 1<=idx<=len(meta['project']['calendar'])or active not in (0,1)or clock!=day:raise ValueError('Joint biological native clock/identity/profile')
 r=dict(day=day,mode=mode,crop=idx,active=bool(active))
 if mode==2:
  count,dvs,tsum=take('q2d');r.update(events=count,dvs=dvs,tsum=tsum)
  if pos!=len(payload)or not 0<=count<=day:raise ValueError('Wrong TSUM native shape/history')
 else:
  lineage,revision,owner_clock=take('q q d')
  if lineage!=14000+idx or not 0<=revision<=day or not math.isfinite(owner_clock)or not 0<=owner_clock<=day:raise ValueError('Wrong committed crop provenance')
  if not logical()or not logical():raise ValueError('Invalid/unemerged biological owner')
  dvs=take('d')
  if not logical():raise ValueError('Missing living biological heap')
  root,stem,storage,exponential,dead_root,dead_stem,dead_leaf=take('7d')
  leaf=array();sla=array();age=array()
  if len(leaf)!=len(sla)or len(leaf)!=len(age):raise ValueError('Unaligned biological cohorts')
  if not logical():raise ValueError('Missing temperature/anthesis continuation')
  tsum=take('d');anthesis=logical();count=take('i');history=take('7d')
  if count!=min(revision,7):raise ValueError('Stale minimum-temperature history')
  compatibility=logical();carry=take('d')if compatibility else None
  # Explicit14 never enables shadow, lifecycle, dynamic root growth or grass.
  # Decode their complete inactive framing and both event receipts before the
  # imported capsule can be published. The Fortran decoder still owns full
  # transaction semantics; a hash repaired truncated tail cannot pass framing.
  def absent(label):
   if logical():raise ValueError('Unselected biological continuation: '+label)
  for label in ('potential shadow','shadow active','shadow biomass','shadow compatibility'):absent(label)
  absent('root growth carrier');carrier=take('2d');absent('root carrier valid')
  absent('dynamic root depth');depth=take('2d');absent('dynamic root profile');absent('dynamic root heap')
  if carrier!=[0.,0.]or depth!=[0.,0.]:raise ValueError('Unselected dynamic root continuation')
  receipt_present=logical();absent('lifecycle')
  if take('i')!=1:raise ValueError('Wrong lifecycle framing schema')
  absent('lifecycle valid')
  if take('2q')!=[0,0]:raise ValueError('Unselected lifecycle provenance')
  def event():
   valid=logical();source_lineage,source_revision=take('2q');t0,t1,actual,potential=take('4d');oxygen=logical();oxygen_integral=take('d');drought=logical();drought_integral=take('d');absent('node potential receipt');absent('node reduction receipt')
   if not all(math.isfinite(x)for x in(t0,t1,actual,potential,oxygen_integral,drought_integral)):raise ValueError('Nonfinite biological source receipt')
   if oxygen or drought or oxygen_integral!=0. or drought_integral!=0.:raise ValueError('Unselected oxygen/drought source receipt')
   if valid and(source_lineage<=0 or source_revision<=0 or t0!=owner_clock-1 or t1!=owner_clock or min(actual,potential)<0 or actual>potential+1e-12):raise ValueError('Stale or nonphysical accepted crop source receipt')
   return valid
  if event():raise ValueError('Unselected lifecycle event identity')
  for label in ('prepared','sown','germinated','emerged','harvested'):absent('lifecycle '+label)
  if take('2i')!=[0,0]or take('d')!=0. or take('i')!=0:raise ValueError('Unselected lifecycle state')
  absent('task2 lifecycle initialized')
  if event()!=receipt_present or receipt_present!=(revision>0):raise ValueError('Missing or inconsistent accepted crop source receipt')
  retained=take('2d')
  if pos!=len(payload):raise ValueError('Truncated or trailing complete biological continuation')
  vals=[dvs,tsum,root,stem,storage,exponential,dead_root,dead_stem,dead_leaf,*leaf,*sla,*age,*history,*retained]
  if not all(math.isfinite(x)for x in vals)or any(x<0 for x in [root,stem,storage,exponential,dead_root,dead_stem,dead_leaf,*leaf,*sla,*age,*retained]):raise ValueError('Nonphysical complete biological owner')
  if compatibility and(not math.isfinite(carry)or exponential<6):raise ValueError('Invalid saturated-LAI carryover')
  if dvs>=1 and not anthesis:raise ValueError('Missing accepted anthesis continuation')
  r.update(events=revision,dvs=dvs,tsum=tsum,root=root,stem=stem,storage=storage,cohorts=len(leaf),leaf_biomass=leaf,specific_leaf_area=sla,leaf_age=age,anthesis=anthesis,minimum_temperature_history=[float(count),*history],retained_dead_biomass=retained,owner_clock=owner_clock)
 if not math.isfinite(r['dvs'])or not 0<=r['dvs']<=2 or not math.isfinite(r['tsum'])or r['tsum']<0:raise ValueError('Invalid accepted development/temperature sum')
 if expected is not None:
  for name in ['day','mode','crop','active','events','dvs','tsum']+([]if mode==2 else['root','stem','storage','cohorts','leaf_biomass','specific_leaf_area','leaf_age','anthesis','minimum_temperature_history','retained_dead_biomass']):
   if r[name]!=expected[name]:raise ValueError('Biological native/output history mismatch: '+name)
 return dict(r,sha256=H(payload))
