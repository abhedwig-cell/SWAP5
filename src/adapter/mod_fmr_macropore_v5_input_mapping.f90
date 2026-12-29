! Source-bound input normalization only. No Richards stepping or new physical law.
module mod_fmr_macropore_v5_input_mapping
 use,intrinsic::iso_fortran_env,only:int8,int32,int64,real64,iostat_end
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 use mod_b110_default_mvg_provider
 use mod_fmr_macropore_configuration
 use mod_fmr_macropore_core_profile,only:configure_fmr_macropore_core_operator
 use mod_macropore_dynamic_shrinkage
 use mod_ppa_wu05a5_multi_domain_process,only:macropore_geometry_result_t,evaluate_macropore_geometry
 use mod_macropore_continuation_state,only:macropore_continuation_state_t
 use mod_macropore_standard_storage,only:macropore_standard_storage_view_t,canonicalize_macropore_standard_storage
 implicit none
 private
 type,public::mapped_v5_water_input_t
  logical::ready=.false.
  integer(int64)::material_id=0
  real(real64)::values(16)=0d0
  integer,allocatable::layer(:)
  real(real64),allocatable::z(:),dz(:),head(:),theta(:),subsidence(:),wall(:),cdarcy(:,:)
  type(b110_default_mvg_parameters_t)::hydraulics
  type(fmr_macropore_physical_config_t)::macro
  type(macropore_continuation_state_t)::initial_macro
 end type
 public::read_source_bound_v5_material,mapping_packet_integrity
contains
 logical function mapping_packet_integrity(path)result(valid)
  character(*),intent(in)::path
  integer(int8),allocatable::bytes(:)
  integer(int32)::crc,expected,table(0:255),entry
  integer::u,s,n,i,j,k
  valid=.false.
  open(newunit=u,file=path,access='stream',form='unformatted',status='old',action='read',iostat=s)
  if(s/=0)return
  inquire(unit=u,size=n,iostat=s)
  if(s/=0.or.n<52.or.n>1048576.or.mod(n,8)/=4)then;close(u);return;endif
  allocate(bytes(n));read(u,iostat=s)bytes;close(u);if(s/=0)return
  ! Same table-form CRC32 as the already qualified native container. Keep its
  ! integrity algorithm; do not rely on the compiler's bit-loop recognition.
  do i=0,255
   entry=int(i,int32)
   do j=1,8
    entry=ieor(shiftr(entry,1),iand(-iand(entry,1_int32),int(z'EDB88320',int32)))
   enddo
   table(i)=entry
  enddo
  expected=transfer(bytes(n-3:n),expected);crc=not(0_int32)
  do i=1,n-4
   k=int(iand(ieor(crc,int(bytes(i),int32)),255_int32))
   crc=ieor(shiftr(crc,8),table(k))
  enddo
  valid=not(crc)==expected
 end function
 subroutine read_source_bound_v5_material(path,expected_material_id,result,status,allow_dimensioned)
  character(*),intent(in)::path
  integer(int64),intent(in)::expected_material_id
  type(mapped_v5_water_input_t),intent(out)::result
  integer,intent(out)::status
  logical,intent(in),optional::allow_dimensioned
  type(mapped_v5_water_input_t),target::c
  type(b110_default_mvg_provider_t)::hyd
  type(dynamic_shrinkage_config_t)::shrink
  type(macropore_geometry_result_t)::geometry
  type(macropore_standard_storage_view_t)::storage
  integer(int64)::header(6),extra
  integer(int64),allocatable::layer(:),potential(:)
  integer(int32)::checksum
  real(real64),allocatable::soil(:,:),raw_shrink(:,:),smax(:),alpha(:),parallel(:),static(:),fractions(:,:),diameter(:)
  real(real64),allocatable::cof(:,:),k(:),capacity(:),dk(:),reference_theta(:),reference_k(:)
  real(real64)::top,bottom,water,old_beta,new_beta,fun,deriv,a,transition
  real(real64),allocatable::dynamic(:),subsidence(:),by_layer(:)
  integer::u,s,n,nl,nd,i,l,d,j,iteration
  logical::ok
  result=mapped_v5_water_input_t();status=10
  if(.not.mapping_packet_integrity(path))return
  open(newunit=u,file=path,access='stream',form='unformatted',status='old',action='read',iostat=s)
  if(s/=0)return
  read(u,iostat=s)header
  if(s==0)then
   select case(header(1))
   case(50701_int64)
    ! Existing default route retains its original literal topology admission.
    if(any(header(2:4)/=[112_int64,8_int64,5_int64]))s=1
   case(50702_int64)
    s=1
    if(present(allow_dimensioned))then
     if(allow_dimensioned)s=0
    endif
    if(minval(header(2:4))<1.or.maxval(header(2:4))>20000_int64)s=1
    if(s==0)then
     if(header(2)*header(4)>20000_int64)s=1
    endif
   case default
    s=1
   end select
   if(header(5)/=expected_material_id.or.header(5)<=0.or.header(6)/=5)s=1
  endif
  if(s/=0)then;close(u);return;endif
  n=int(header(2));nl=int(header(3));nd=int(header(4))
  allocate(layer(n),potential(nd),soil(9,nl),raw_shrink(9,nl),smax(nl),alpha(nl),parallel(nl), &
   static(n),fractions(nd,n),diameter(n),cof(24,n),k(n),capacity(n),dk(n),reference_theta(n),reference_k(n))
  read(u,iostat=s)c%values,layer
  if(s/=0)then;close(u);return;endif
  allocate(c%z(n),c%dz(n),c%head(n),c%theta(n),c%wall(n),c%cdarcy(nd,n),c%layer(n))
  read(u,iostat=s)c%dz,soil,raw_shrink,smax,alpha,parallel,static,fractions,diameter,potential
  if(s/=0)then;close(u);return;endif
  read(u,iostat=s)checksum
  if(s/=0)then;close(u);return;endif
  read(u,iostat=s)extra
  close(u);if(s/=iostat_end)return
  status=20
  if(any(.not.ieee_is_finite(c%values)).or.any(.not.ieee_is_finite(c%dz)))return
  if(any(.not.ieee_is_finite(soil)).or.any(.not.ieee_is_finite(raw_shrink)))return
  if(any(.not.ieee_is_finite(static)).or.any(.not.ieee_is_finite(fractions)).or.any(.not.ieee_is_finite(diameter)))return
  if(any(.not.ieee_is_finite(smax)).or.any(.not.ieee_is_finite(alpha)).or.any(.not.ieee_is_finite(parallel)))return
  if(any(c%dz<=0d0).or.any(layer<1).or.any(layer>nl))return
  if(any(soil(1,:)<0d0).or.any(soil(2,:)<=soil(1,:)).or.any(soil(2,:)>=1d0))return
  if(any(soil(3,:)<=0d0).or.any(soil(4,:)<=1d0).or.any(soil(6,:)<=0d0).or.any(soil(8,:)>0d0))return
  if(any(raw_shrink(1,:)/=1d0).or.any(raw_shrink(2,:)/=2d0))return
  if(any(smax<0d0).or.any(alpha<=0d0).or.any(parallel<0d0))return
  if(c%values(2)>=0d0.or.c%values(3)<=0d0.or.c%values(3)>.002d0)return
  status=30
  c%layer=int(layer);c%material_id=header(5);cof=0d0;top=0d0
  do i=1,n
   l=c%layer(i);c%z(i)=top-.5d0*c%dz(i);top=top-c%dz(i)
   c%head(i)=c%values(2)-c%z(i)
   cof(1,i)=soil(1,l);cof(2,i)=soil(2,l);cof(3,i)=soil(6,l)
   cof(4,i)=soil(3,l);cof(5,i)=soil(5,l);cof(6,i)=soil(4,l)
   cof(7,i)=1d0-1d0/cof(6,i);cof(8,i)=cof(4,i);cof(9,i)=soil(8,l)
   cof(10,i)=-999d0;cof(24,i)=1d-8
  enddo
  call initialize_b110_default_mvg_parameters(c%hydraulics,cof)
  call bind_b110_default_mvg_provider(hyd,c%hydraulics,c%values(3))
  call hyd%evaluate(c%head,c%theta,k,capacity,dk)
  status=40
  shrink%enabled=.true.;shrink%surface_crack_area_depth_supplied=.true.
  shrink%surface_crack_area_depth_cm=c%values(4);shrink%theta_s=cof(2,:)
  allocate(shrink%theta_crack(n),shrink%geometry_factor(n),shrink%kim(n))
  do i=1,n
   l=c%layer(i);shrink%theta_crack(i)=raw_shrink(3,l);shrink%geometry_factor(i)=raw_shrink(4,l)
   ! Preserve this original input2 normalization's actual stopping rule.
   ! The existing exact-root helper intentionally returns slightly different
   ! material coefficients. Neither helper nor the physical Kim law is changed.
   a=raw_shrink(5,l);transition=raw_shrink(6,l)
   if(a<=0d0.or.transition<=0d0.or.a>transition)return
   if(transition>cof(2,i)/(1d0-cof(2,i))-.01d0)return
   new_beta=-1d0/transition*log(transition/a);old_beta=new_beta+1d0;iteration=0
   do while(abs(new_beta-old_beta)>.001d0)
    iteration=iteration+1;if(iteration>64)return
    old_beta=new_beta
    fun=(a+a*transition*old_beta)*exp(-old_beta*transition)
    deriv=(-a*transition*transition*old_beta)*exp(-old_beta*transition)
    if(deriv==0d0.or..not.ieee_is_finite(deriv))return
    new_beta=old_beta-fun/deriv;if(.not.ieee_is_finite(new_beta))return
   enddo
   shrink%kim(i)%alpha_k=a;shrink%kim(i)%beta_k=new_beta
   shrink%kim(i)%gamma_k=1d0+a*new_beta*exp(-new_beta*transition)
   shrink%kim(i)%transition_moisture_ratio=transition
   if(.not.shrink%kim(i)%valid())return
  enddo
  allocate(by_layer(n));by_layer=1d0-static/c%dz
  call map_surface_crack_depth_to_node(shrink%surface_crack_area_depth_cm,c%z,c%dz,1, &
   shrink%surface_crack_area_node,ok);if(.not.ok)return
  shrink%surface_crack_area_node_supplied=.true.
  ! Normalization calls the existing production owners, never the Task1 oracle.
  call derive_dynamic_minimum_subsidence(shrink,c%dz,ok);if(.not.ok)return
  call prepare_initial_dynamic_crack_profile(shrink,c%theta,c%dz,by_layer,1,count(c%head<0d0),dynamic,subsidence,ok)
  if(.not.ok)return
  status=50
  call c%initial_macro%initialize(nd,n,ok);if(.not.ok)return
  c%initial_macro%dynamic_volume_cp=dynamic;c%subsidence=subsidence
  c%wall=sqrt(1d0-(static+dynamic)/c%dz)
  do d=1,nd
   c%cdarcy(d,:)=c%values(5)*8d0*fractions(d,:)*c%dz*cof(3,:)/diameter**2
  enddo
  call initialize_fmr_macropore_standard_config(c%macro,1,static,fractions,int(potential),c%z,c%dz,diameter, &
   cof(2,:),cof(1,:),c%wall,smax(c%layer),alpha(c%layer),k,cof(9,:),parallel(c%layer),cof(3,:),c%cdarcy, &
   1d0,c%values(5),1,ok,rapid_enabled=.true.,rapid_drain_type=1,rapid_drain_level_cm=c%values(9), &
   rapid_area_exponent=c%values(8),rapid_resistance_reference_day=c%values(7),perched_enabled=.true., &
   critical_under_saturated_volume_cm=c%values(6),matrix_area_fraction=by_layer,shrinkage=shrink)
  if(.not.ok)return
  status=60
  call hyd%evaluate(c%values(9)-c%z,reference_theta,reference_k,capacity,dk)
  call prepare_fmr_macropore_rapid_reference(c%macro,c%z,reference_theta,c%values(16),ok);if(.not.ok)return
  status=70
  call configure_fmr_macropore_core_operator(c%macro,0,ok,hydraulic_potential_wall=.true.);if(.not.ok)return
  status=80
  call evaluate_macropore_geometry(c%macro%geometry,dynamic,geometry);if(.not.geometry%valid)return
  status=90
  c%initial_macro%volume_domain_cp=geometry%volume_domain_cp
  c%initial_macro%icp_bottom_domain=geometry%bottom_domain
  ! Original hydrostatic initialization stores only static water, then fills
  ! the final represented capacities from each actual domain bottom upward.
  do d=1,nd
   water=0d0
   do i=int(potential(d)),1,-1
    bottom=c%z(i)-.5d0*c%dz(i)
    water=water+min(1d0,max(0d0,(c%values(2)-bottom)/c%dz(i)))*static(i)*fractions(d,i)
   enddo
   c%initial_macro%water_domain_cp(d,geometry%bottom_domain(d))=water
  enddo
  call canonicalize_macropore_standard_storage(c%initial_macro,1,c%z,c%dz,storage,ok);if(.not.ok)return
  c%ready=.true.;result=c;status=0
 end subroutine
end module
