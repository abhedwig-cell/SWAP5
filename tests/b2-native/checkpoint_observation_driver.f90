program checkpoint_observation_driver
 use iso_fortran_env,only:int64,real64
 use mod_b2_checkpoint_observation
 implicit none
 type(b2_checkpoint_observation_t)::view
 character(4096)::spec,line,paths(4)
 character(4096),allocatable::source_paths(:)
 character(64)::hashes(4),identity,image
 character(64),allocatable::source_hashes(:)
 integer(int64)::configuration
 integer::u,i,n,status,io
 call get_command_argument(1,spec)
 open(newunit=u,file=trim(spec),status='old',action='read')
 read(u,'(a)')line
 if(trim(line)/='B2_COMPONENT_OBSERVATION_SPEC_V1')error stop 'spec schema'
 read(u,'(a)')identity;read(u,'(a)')image;read(u,*)configuration
 do i=1,4
  read(u,'(a)')line;hashes(i)=line(:64);paths(i)=line(66:)
 enddo
 read(u,*)n
 if(n<1.or.n>1000)error stop 'source inventory bound'
 allocate(source_paths(n),source_hashes(n))
 do i=1,n
  read(u,'(a)')line;source_hashes(i)=line(:64);source_paths(i)=line(66:)
 enddo
 read(u,'(a)',iostat=io)line;close(u)
 if(io>=0)error stop 'trailing spec'
 call observe_b2_checkpoint_files(paths,hashes,identity,image,configuration, &
  source_paths,source_hashes,view,status)
 print *, 'OBS_STATUS',status
 if(status/=B2_OBS_OK)then
  if(view%available.or.allocated(view%head_cm))error stop 'failed observation exposed state'
  stop 2
 endif
 print *, trim(view%scope),'CROP_BODY_UNAVAILABLE',.not.view%crop_body_available
 print *, 'RECORDED_CASE ',view%recorded_case
 print *, 'RECORDED_IMAGE ',view%recorded_image
 print *, 'RECORDED_STEPS_TIME ',view%recorded_steps,view%time_seconds
 print '(a,8(z16.16,1x))','PHASE_WORDS ',transfer(view%ground_phase,[0_int64],4), &
  transfer(view%canopy_phase,[0_int64],4)
 print '(a,4(z16.16,1x))','OTHER_WORDS ',transfer(view%boesten_cm,[0_int64],2), &
  transfer(view%pond_cm,0_int64),transfer(view%gwl_cm,0_int64)
 do i=1,size(view%head_cm)
  print '(a,i0,1x,5(z16.16,1x))','SOIL_WORDS ',i,transfer(view%head_cm(i),0_int64), &
   transfer(view%total_theta(i),0_int64),transfer(view%soil_c(i),0_int64), &
   transfer(view%liquid_theta(i),0_int64),transfer(view%ice_theta(i),0_int64)
 enddo
end program
