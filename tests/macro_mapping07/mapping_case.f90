program mapping_case
 use,intrinsic::iso_fortran_env,only:int64,real64,output_unit
 use mod_fmr_macropore_v5_input_mapping
 use mod_fmr_macropore_v5_forcing_mapping
 implicit none
 type(mapped_v5_water_input_t)::m
 type(mapped_v5_first_forcing_t)::f
 character(1024)::material,crop,weather,rain(2),output,mode
 integer::s,u
 integer(int64)::expected_id
 logical::integrity
 character(40)::id_word
 real(real64)::inventory
 integer::i
 call get_command_argument(1,mode);call get_command_argument(2,material);call get_command_argument(3,crop)
 call get_command_argument(4,weather);call get_command_argument(5,rain(1));call get_command_argument(6,rain(2))
 call get_command_argument(7,output)
 call get_command_argument(8,id_word);read(id_word,*)expected_id
 write(*,*)'MAPPING_BEFORE_INTEGRITY';flush(output_unit)
 integrity=mapping_packet_integrity(trim(material))
 write(*,*)'MAPPING_AFTER_INTEGRITY',integrity;flush(output_unit)
 call read_source_bound_v5_material(trim(material),expected_id,m,s)
  if(s/=0)print *,'MATERIAL_MAPPING_STATUS',s
 if(trim(mode)=='material-refusal')then
  call require(s/=0.and..not.m%ready,'malformed material must publish no ready result')
  call require(.not.allocated(m%theta),'no partially initialized published material')
  print *,'MATERIAL_REFUSAL_NO_PUBLICATION_PASS';stop
 endif
 call require(s==0.and.m%ready,'source material mapping')
 call require(m%macro%rate_template%hydraulic_potential_wall,'explicit physical v5')
 call require(m%macro%rate_template%consistent_matrix_phase,'consistent matrix phase')
 call require(m%macro%rate_template%matrix_origin_conductivity,'matrix origin conductivity')
 call require(.not.m%macro%rate_template%unsaturated%entry_head_gate,'no entry gate rebinding')
 call map_source_bound_v5_first_forcing(trim(crop),trim(weather),rain,m,f,s)
 if(trim(mode)=='forcing-refusal')then
  call require(s/=0.and..not.f%ready,'malformed forcing must publish no ready result')
  call require(m%ready.and.m%initial_macro%ready(),'forcing refusal retains material owner')
  print *,'FORCING_REFUSAL_NO_PUBLICATION_PASS';stop
 endif
 call require(s==0.and.f%ready,'source forcing mapping')
 call require(f%initial_crop%completed_days==0,'forcing does not advance crop clock')
 call require(f%initial_boesten%spev==0d0.and.f%initial_boesten%saev==0d0,'forcing preserves initial evaporation memory')
 call require(f%initial_canopy%canopy_storage_cm==0d0,'declared source canopy initial stock')
 inventory=sum(m%theta*m%dz*m%macro%matrix_area_fraction)+sum(m%initial_macro%water_domain_cp)+ &
  f%initial_canopy%canopy_storage_cm
 open(newunit=u,file=trim(output),access='stream',form='unformatted',status='new',action='write')
 write(u)112_int64,5_int64,8_int64,m%material_id
 write(u)m%z,m%dz,m%head,m%theta,m%macro%matrix_area_fraction,m%macro%geometry%static_volume_cp, &
  m%macro%geometry%characteristic_diameter,m%wall,m%initial_macro%dynamic_volume_cp,m%subsidence
 write(u)m%hydraulics%cofgen,m%macro%geometry%domain_fraction,m%cdarcy, &
  m%initial_macro%volume_domain_cp,m%initial_macro%water_domain_cp,m%initial_macro%sorptivity, &
  m%initial_macro%theta_sorption_ref,m%initial_macro%absorption_time
 write(u)int(m%macro%geometry%potential_bottom_domain,int64),int(m%initial_macro%icp_bottom_domain,int64)
 write(u)m%macro%rate_template%rapid%kd_reference,inventory,m%values(1),m%values(2),0d0, &
  f%reference_et,f%dry_demand,f%wet_demand,f%crop%leaf_area_index,f%crop%canopy%vegetation_cover_fraction, &
  f%crop%canopy%crop_factor,f%crop%canopy_capacity_cm,f%crop%root_depth_cm,f%gross_rain, &
  f%surface_proposal%net_rain_cm_per_day,f%surface_proposal%potential_transpiration_cm_per_day, &
  f%initial_canopy%canopy_storage_cm,f%initial_boesten%spev,f%initial_boesten%saev
 write(u)int(f%crop%rooted_nodes,int64),f%crop%cumulative_root_fraction,f%root_flux%root_extraction_sink
  write(u)f%bottom_control%external_resistance_days(),f%bottom_proposal%aquifer_total_head_cm, &
   f%bottom_proposal%legacy_head_sample_t1900,f%channel_head_cm,f%drain_parameters%drainage_resistance_day, &
   f%drain_parameters%infiltration_resistance_day,f%drain_parameters%drain_bottom_cm,f%drain_spacing_cm
  write(u)m%macro%rate_template%unsaturated%sorptivity%sorptivity_max, &
   m%macro%rate_template%unsaturated%sorptivity%sorptivity_alpha, &
   m%macro%rate_template%unsaturated%sorp_fac_parallel, &
   [(m%macro%shrinkage%kim(i)%alpha_k,i=1,112)],[(m%macro%shrinkage%kim(i)%beta_k,i=1,112)], &
   [(m%macro%shrinkage%kim(i)%gamma_k,i=1,112)],[(m%macro%shrinkage%kim(i)%transition_moisture_ratio,i=1,112)]
 close(u)
 print *,'SOURCE_BOUND_V5_INPUT_MAPPING_PASS',m%material_id,inventory
contains
 subroutine require(ok,message)
  logical,intent(in)::ok
  character(*),intent(in)::message
  if(.not.ok)then;print *,'MAPPING_FAILURE ',message;error stop 1;endif
 end subroutine
end program
