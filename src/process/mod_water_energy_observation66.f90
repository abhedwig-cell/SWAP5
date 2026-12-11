! Value observation: no solver scratch, I/O or physical state ownership.
module mod_water_energy_observation66
 use iso_fortran_env,only:real64,real128
 implicit none
 private
 integer,parameter,public::WE66_OK=0,WE66_ROUTE=6601,WE66_BINDING=6602,WE66_MASS=6603
 type,public::water_energy_packet66_t
  logical::ready=.false.
  real(real64)::dt_day=0
  real(real64),allocatable::head_start_cm(:),head_end_cm(:),theta_start(:),theta_end(:),dz_cm(:)
  real(real64),allocatable::face_kg_m2(:),source_kg_m2(:),sink_kg_m2(:)
  real(real64),allocatable::actual_kmean_cm_day(:),actual_head_gradient(:)
  real(real128),allocatable::local_mass_kg_m2(:),native_local_mass_kg_m2(:)
  ! Allocated only by the explicit distributed-port observer; no persistent state.
  real(real64),allocatable::root_sink_kg_m2(:)
  real(real128)::column_mass_kg_m2=0
 end type
end module
