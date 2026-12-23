 subroutine read_packet(unit,q)
  integer,intent(in)::unit
  type(soil_energy08_request_t),intent(out)::q
  integer::nn,j,b(2),d(5)
  real(real64)::ref,cw,cg
  read(unit,*)nn,ref,cw,cg
  allocate(q%material(nn),q%dz(nn),q%water0(nn),q%water1(nn),q%temperature0(nn),q%conductance(nn-1), &
   q%water_face(nn+1),q%gas_face(nn+1),q%water_in(nn),q%water_out(nn),q%gas_in(nn),q%gas_out(nn), &
   q%water_source_t(nn),q%gas_source_t(nn),q%water_source_available(nn),q%gas_source_available(nn))
  q%material%reference_temperature_c=ref;q%material%liquid_heat_capacity_j_cm3_k=cw;q%material%gas_heat_capacity_j_cm3_k=cg
  q%material%initialized=.true.
  read(unit,*)q%dz
  read(unit,*)(q%material(j)%theta_sat,j=1,nn)
  read(unit,*)(q%material(j)%solid_heat_capacity_j_cm3_k,j=1,nn)
  read(unit,*)q%water0;read(unit,*)q%water1;read(unit,*)q%temperature0
  read(unit,*)q%conductance
  read(unit,*)q%water_face;read(unit,*)q%gas_face
  read(unit,*)q%water_in;read(unit,*)q%water_out;read(unit,*)q%gas_in;read(unit,*)q%gas_out
  read(unit,*)q%water_source_t;read(unit,*)q%gas_source_t
  do j=1,nn
   read(unit,*)b;q%water_source_available(j)=b(1)==1;q%gas_source_available(j)=b(2)==1
  enddo
  read(unit,*)q%water_boundary_t;read(unit,*)q%gas_boundary_t
  read(unit,*)b;q%water_boundary_available=b==1
  read(unit,*)b;q%gas_boundary_available=b==1
  read(unit,*)q%heat_into;read(unit,*)q%contact;read(unit,*)q%contact_t
  read(unit,*)b;q%heat_available=b==1
  read(unit,*)b;q%contact_available=b==1
  read(unit,*)d;q%phase_change_active=d(1)==1;q%vapor_active=d(2)==1;q%snow_active=d(3)==1
  q%macro_active=d(4)==1;q%mechanical_active=d(5)==1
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

 function capture_soil(q)result(v)
  type(soil_energy08_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[int(q%status,int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%complete_for_soil_contract), &
   merge(1_int64,0_int64,q%full_swap_energy_complete),merge(1_int64,0_int64,q%top_temperature_constrained), &
   bits([q%top_reaction_energy,q%storage_change,q%external_energy,q%residual])]
  call append(v,q%temperature);call append(v,q%conductive_energy);call append(v,q%water_energy);call append(v,q%gas_energy)
  call append(v,q%cell_storage_change);call append(v,q%cell_external_energy);call append(v,q%cell_residual)
 end function

function capture_bare(q)result(v)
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

call append(v,r%dz)
call append(v,r%water0)
call append(v,r%water1)
call append(v,r%temperature0)
call append(v,r%conductance)
call append(v,r%water_face)
call append(v,r%gas_face)
call append(v,r%water_in)
call append(v,r%water_out)
call append(v,r%gas_in)
call append(v,r%gas_out)
call append(v,r%water_source_t)
call append(v,r%gas_source_t)
v=[v,bits([r%water_boundary_t,r%gas_boundary_t,r%heat_into,r%contact,r%contact_t])]
v=[v,merge(1_int64,0_int64,r%water_source_available)]
v=[v,merge(1_int64,0_int64,r%gas_source_available)]
v=[v,merge(1_int64,0_int64,r%water_boundary_available)]
v=[v,merge(1_int64,0_int64,r%gas_boundary_available)]
v=[v,merge(1_int64,0_int64,r%heat_available)]
v=[v,merge(1_int64,0_int64,r%contact_available)]
v=[v,merge(1_int64,0_int64,r%phase_change_active)]
v=[v,merge(1_int64,0_int64,r%vapor_active)]
v=[v,merge(1_int64,0_int64,r%snow_active)]
v=[v,merge(1_int64,0_int64,r%macro_active)]
v=[v,merge(1_int64,0_int64,r%mechanical_active)]
v=[v,bits([f%radiation,f%air_contact,f%air_temperature,f%soil_contact,f%rain,f%rain_temperature,f%evaporation,f%runoff])]
v=[v,bits([a%shortwave_j_m2,a%longwave_down_j_m2,a%duration_seconds,a%albedo,a%emissivity,a%sigma_j_m2_s_K4,a%air_contact_j_m2_K,a%air_temperature_c])]
v=[v,merge(1_int64,0_int64,f%forcing_available)]
v=[v,merge(1_int64,0_int64,f%rain_temperature_available)]
v=[v,merge(1_int64,0_int64,f%actual_water_fluxes)]
v=[v,merge(1_int64,0_int64,f%bare_massless_domain_declared)]
v=[v,merge(1_int64,0_int64,a%forcing_available)]
v=[v,merge(1_int64,0_int64,a%properties_available)]
v=[v,transfer(a%owner,[0_int64],16)]
end function
