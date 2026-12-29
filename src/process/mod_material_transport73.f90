! Opt-in immutable source-bound warm material. No solver, state, or I/O.
module mod_material_transport73
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_restricted_soil_temperature,only:soil_temperature_parameters_t, &
  initialize_soil_temperature_from_texture,evaluate_soil_temperature_material,SOIL_TEMP_OK
 implicit none
 private
 integer,parameter,public::MT73_OK=0,MT73_INPUT=7301,MT73_MATERIAL=7302,MT73_RANGE=7303
 type,public::material_transport73_t
  private
  logical::ready=.false.
  character(64)::identity=''
  type(soil_temperature_parameters_t)::p
 end type
 type,public::material_transport73_observation_t
  logical::available=.false.
  integer::status=MT73_INPUT
  character(64)::material_identity=''
  real(real64),allocatable::theta_mid(:),capacity_J_cm3_K(:),conductivity_J_cm_K_day(:)
  real(real64),allocatable::interior_W_m2_K(:)
  real(real64)::bottom_J_m2_K=0
 end type
 public::create_material_transport73,query_material_transport73,inspect_material_transport73
 public::material_transport73_image
contains
 subroutine material_transport73_image(c,words,status)
  type(material_transport73_t),intent(in)::c
  integer(int64),allocatable,intent(out)::words(:)
  integer,intent(out)::status
  integer::n
  status=MT73_INPUT
  if(.not.c%ready)return
  n=c%p%active_nodes;allocate(words(8+6*n))
  words(1:8)=transfer(c%identity,words(1:8))
  words(9:)=transfer([c%p%dz_cm,c%p%distance_above_cm,c%p%theta_sat, &
   c%p%f_quartz,c%p%f_clay,c%p%f_organic],words(9:))
  status=MT73_OK
 end subroutine
 subroutine create_material_transport73(identity,dz_cm,distance_cm,porosity,sand,silt,clay,organic,c,status)
  character(*),intent(in)::identity
  real(real64),intent(in)::dz_cm(:),distance_cm(:),porosity(:),sand(:),silt(:),clay(:),organic(:)
  type(material_transport73_t),intent(out)::c
  integer,intent(out)::status
  type(material_transport73_t)::v
  integer::i,k
  status=MT73_INPUT
  if(len_trim(identity)/=64)return
  do i=1,64
   if(index('0123456789abcdef',identity(i:i))==0)return
  enddo
  call initialize_soil_temperature_from_texture(dz_cm,distance_cm,porosity,sand,silt,clay,organic,v%p,k)
  if(k/=SOIL_TEMP_OK)return
  v%identity=identity;v%ready=.true.;c=v;status=MT73_OK
 end subroutine
 subroutine inspect_material_transport73(c,identity,dz_cm,distance_cm,porosity,solid,status)
  type(material_transport73_t),intent(in)::c
  character(64),intent(out)::identity
  real(real64),allocatable,intent(out)::dz_cm(:),distance_cm(:),porosity(:),solid(:)
  integer,intent(out)::status
  identity='';status=MT73_INPUT
  if(.not.c%ready)return
  identity=c%identity;dz_cm=c%p%dz_cm;distance_cm=c%p%distance_above_cm;porosity=c%p%theta_sat
  ! Dry solid only. Pore air and liquid are separate caloric constituents.
  solid=c%p%f_quartz*2.128d0+c%p%f_clay*2.385d0+c%p%f_organic*2.496d0
  status=MT73_OK
 end subroutine
 subroutine query_material_transport73(c,theta0,theta1,dt_day,out)
  type(material_transport73_t),intent(in)::c
  real(real64),intent(in)::theta0(:),theta1(:),dt_day
  type(material_transport73_observation_t),intent(out)::out
  type(material_transport73_observation_t)::v
  real(real64),allocatable::capacity0(:),capacity1(:),scratch(:)
  real(real128)::value
  integer::n,k,i
  out=material_transport73_observation_t()
  if(.not.c%ready)return
  n=c%p%active_nodes
  if(size(theta0)/=n.or.size(theta1)/=n)return
  if(.not.ieee_is_finite(dt_day))return
  if(dt_day<=0.or.dt_day>1)return
  if(any(.not.ieee_is_finite(theta0)).or.any(.not.ieee_is_finite(theta1)))return
  allocate(capacity0(n),capacity1(n),scratch(n))
  ! Validate both actual endpoints, never conceal an invalid endpoint by averaging.
  out%status=MT73_MATERIAL
  call evaluate_soil_temperature_material(c%p,theta0,capacity0,scratch,k)
  if(k/=SOIL_TEMP_OK)return
  call evaluate_soil_temperature_material(c%p,theta1,capacity1,scratch,k)
  if(k/=SOIL_TEMP_OK)return
  v%theta_mid=0.5d0*(theta0+theta1)
  allocate(v%capacity_J_cm3_K(n),v%conductivity_J_cm_K_day(n),v%interior_W_m2_K(n-1))
  call evaluate_soil_temperature_material(c%p,v%theta_mid,v%capacity_J_cm3_K,v%conductivity_J_cm_K_day,k)
  if(k/=SOIL_TEMP_OK)return
  out%status=MT73_RANGE
  do i=1,n-1
   ! Original arithmetic face mean; distance(i+1) is centre-to-centre cm.
   value=real(0.5d0*(v%conductivity_J_cm_K_day(i)+ &
    v%conductivity_J_cm_K_day(i+1)),real128)*10000.0_real128/ &
    (real(c%p%distance_above_cm(i+1),real128)*86400.0_real128)
   if(value<=0.or.value>real(huge(0d0),real128))return
   v%interior_W_m2_K(i)=real(value,real64)
  enddo
  value=real(v%conductivity_J_cm_K_day(n),real128)*real(dt_day,real128)*10000.0_real128/ &
   (0.5_real128*real(c%p%dz_cm(n),real128))
  if(value<=0.or.value>real(huge(0d0),real128))return
  v%bottom_J_m2_K=real(value,real64)
  if(any(v%interior_W_m2_K<=0).or.v%bottom_J_m2_K<=0)return
  v%material_identity=c%identity;v%status=MT73_OK;v%available=.true.;out=v
 end subroutine
end module
