import json,pathlib,re
A=pathlib.Path(__file__).resolve().parent
rows=json.loads((A/'CASES_PROSPECTIVE_V1.json').read_text())+json.loads((A/'ADDITIONAL_PROSPECTIVE_LINEAR_CONTROLS_V1.json').read_text())
def lit(x):
 if isinstance(x,bool):return '.true.' if x else '.false.'
 if isinstance(x,list):return '['+','.join(map(lit,x))+']'
 if x=='NaN':return 'ieee_value(0d0,ieee_quiet_nan)'
 s=format(float(x),'.17g');return s.replace('e','d') if 'e' in s else s+'d0'
header='''program bare45_driver
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_bare_atmosphere_soil45
 use mod_bare_surface_energy15
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_soil_energy08
 use mod_soil_energy08_packet
 implicit none
 type(soil_energy08_request_t)::r,good
 type(bare_surface15_forcing_t)::f,gf,linear
 type(atmosphere39_forcing_t)::a,ga
 type(bare_atmosphere45_result_t)::out,plain,baseline,retry,empty
 type(bare_surface15_result_t)::old
 integer(int64),allocatable::before(:)
 integer::caseid=0,ordinal=0,u,first_case=1
 character(32)::selection
 call get_command_argument(1,selection)
 if(len_trim(selection)>0)read(selection,*)first_case
 open(newunit=u,file='PARENTS.txt',status='new',action='write')
'''
lines=[header]
def fixture(c):
 s=['r=soil_energy08_request_t()','f=bare_surface15_forcing_t()','a=atmosphere39_forcing_t()','allocate(r%material(3))','r%material%theta_sat=.45d0','r%material%solid_heat_capacity_j_cm3_k=1.5d0','r%material%liquid_heat_capacity_j_cm3_k=4.18d0','r%material%gas_heat_capacity_j_cm3_k=.001212d0','r%material%reference_temperature_c=0d0','r%material%initialized=.true.']
 fields={'dz':[1]*3,'water0':[.2]*3,'water1':c['theta1'],'temperature0':c['Tsoil_C'],'conductance':[.3,.4],'water_face':[c['water_top_cm'],0,0,0],'gas_face':[0]*4,'water_in':[0]*3,'water_out':[0]*3,'gas_in':c['gas_in_cm'],'gas_out':c['gas_out_cm'],'water_source_t':[0]*3,'gas_source_t':c['gas_source_C'],'water_source_available':[False]*3,'gas_source_available':c['gas_source_available'],'water_boundary_t':[0,0],'gas_boundary_t':[0,0],'water_boundary_available':[True]*2,'gas_boundary_available':[True]*2,'heat_into':[0,0],'heat_available':[True]*2,'contact':[0,.01],'contact_t':[0,10],'contact_available':[True]*2,'phase_change_active':c['phase'],'macro_active':c['macro']}
 s += [f'r%{k}={lit(v)}' for k,v in fields.items()]
 wf={'radiation':'legacy_radiation','air_contact':'legacy_air_contact','soil_contact':'soil_contact_J_cm2_K','rain':'rain_cm','rain_temperature':'rain_C','evaporation':'evaporation_cm','runoff':'runoff_cm','rain_temperature_available':'rain_temperature_available'}
 s += [f'f%{k}={lit(c[v])}' for k,v in wf.items()];s += ['f%forcing_available=.true.','f%actual_water_fluxes=.true.','f%bare_massless_domain_declared=.true.']
 af={'shortwave_j_m2':'shortwave_J_m2','longwave_down_j_m2':'LWdown_J_m2','duration_seconds':'duration_s','albedo':'albedo','emissivity':'emissivity','sigma_j_m2_s_K4':'sigma','air_contact_j_m2_K':'air_contact_J_m2_K','air_temperature_c':'Tair_C','forcing_available':'forcing','properties_available':'properties'}
 s += [f'a%{k}={lit(c[v])}' for k,v in af.items()];s.append("a%owner='LABELLED_CONTROL_NOT_HISTORICAL'" if c['owner'] else "a%owner=''")
 return s
lines+=fixture(rows[0]['input'])+['good=r;gf=f;ga=a','call trial_bare_atmosphere45(good,gf,ga,baseline)',"if(.not.baseline%produced)error stop 'BASE_REFUSED'"]
for row in rows:
 lines += [f'if(first_case<={row["id"]})then'];lines+=fixture(row['input']);lines += [f'caseid={row["id"]}','before=input_bits(r,f,a)','call trial_bare_atmosphere45(r,f,a,out,observe)',"if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'",'call trial_bare_atmosphere45(r,f,a,plain)',"if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'","if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'",'if(.not.out%produced)then','empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations',"if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'",'endif','call trial_bare_atmosphere45(good,gf,ga,retry)',"if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'",'if(a%emissivity==0d0.and.out%produced)then','linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c','call trial_bare_surface15(r,linear,old)',"if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'",'endif',"write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified",'call write_energy08_request(6,r)','if(out%produced)then',"write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2",'call write_energy08_result(6,out%bare%soil)','endif','endif']
lines+=['close(u)','contains', '''subroutine observe(x,q,w,p)
 real(real64),intent(in)::x
 type(soil_energy08_request_t),intent(in)::q
 type(bare_surface15_forcing_t),intent(in)::w
 type(bare_surface15_result_t),intent(in)::p
 type(soil_energy08_request_t)::actual
 ordinal=ordinal+1
 write(u,'(a,3(1x,i0),1x,l1,1x,es26.17e3)')'PARENT',caseid,ordinal,p%status,p%produced,x
 write(u,'(a,8(1x,es26.17e3),4(1x,l1))')'FORCING',w%radiation,w%air_contact,w%air_temperature,w%soil_contact,w%rain,w%rain_temperature,w%evaporation,w%runoff,w%forcing_available,w%rain_temperature_available,w%actual_water_fluxes,w%bare_massless_domain_declared
 call write_energy08_request(u,q)
 if(p%produced)then
 write(u,'(a,8(1x,es26.17e3))')'BARE',p%surface_temperature,p%air_energy,p%rain_energy,p%vapor_energy,p%runoff_energy,p%surface_mass_residual,p%surface_energy_residual,p%combined_energy_residual
 actual=q;actual%contact(1)=w%soil_contact;actual%contact_t(1)=p%surface_temperature;actual%contact_available(1)=.true.
 actual%water_boundary_t(1)=p%surface_temperature;actual%water_boundary_available(1)=.true.
 call write_energy08_request(u,actual);call write_energy08_result(u,p%soil)
 endif
end subroutine
function bits(x)result(v)
 real(real64),intent(in)::x(:)
 integer(int64),allocatable::v(:)
 v=transfer(x,[0_int64],size(x))
end function
subroutine append(v,x)
 integer(int64),allocatable,intent(inout)::v(:)
 real(real64),allocatable,intent(in)::x(:)
 if(allocated(x))then
 v=[v,1_int64,int(size(x),int64),bits(x)]
 else
 v=[v,0_int64]
 endif
end subroutine
''']
R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');old=(R/'tests/nomacro_energy42/driver.f90').read_text();capture=old[old.index(' function capture_soil'):old.index(' function capture_phase')];lines += [capture]
lines += ['''function capture_bare(q)result(v)
 type(bare_surface15_result_t),intent(in)::q
 integer(int64),allocatable::v(:)
 v=[int(q%status,int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%complete_for_bare_soil_contract),merge(1_int64,0_int64,q%full_swap_energy_complete),capture_soil(q%soil),bits([q%surface_temperature,q%air_energy,q%rain_energy,q%vapor_energy,q%runoff_energy,q%surface_mass_residual,q%surface_energy_residual,q%combined_energy_residual])]
end function
function capture(q)result(v)
 type(bare_atmosphere45_result_t),intent(in)::q
 integer(int64),allocatable::v(:)
 v=[int([q%status,q%parent_calls,q%last_parent_status,q%iterations],int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%whole_swap_energy_qualified),capture_bare(q%bare),bits([q%trial_skin_c,q%optical_used_j_m2,q%optical_actual_j_m2,q%optical_law_residual_j_m2,q%absorbed_shortwave_j_m2,q%absorbed_longwave_j_m2,q%outgoing_longwave_j_m2,q%sensible_air_j_m2,q%soil_stock_change_j_cm2,q%external_soil_j_cm2,q%skin_residual_j_cm2,q%combined_residual_j_cm2])]
end function
function input_bits(r,f,a)result(v)
 type(soil_energy08_request_t),intent(in)::r
 type(bare_surface15_forcing_t),intent(in)::f
 type(atmosphere39_forcing_t),intent(in)::a
 integer(int64),allocatable::v(:)
 v=[bits([r%material%theta_sat,r%material%solid_heat_capacity_j_cm3_k,r%material%liquid_heat_capacity_j_cm3_k,r%material%gas_heat_capacity_j_cm3_k,r%material%reference_temperature_c]),merge(1_int64,0_int64,r%material%initialized)]
''']
real_arrays=['dz','water0','water1','temperature0','conductance','water_face','gas_face','water_in','water_out','gas_in','gas_out','water_source_t','gas_source_t']
lines += [f'call append(v,r%{k})' for k in real_arrays]
lines += ['v=[v,bits([r%water_boundary_t,r%gas_boundary_t,r%heat_into,r%contact,r%contact_t])]']
for k in ['water_source_available','gas_source_available','water_boundary_available','gas_boundary_available','heat_available','contact_available','phase_change_active','vapor_active','snow_active','macro_active','mechanical_active']:
 lines.append(f'v=[v,merge(1_int64,0_int64,r%{k})]')
for obj,keys in [('f',['radiation','air_contact','air_temperature','soil_contact','rain','rain_temperature','evaporation','runoff']),('a',['shortwave_j_m2','longwave_down_j_m2','duration_seconds','albedo','emissivity','sigma_j_m2_s_K4','air_contact_j_m2_K','air_temperature_c'])]:
 lines.append('v=[v,bits(['+','.join(obj+'%'+k for k in keys)+'])]')
for obj,keys in [('f',['forcing_available','rain_temperature_available','actual_water_fluxes','bare_massless_domain_declared']),('a',['forcing_available','properties_available'])]:
 for k in keys:lines.append(f'v=[v,merge(1_int64,0_int64,{obj}%{k})]')
lines += ['v=[v,transfer(a%owner,[0_int64],16)]','end function','end program']
(A/'driver.f90').write_text('\n'.join(lines)+'\n');print({'generated':len(rows),'model_executions':0,'compiler_executions':0})
