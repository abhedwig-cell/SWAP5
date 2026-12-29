! Real production normalization seam. No solver or invented accepted trajectory.
program macro_general07_material_probe
 use,intrinsic::iso_fortran_env,only:int64,real64
 use mod_fmr_macropore_v5_input_mapping
 use mod_macropore_standard_codec,only:encode_macropore_standard_words
 implicit none
 type(mapped_v5_water_input_t)::m
 integer(int64)::identity
 integer(int64),allocatable::words(:)
 character(2048)::input,output,argument
 integer::s,u
 logical::ok
 call get_command_argument(1,input);call get_command_argument(2,argument)
 read(argument,*,iostat=s)identity
 if(s/=0)error stop 'invalid material identity argument'
 call get_command_argument(3,argument);call get_command_argument(4,output)
 if(trim(argument)=='allow')then
  call read_source_bound_v5_material(trim(input),identity,m,s,allow_dimensioned=.true.)
 else if(trim(argument)=='default')then
  call read_source_bound_v5_material(trim(input),identity,m,s)
 else
  error stop 'explicit mode required'
 endif
 if(s/=0)then
  write(*,*)'MATERIAL_REFUSED ',s
  stop
 endif
 if(.not.m%ready.or..not.m%initial_macro%ready())error stop 'incomplete normalized material'
 if(.not.m%macro%valid_for_nodes(size(m%z)))error stop 'invalid production configuration'
 call encode_macropore_standard_words(m%initial_macro,words,ok)
 if(.not.ok)error stop 'incomplete original production continuation'
 open(newunit=u,file=trim(output),access='stream',form='unformatted',status='new',action='write',iostat=s)
 if(s/=0)error stop 'new external observation required'
 ! Complete normalized arrays and original macro continuation; material identity
 ! deliberately remains in its source receipt, rather than hiding changed IDs.
 write(u)size(m%z),m%macro%geometry%num_domains,m%z,m%dz,m%head,m%theta,m%wall,m%cdarcy,m%subsidence, &
   m%hydraulics%cofgen,words
 close(u)
 write(*,*)'MATERIAL_READY ',size(m%z),m%macro%geometry%num_domains, &
  sum(m%theta*m%dz*m%macro%matrix_area_fraction),sum(m%initial_macro%water_domain_cp)
end program
