"""Derive a separate internal-receiver owner, preserving every old source byte."""
import hashlib,json,pathlib,re
ROOT=pathlib.Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()

def generate():
 old=ROOT/'app/soil_energy48/owner.f90';target=ROOT/'app/soil_energy49/owner.f90'
 original=old.read_bytes();s=original.decode().replace('\r\n','\n');patches=[]
 mapping={'mod_phase_bare_owner48':'mod_phase_bare_owner49','mod_terminal_phase_surface48':'mod_terminal_liquid_soil49','phase_surface48_receiver_t':'phase_liquid_soil49_receiver_t','terminal_phase_surface48_result_t':'terminal_liquid_soil49_result_t','terminal_phase_surface48_observer_t':'terminal_liquid_soil49_observer_t','trial_terminal_phase_surface48':'trial_terminal_liquid_soil49','TPS48_OK':'TLS49_OK','TPS48_EXTERIOR_LIQUID':'TLS49_SOIL_TOP_LIQUID'}
 for word in set(re.findall(r'\b\w+\b',s)):
  if word.startswith(('phase_bare48','create_phase_bare48','seed_phase_bare48','validate_phase_bare48','trial_phase48','trial_bare48','O48_')):mapping[word]=word.replace('48','49')
 s=re.sub(r'\b\w+\b',lambda m:mapping.get(m[0],m[0]),s)
 def change(a,b):
  nonlocal s
  assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b);patches.append(dict(before=a,after=b))
 change('! One combined soil-plus-phase origin across an explicit exterior drain and bare skin.','! One combined soil-plus-phase origin across an internal liquid transfer and bare skin.')
 for i in range(1,8):change('=482'+str(i),'=492'+str(i))
 change(' type,public::phase_bare49_context_t',' type,public::phase_soil49_policy_t\n  logical::available=.false.\n  integer::kind=0\n  character(128)::owner=""\n end type\n type,public::phase_bare49_context_t')
 # Context owns immutable policy; the expected interval transfer is not material data.
 change('  type(phase_liquid_soil49_receiver_t)::receiver','  type(phase_soil49_policy_t)::receiver')
 change('  type(phase_liquid_soil49_receiver_t),intent(in)::receiver','  type(phase_soil49_policy_t),intent(in)::receiver')
 change('  if(.not.c%receiver%available.or.c%receiver%kind/=TLS49_SOIL_TOP_LIQUID)return','  if(.not.c%receiver%available.or.c%receiver%kind/=TLS49_SOIL_TOP_LIQUID.or.len_trim(c%receiver%owner)==0)return')
 change('  if(.not.receiver%available.or.receiver%kind/=TLS49_SOIL_TOP_LIQUID)return','  if(.not.receiver%available.or.receiver%kind/=TLS49_SOIL_TOP_LIQUID.or.len_trim(receiver%owner)==0)return')
 change('  if(s%phase_steps>s%steps.or.s%bare_steps>s%steps.or.s%steps-s%phase_steps/=s%bare_steps)return','  if(s%phase_steps>s%steps.or.s%bare_steps>s%steps.or.s%steps-s%phase_steps/=s%bare_steps)return\n  if(s%phase_steps>1)return')
 change('   if(.not.s%last_phase%produced.or.s%last_phase%status/=TLS49_OK)return','   if(.not.s%last_phase%produced.or.s%last_phase%status/=TLS49_OK)return\n   if(.not.s%last_phase%internal_receiver_validated.or..not.s%last_phase%empty_phase_after.or..not.s%bare_ready)return')
 change('  real(real128)::qe,qw,incoming,vapor,drain','  type(phase_liquid_soil49_receiver_t)::active_receiver\n  real(real128)::qe,qw,incoming,vapor')
 change('  if(r%water_face(1)/=0d0.or.r%gas_face(1)/=0d0.or.r%heat_into(1)/=0d0)return\n  call trial_terminal_liquid_soil49(r,c%properties,prior%phase,f,a,k,c%receiver,heat,observer)',
 '''  ! E08 boundary heat and availability are fixed two-element arrays.
  if(.not.ieee_is_finite(r%water_face(1)).or.r%water_face(1)<=0d0)return
  if(r%gas_face(1)/=0d0.or.r%heat_into(1)/=0d0.or.r%water_boundary_available(1))return
  if(r%water_face(1)>huge(1d0)/10d0)return
  active_receiver=phase_liquid_soil49_receiver_t(c%receiver%available,c%receiver%kind, &
   10d0*r%water_face(1),c%receiver%owner)
  call trial_terminal_liquid_soil49(r,c%properties,prior%phase,f,a,k,active_receiver,heat,observer)''')
 change('  ! zero skin mass ports; phase input/export enthalpies remain separate.','  ! zero skin mass ports. Top liquid/contact are internal and cancel once.')
 change('  drain=real(heat%phase%liquid_export,real128)*4180*real(heat%phase%liquid_export_t,real128)\n  qe=qe+(incoming-vapor-drain)/10000','  qe=qe+(incoming-vapor)/10000')
 change('   +real(f%snow,real128)+real(f%rain,real128)-real(heat%phase%vapor_export,real128)-real(heat%phase%liquid_export,real128)','   +real(f%snow,real128)+real(f%rain,real128)-real(heat%phase%vapor_export,real128)')
 target.parent.mkdir(exist_ok=True)
 if target.exists():assert target.read_bytes()==s.encode()
 else:target.write_text(s,encoding='utf-8',newline='\n')
 assert old.read_bytes()==original
 record=dict(schema='ENERGY49_OWNER_EXPLICIT_DERIVATION_V1',old_source=str(old.relative_to(ROOT)),old_sha256=H(original),new_source=str(target.relative_to(ROOT)),new_sha256=H(target.read_bytes()),token_mapping=mapping,anchored_patches=patches,old_source_unchanged=True,model_calls=0,qualified=False)
 (ROOT/'tests/nomacro_energy49/OWNER_DERIVATION_V1.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':generate()
