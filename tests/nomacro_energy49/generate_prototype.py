"""Anchored new internal-receiver kernel; admitted E48 bytes stay literal."""
import hashlib,json,pathlib,re,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='7bb388648b9f44b33da4c938d23cc712e7bf02b8';OLD='src/process/mod_terminal_phase_surface48.f90';NEW='src/process/mod_terminal_liquid_soil49.f90';H=lambda b:hashlib.sha256(b).hexdigest()
def generate():
 original=subprocess.check_output(['git','cat-file','blob',BASE+':'+OLD],cwd=ROOT);assert original==subprocess.check_output(['git','cat-file','blob','HEAD:'+OLD],cwd=ROOT);s=original.decode();renames={};patches=[]
 pairs=[('mod_terminal_phase_surface48','mod_terminal_liquid_soil49'),('terminal_phase_surface48_result_t','terminal_liquid_soil49_result_t'),('phase_surface48_receiver_t','phase_liquid_soil49_receiver_t'),('terminal_phase_surface48_observer_t','terminal_liquid_soil49_observer_t'),('trial_terminal_phase_surface48','trial_terminal_liquid_soil49'),('atmosphere_heat48','atmosphere_heat49'),('valid_forcing48','valid_forcing49'),('external_receiver_validated','internal_receiver_validated'),('external_phase_energy_j_m2','phase_boundary_energy_j_m2'),('external_soil_energy_j_m2','soil_boundary_energy_j_m2')]
 pairs +=[(n,n.replace('TPS48_','TLS49_'))for n in sorted(set(re.findall(r'\bTPS48_\w+\b',s)))];pairs=[(a,b.replace('TLS49_EXTERIOR_LIQUID','TLS49_SOIL_TOP_LIQUID'))for a,b in pairs]
 for old,new in pairs:
  pattern=r'\b'+re.escape(old)+r'\b';s,count=re.subn(pattern,new,s);assert count>0;renames[old]=dict(new=new,occurrences=count)
 for i in range(1,9):s,count=re.subn(r'\b'+str(4800+i)+r'\b',str(4900+i),s);assert count==1
 def patch(old,new):
  nonlocal s
  assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new,1);patches.append(dict(old=old,new=new))
 patch('! New explicit exterior-drain interface; original E42/default remains literal.\n! Empty phase U=0 and unavailable bulk T; the heated drain/interface T is separate.\n! Explicit atmosphere boundary and two storage volumes. Original components remain literal.', '! New complete liquid-to-soil receiver; admitted E48 exterior/default stays literal.\n! Full predicted transfer is confirmed after the caloric root; donor T is actual heated liquid.\n! One combined soil-plus-phase exterior excludes this internal mass/heat transfer.')
 patch(' integer,parameter,public::TLS49_SOIL_TOP_LIQUID=1', ' integer,parameter,public::TLS49_SOIL_TOP_LIQUID=1,TLS49_TRANSFER=4909')
 patch('  integer::kind=0\n end type', "  integer::kind=0\n  real(real64)::expected_export_kg_m2=0\n  character(128)::owner=''\n end type")
 patch('  real(real128)::water_residual_kg_m2=0,phase_source_closure_j_m2=0', '  real(real128)::water_residual_kg_m2=0,phase_source_closure_j_m2=0\n  real(real128)::internal_mass_residual_kg_m2=0,internal_enthalpy_residual_j_m2=0\n  real(real64)::soil_liquid_receive_energy_j_m2=0,combined_exterior_energy_j_m2=0')
 patch('  real(real128)::water_residual,heat_span,temperature_span,mass_span', '  real(real128)::water_residual,heat_span,temperature_span,mass_span\n  real(real128)::predicted_export,transfer_mass,receive,transfer_heat,combined_exterior')
 patch('  if(.not.receiver%available.or.receiver%kind/=TLS49_SOIL_TOP_LIQUID)then', '  if(.not.receiver%available.or.receiver%kind/=TLS49_SOIL_TOP_LIQUID.or.len_trim(receiver%owner)==0)then')
 patch('  if(r%water_face(1)/=0d0)return ! Drain is exterior, never silently a soil donor.', '''  if(.not.ieee_is_finite(receiver%expected_export_kg_m2).or.receiver%expected_export_kg_m2<=0d0)return
  if(.not.ieee_is_finite(r%water_face(1)).or.r%water_face(1)<=0d0)return
  if(r%water_boundary_available(1))return ! Donor T is owned here, not by an independent receiver.
  if(.not.allocated(r%gas_face))return
  if(size(r%gas_face)/=size(r%water_face))return
  if(r%gas_face(1)/=0d0.or.r%heat_into(1)/=0d0)return
  if(any(.not.ieee_is_finite([prior%water%liquid,prior%water%ice,open_forcing%snow, &
   open_forcing%rain,open_forcing%sublimation])).or.open_forcing%retention/=0d0)return
  predicted_export=real(prior%water%liquid,real128)+real(prior%water%ice,real128) &
   +real(open_forcing%snow,real128)+real(open_forcing%rain,real128)-real(open_forcing%sublimation,real128)
  if(predicted_export<=0.or.abs(predicted_export-real(receiver%expected_export_kg_m2,real128))>1.e-12_real128.or. &
   abs(10*real(r%water_face(1),real128)-predicted_export)>1.e-12_real128)then
   out%status=TLS49_TRANSFER;return
  endif''')
 patch('  ! Fresh full inventories and real exterior amounts, not parent residual sums.', '''  if(best_phase%candidate%temperature_available.or.best_phase%candidate%water%liquid/=0d0.or. &
   best_phase%candidate%water%ice/=0d0.or.best_phase%candidate%water%temperature/=0d0)then
   out%status=TLS49_TRANSFER;return
  endif
  transfer_mass=10*real(r%water_face(1),real128)-real(best_phase%liquid_export,real128)
  if(.not.ieee_is_finite(transfer_mass).or.abs(transfer_mass)>1.e-12_real128)then
   out%status=TLS49_TRANSFER;return
  endif
  ! Fresh full inventories and actual exterior amounts, not parent residual sums.''')
 patch('boundary(r%water_face,cw,r%water_boundary_t)+boundary(r%gas_face,cg,r%gas_boundary_t)', 'bottom_water49()+boundary(r%gas_face,cg,r%gas_boundary_t)')
 patch('  exterior=SCALE*exterior;whole=soil_change+phase_change-exterior-phase_exterior', '''  exterior=SCALE*exterior
  receive=SCALE*cw*real(r%water_face(1),real128)*(real(best_phase%liquid_export_t,real128)-ref)
  transfer_heat=receive-drain
  out%status=TLS49_TRANSFER
  if(.not.ieee_is_finite(transfer_heat).or.abs(transfer_heat)>LIMIT)return
  combined_exterior=exterior+atmos_actual+incoming-vapor
  whole=soil_change+phase_change-combined_exterior''')
 patch('   -10*(real(r%water_face(1),real128)-real(r%water_face(n+1),real128) &', '   -10*(-real(r%water_face(n+1),real128) &')
 patch('   +real(best_phase%vapor_export,real128)+real(best_phase%liquid_export,real128)', '   +real(best_phase%vapor_export,real128)')
 patch('soil_change,phase_change,exterior,whole,best_contact,best_law,best_rounding,atmos_actual,atmos_terms,incoming,vapor,drain,phase_exterior', 'soil_change,phase_change,exterior,whole,best_contact,best_law,best_rounding,atmos_actual,atmos_terms,incoming,vapor,drain,phase_exterior,receive,exterior+receive,combined_exterior')
 patch('  out%soil_boundary_energy_j_m2=real(exterior,real64);out%external_phase_heat_j_m2=real(atmos_actual,real64)', '  out%soil_boundary_energy_j_m2=real(exterior+receive,real64);out%external_phase_heat_j_m2=real(atmos_actual,real64)')
 patch('  out%water_residual_kg_m2=water_residual', '''  out%water_residual_kg_m2=water_residual
  out%internal_mass_residual_kg_m2=transfer_mass;out%internal_enthalpy_residual_j_m2=transfer_heat
  out%soil_liquid_receive_energy_j_m2=real(receive,real64)
  out%combined_exterior_energy_j_m2=real(combined_exterior,real64)''')
 patch('   work%contact_t(1)=phase%heated%temperature;out%soil_calls=out%soil_calls+1', '''   if(phase%candidate%water%liquid/=0d0.or.phase%candidate%water%ice/=0d0)then
    ! Stage4 is an actual available phase parent outside the complete-drain
    ! receiver branch. No soil call or fictional liquid donor is made.
    if(present(observer))call observer(4,work,soil,properties,prior,active_forcing,initial,phase)
    direction=-1;status=TLS49_OK;return
   endif
   if(phase%liquid_export<=0d0.or..not.phase%export_available)then
    status=TLS49_TRANSFER;return
   endif
   work%water_boundary_t(1)=phase%liquid_export_t;work%water_boundary_available(1)=.true.
   work%contact_t(1)=phase%heated%temperature;out%soil_calls=out%soil_calls+1''')
 patch('  function boundary(volume,cp,donor)result(value)', '''  function bottom_water49()result(value)
   real(real128)::value,bottom
   bottom=real(best_soil%temperature(n),real128)
   if(r%water_face(n+1)<0d0)bottom=real(r%water_boundary_t(2),real128)
   value=-cw*real(r%water_face(n+1),real128)*(bottom-ref)
  end function
  function boundary(volume,cp,donor)result(value)''')
 target=ROOT/NEW;assert not target.exists();target.write_text(s,encoding='utf-8',newline='\n');record=dict(schema='SWAP5_ENERGY49_ANCHORED_NEW_INTERNAL_RECEIVER_KERNEL_V1',original_source=BASE,original_path=OLD,original_sha256=H(original),new_path=NEW,new_sha256=H(s.encode()),namespace_changes=renames,status_literal_changes={str(4800+i):4900+i for i in range(1,9)},anchored_changes=patches,old_source_unchanged=subprocess.check_output(['git','cat-file','blob','HEAD:'+OLD],cwd=ROOT)==original,compiler_executions=0,model_executions=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(ROOT/'tests/nomacro_energy49/COPIED_KERNEL_SCOPE_V1.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n');print({'new_kernel_lines':len(s.splitlines()),'anchored_changes':len(patches),'original_unchanged':record['old_source_unchanged']})
if __name__=='__main__':generate()
