! Source-bound parameters only. Accepted daily evolution remains with F-WOF38.
module mod_b2_wofost_parameter_packet
 use iso_fortran_env,only:real64,iostat_end
 use ieee_arithmetic,only:ieee_is_finite
 use mod_wofost_rate_parameters
 use mod_wofost_rate_table,only:wofost_rate_table_t,construct_wofost_rate_table,WOFOST_RATE_TABLE_OK
 implicit none
 private
 public::read_b2_wofost_rate_packet
contains
 subroutine read_b2_wofost_rate_packet(path,bundle,status)
  character(*),intent(in)::path
  type(wofost_rate_parameter_bundle_t),intent(out)::bundle
  integer,intent(out)::status
  type(wofost_rate_scalar_parameters_t)::s
  type(wofost_rate_parameter_tables_t)::t
  integer::u,io,grass,code
  real(real64)::v
  character(80)::magic
  bundle=wofost_rate_parameter_bundle_t();status=1
  open(newunit=u,file=path,status='old',action='read',iostat=io)
  if(io/=0)return
  read(u,'(a)',iostat=io)magic
  if(io/=0)goto 900
  if(trim(magic)/='B2_WOFOST_RATES_V1')goto 900
  read(u,*,iostat=io)grass
  if(io/=0)goto 900
  if(grass/=0.and.grass/=1)goto 900
  s%grass_development=grass==1
  if(grass==0)then
   call scalar('IDSL',v);if(io/=0)goto 900
   if(v/=0.and.v/=1)goto 900
   s%development_daylength_mode=int(v)
   call scalar('DLO',s%daylength_upper_hours);if(io/=0)goto 900
   call scalar('DLC',s%daylength_lower_hours);if(io/=0)goto 900
   call scalar('TSUMEA',s%vegetative_temperature_sum_required);if(io/=0)goto 900
   call scalar('TSUMAM',s%generative_temperature_sum_required);if(io/=0)goto 900
  endif
  call scalar('KDIF',s%diffuse_extinction_coefficient);if(io/=0)goto 900
  call scalar('EFF',s%initial_light_use_efficiency);if(io/=0)goto 900
  call scalar('CFRDM',s%co2_to_dry_matter_fraction);if(io/=0)goto 900
  call scalar('RELMF',s%attainable_yield_multiplier);if(io/=0)goto 900
  call scalar('CVR',s%conversion_efficiency_root);if(io/=0)goto 900
  call scalar('CVS',s%conversion_efficiency_stem);if(io/=0)goto 900
  call scalar('CVL',s%conversion_efficiency_leaf);if(io/=0)goto 900
  call scalar('CVO',s%conversion_efficiency_storage);if(io/=0)goto 900
  call scalar('Q10',s%respiration_temperature_q10);if(io/=0)goto 900
  call scalar('RMR',s%maintenance_respiration_root);if(io/=0)goto 900
  call scalar('RML',s%maintenance_respiration_leaf);if(io/=0)goto 900
  call scalar('RMS',s%maintenance_respiration_stem);if(io/=0)goto 900
  call scalar('RMO',s%maintenance_respiration_storage);if(io/=0)goto 900
  call scalar('PERDL',s%maximum_leaf_relative_death_rate);if(io/=0)goto 900
  call scalar('TBASE',s%leaf_age_base_temperature);if(io/=0)goto 900
  call scalar('RGRLAI',s%maximum_relative_lai_growth_rate);if(io/=0)goto 900
  if(grass==0)then
   call table('DTSMTB',t%temperature_sum_increment);if(io/=0)goto 900
  endif
  call table('AMAXTB',t%maximum_assimilation);if(io/=0)goto 900
  call table('TMPFTB',t%daytime_temperature_factor);if(io/=0)goto 900
  call table('TMNFTB',t%minimum_temperature_factor);if(io/=0)goto 900
  call table('RFSETB',t%maintenance_respiration_factor);if(io/=0)goto 900
  call table('FRTB',t%root_partition_fraction);if(io/=0)goto 900
  call table('FLTB',t%leaf_partition_fraction);if(io/=0)goto 900
  call table('FSTB',t%stem_partition_fraction);if(io/=0)goto 900
  call table('FOTB',t%storage_partition_fraction);if(io/=0)goto 900
  call table('RDRRTB',t%relative_root_death_rate);if(io/=0)goto 900
  call table('RDRSTB',t%relative_stem_death_rate);if(io/=0)goto 900
  call table('SLATB',t%specific_leaf_area);if(io/=0)goto 900
  read(u,'(a)',iostat=io)magic
  if(io/=iostat_end)goto 900
  call construct_wofost_rate_parameter_bundle(s,t,bundle,code)
  if(code==WOFOST_RATE_PARAMETER_OK)status=0
900 close(u)
 contains
  subroutine scalar(expected,value)
   character(*),intent(in)::expected
   real(real64),intent(out)::value
   character(80)::name
   read(u,*,iostat=io)name,value
   if(io/=0)return
   if(trim(name)/=expected.or..not.ieee_is_finite(value))io=1
  end subroutine
  subroutine table(expected,value)
   character(*),intent(in)::expected
   type(wofost_rate_table_t),intent(out)::value
   character(80)::name
   integer::count,i,st
   real(real64),allocatable::x(:),y(:)
   read(u,*,iostat=io)name,count
   if(io/=0)return
   if(trim(name)/=expected.or.count<1.or.count>10000)then;io=1;return;endif
   allocate(x(count),y(count))
   do i=1,count
    read(u,*,iostat=io)x(i),y(i)
    if(io/=0)return
   enddo
   call construct_wofost_rate_table(x,y,value,st)
   if(st/=WOFOST_RATE_TABLE_OK)io=1
  end subroutine
 end subroutine
end module
