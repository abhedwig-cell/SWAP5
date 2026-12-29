"""Exact prospective delta from the closed E28 runtime; no old body edits."""
import hashlib,re
H=lambda b:hashlib.sha256(b).hexdigest()
def transform(body,edits):
 text=body.decode('cp1252').replace('\r\n','\n');original=text;changes=[]
 for old,new,count in edits:
  assert text.count(old)==count,(old,text.count(old),count)
  text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
 inverse=text
 for q in reversed(changes):
  assert inverse.count(q['new'])==q['count'],q['old']
  inverse=inverse.replace(q['new'],q['old'])
 assert inverse==original
 result=text.encode('cp1252')
 return result,dict(original_sha256=H(body),generated_sha256=H(result),changes=changes,complete_inverse=True)

def runtime(body):
 # First rename the complete separately selected owner, never the old schema.
 text=re.sub(r'(?<!\d)28','29',body.decode('cp1252').replace('\r\n','\n'))
 edits=[
 ('! Explicit manufactured G=0 original-daily Snow / warm E08 soil application.',
  '! Explicit manufactured signed-contact original-daily Snow / warm E08 soil application.',1),
 ('public::seed29,snow29,step29,finish29,native29,precheck_native29,pending_native_probe29',
  'public::seed29,snow29,step29,finish29,native29,precheck_native29,pending_native_probe29,contact29',1),
 ('real(real64),allocatable,save::heats(:),snow_donor(:),rain_donor(:)',
  'real(real64),allocatable,save::heats(:),snow_donor(:),rain_donor(:),contact_rate(:)',1),
 ('real(real128),save::elapsed=0,soil_in=0,top_water=0,soil_start=0',
  'real(real128),save::elapsed=0,soil_in=0,top_water=0,soil_start=0,contact_sum=0',1),
 ("if(ios/=0.or.g/=0d0)error stop 'E29 only insulated contact qualified prospectively'",
  "if(ios/=0.or.g/=0d0)error stop 'E29 reserved header must be zero; contact is explicit per day'",1),
 ('allocate(heats(n),snow_donor(n),rain_donor(n),heat_known(n),snow_known(n),rain_known(n))',
  'allocate(heats(n),snow_donor(n),rain_donor(n),heat_known(n),snow_known(n),rain_known(n),contact_rate(n))',1),
 ('day,heats(j),snow_donor(j),rain_donor(j),hk,sk,rk',
  'day,heats(j),snow_donor(j),rain_donor(j),hk,sk,rk,contact_rate(j)',1),
 ("if(min(hk,sk,rk)<0.or.max(hk,sk,rk)>1)error stop 'E29 availability flags'",
  "if(min(hk,sk,rk)<0.or.max(hk,sk,rk)>1)error stop 'E29 availability flags'\n  if(.not.ieee_is_finite(contact_rate(j)).or.contact_rate(j)<0d0)error stop 'E29 contact rate'",1),
 ("caloric%conduction_owner='E29-explicit-insulated-contact-G0'",
  "caloric%conduction_owner='E29-owned-signed-contact-into-soil-opposite-to-Snow'",1),
 ('pending=.true.;elapsed=0;soil_in=0;top_water=0;steps=0;expected_clock=accepted%clock',
  'pending=.true.;elapsed=0;soil_in=0;top_water=0;steps=0;contact_sum=0;expected_clock=accepted%clock',1),
 (' subroutine step29(r,result,clock,dt,status)',
  " real(real64) function contact29(dt) result(g)\n  real(real64),intent(in)::dt\n  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0)error stop 'E29 contact outside valid pending trial'\n  g=contact_rate(accepted%days+1)*dt\n end function\n\n subroutine step29(r,result,clock,dt,status)",1),
 ('real(real128)::u0,u1,q,cw,cg,t,water',
  'real(real128)::u0,u1,q,cw,cg,t,water,contact',1),
 ('if(any(r%heat_into/=0d0).or.any(r%contact/=0d0).or.r%water_boundary_t(1)/=0d0)return',
  'if(any(r%heat_into/=0d0).or.r%contact(1)/=contact29(dt).or.r%contact(2)/=0d0.or. &\n   r%contact_t(1)/=0d0.or.r%water_boundary_t(1)/=0d0)return',1),
 ('if(.not.ieee_is_finite(q).or.abs((u1-u0)-q)>real(E08_ENERGY_LIMIT,real128))return',
  'contact=-real(r%contact(1),real128)*real(result%temperature(1),real128)\n  if(.not.ieee_is_finite(q).or..not.ieee_is_finite(contact))return\n  if(abs((u1-u0)-q-contact)>real(E08_ENERGY_LIMIT,real128))return',1),
 ('elapsed=elapsed+real(dt,real128);soil_in=soil_in+q;top_water=top_water+water;steps=steps+1',
  'elapsed=elapsed+real(dt,real128);soil_in=soil_in+q;top_water=top_water+water;steps=steps+1\n  contact_sum=contact_sum+contact',1),
 ('caloric_candidate=caloric',
  'caloric_candidate=caloric\n  caloric_candidate%conduction_j_m2=[0d0,real(10000*contact_sum,real64)]',1),
 ]
 result,proof=transform(text.encode('cp1252'),edits)
 proof.update(original_E28_runtime_sha256=H(body),explicit_complete_owner_rename='28 to 29 before checked isolated contact edits',old_runtime_changed=False)
 return result,proof

def temperature(body):
 # E28 emitted source already owns the actual water/soil request and writer.
 text=body.replace(b'mod_original_snow_energy28',b'mod_original_snow_energy29').replace(b'step28',b'step29').replace(b'ENERGY28_',b'ENERGY29_')
 return transform(text,[
 ('only:step29','only:step29,contact29',1),
 ('r%contact=0d0;r%contact_t=[0d0,tebot]',
  'r%contact=[contact29(dt),0d0];r%contact_t=[0d0,tebot]',1)])

def owner(body):
 text=body.replace(b'mod_original_snow_energy28',b'mod_original_snow_energy29')
 for name in ('snow','finish','pending_native_probe','seed','native','precheck_native'):
  text=text.replace((name+'28').encode(),(name+'29').encode())
 return text.replace(b'S5EW2801',b'S5EW2901')
