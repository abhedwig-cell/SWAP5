"""Conservative primary phase mass; no V1 source/proof/threshold is edited."""
import hashlib,json,pathlib,re,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];V1='cb935e627c454385df1ac956d428767007826646';T=ROOT/'tests/nomacro_energy50';A=ROOT/'app/soil_energy50';records=[]
blob=lambda p:subprocess.check_output(['git','cat-file','blob',V1+':'+p],cwd=ROOT)
def namespace(text):
 def word(m):
  w=m[0]
  if w=='phase_storage50_boundary_t':return w # Literal unchanged component API.
  if w=='mod_phase_storage_owner50':return'mod_phase_storage50_v2_owner'
  if 'phase_storage50'in w:return w.replace('phase_storage50','phase_storage50_v2')
  if w=='trial_storage50':return'trial_storage50_v2'
  if w.startswith('O50_'):return w.replace('O50_','O50V2_',1)
  if w.startswith('C50_'):return w.replace('C50_','C50V2_',1)
  return w
 return re.sub(r'\b[A-Za-z_]\w*\b',word,text)
for path,target in [('app/soil_energy50/owner.f90','app/soil_energy50/owner_v2.f90'),('app/soil_energy50/codec.f90','app/soil_energy50/codec_v2.f90'),('tests/nomacro_energy50/owner_driver.f90','tests/nomacro_energy50/owner_driver_v2.f90')]:
 b=blob(path);s=namespace(b.decode());changes=[]
 def change(old,new):
  global s
  assert old in s,old;changes.append(dict(old=old,new=new,count=s.count(old)));s=s.replace(old,new)
 if path.endswith('/owner.f90'):
  change('  real(real128)::energy_origin=0,energy_exterior=0,water_origin=0,water_exterior=0','  real(real128)::energy_origin=0,energy_exterior=0,water_origin=0,water_exterior=0\n  real(real128)::phase_mass_kg_m2=0 ! Primary conserved inventory, not a balance residual.')
  change('+real(s%phase%water%ice,real128)*(-333580+real(c%properties%ice_cp,real128)*', '+(s%phase_mass_kg_m2-real(s%phase%water%liquid,real128))*(-333580+real(c%properties%ice_cp,real128)*')
  change('   +real(s%phase%water%liquid,real128)+real(s%phase%water%ice,real128)','   +s%phase_mass_kg_m2')
  change('  if(.not.phase_valid(c%properties,s%phase))return','''  if(.not.phase_valid(c%properties,s%phase))return
  if(.not.ieee_is_finite(s%phase_mass_kg_m2))return
  if(s%phase_mass_kg_m2<=real(s%phase%water%liquid,real128))return
  if(s%phase_mass_kg_m2-real(s%phase%water%liquid,real128)>real(huge(1d0),real128))return
  ! Only a representation consistency envelope. The whole physical mass
  ! gate below remains 1e-12 and uses the primary inventory itself.
  if(abs(s%phase_mass_kg_m2-real(s%phase%water%liquid,real128)-real(s%phase%water%ice,real128)) &
   >64*real(epsilon(1d0),real128)*max(1._real128,s%phase_mass_kg_m2))return''')
  change('  candidate%water=soil_seed%water;candidate%temperature=soil_seed%temperature;candidate%phase=phase','  candidate%water=soil_seed%water;candidate%temperature=soil_seed%temperature;candidate%phase=phase\n  candidate%phase_mass_kg_m2=real(phase%water%liquid,real128)+real(phase%water%ice,real128)')
  change('  type(phase_storage50_boundary_t)::active_receiver','  type(phase_storage50_boundary_t)::active_receiver\n  type(open_water33_state_t)::caloric_prior')
  change('  call trial_persistent_phase_soil50(r,c%properties,prior%phase,f,a,k,active_receiver,heat,observer)','''  ! Evaluate the unchanged binary64 caloric graph using a fresh rounding of
  ! the conserved primary ice inventory, not accumulated old proxy roundoff.
  caloric_prior=prior%phase
  caloric_prior%water%ice=real(prior%phase_mass_kg_m2-real(prior%phase%water%liquid,real128),real64)
  call trial_persistent_phase_soil50(r,c%properties,caloric_prior,f,a,k,active_receiver,heat,observer)''')
  change('  candidate%phase=heat%phase%candidate;candidate%clock=clock+dt;candidate%steps=prior%steps+1','''  candidate%phase=heat%phase%candidate;candidate%clock=clock+dt;candidate%steps=prior%steps+1
  ! Advance the conservative variable only with actual owned transfers.
  ! No measured energy/water residual is read, inserted or compensated.
  candidate%phase_mass_kg_m2=prior%phase_mass_kg_m2+real(f%snow,real128)+real(f%rain,real128) &
   -real(heat%phase%vapor_export,real128)-real(heat%phase%liquid_export,real128)
  out%status=O50V2_MODE
  if(candidate%phase_mass_kg_m2<=real(candidate%phase%water%liquid,real128))return
  if(real(candidate%phase%water%liquid,real128)-real(f%retention,real128)* &
   (candidate%phase_mass_kg_m2-real(candidate%phase%water%liquid,real128))>1.e-12_real128)return''')
  change('! One combined soil-plus-retained-phase origin across repeated positive-ice intervals.','! V2 conservative primary phase mass and its full physical enthalpy inventory.')
 elif path.endswith('/codec.f90'):
  change('S5PS5001','S5PS5002')
  change("words=[transfer('S5PS5002',0_int64),1_int64,int(n,int64)]","words=[transfer('S5PS5002',0_int64),2_int64,int(n,int64)]")
  change('version/=1','version/=2')
  change('  call put_q48(words,s%water_origin);call put_q48(words,s%water_exterior)','  call put_q48(words,s%water_origin);call put_q48(words,s%water_exterior)\n  call put_q48(words,s%phase_mass_kg_m2)')
  change('  candidate%water_origin=get_q48(r);candidate%water_exterior=get_q48(r)','  candidate%water_origin=get_q48(r);candidate%water_exterior=get_q48(r)\n  candidate%phase_mass_kg_m2=get_q48(r)')
 else:
  change('persistent_phase50_owner_driver','persistent_phase50_v2_owner_driver')
  change('OWNER50_CALL','OWNER50V2_CALL')
  change('PERSISTENT50_LOCAL_COMPOSITION_PASS_BOUNDED_NOT_GLOBAL','PERSISTENT50V2_PRIMARY_MASS_LOCAL_COMPOSITION_PASS_BOUNDED_NOT_GLOBAL')
  change('PERSISTENT50_FRESH_FINAL_CODEC_ONLY_PASS','PERSISTENT50V2_FRESH_FINAL_CODEC_ONLY_PASS')
  change('do j=1,19','do j=1,20');change('case(2);mutant(2)=2','case(2);mutant(2)=1')
  change('case(19);mutant(55)=0','case(19);mutant(57)=0\n   case(20);mutant(43:44)=transfer(0._real128,[0_int64],2)')
  change("   if(bad%candidate%ready.or.allocated(bad%candidate%water).or.allocated(bad%candidate%temperature))error stop 'REFUSAL_PARTIAL_OWNER'","   if(bad%candidate%ready.or.allocated(bad%candidate%water).or.allocated(bad%candidate%temperature).or. &\n    bad%candidate%phase_mass_kg_m2/=0)error stop 'REFUSAL_PARTIAL_OWNER'")
 (ROOT/target).write_text(s);records.append(dict(original_path=path,original_sha256=hashlib.sha256(b).hexdigest(),result_path=target,result_sha256=hashlib.sha256(s.encode()).hexdigest(),ordered_changes_after_identifier_namespace=changes))
pin=dict(schema='SWAP5_ENERGY50_V2_CONSERVATIVE_PRIMARY_MASS_DERIVATION_V1',literal_V1=V1,source_before_derivation=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),derivations=records,primary_mass_advanced_by_actual_fluxes_only=True,full_energy_stock_includes_primary_ice=True,old_component_and_phase_cache_code_literal=True,owner_magic='S5PS5002',owner_version=2,phase_cache_magic='S5PC5001',compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False)
(T/'PRIMARY_V2_DERIVATION_V1.json').write_text(json.dumps(pin,indent=2)+chr(10));print('separate primary mass V2 owner/codec/caller derived; no model executed')
