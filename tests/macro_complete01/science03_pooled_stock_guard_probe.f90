program science03_pooled_stock_guard_probe
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference
  use mod_macropore_growing_history_exchange
  use mod_macropore_arrival_source
  implicit none
  type(macropore_continuation_state_t)::s,before
  type(macropore_history_reference_config_t)::config
  type(macropore_growing_exchange_result_t)::grow
  type(macropore_history_reference_result_t)::clock
  type(arrival_source_result_t)::arrival
  integer(int64),allocatable::words(:),after(:)
  integer::unit,bytes
  logical::ok
  character(2048)::path
  call get_command_argument(1,path);inquire(file=trim(path),size=bytes)
  allocate(words(bytes/8));open(newunit=unit,file=trim(path),access='stream',form='unformatted',status='old')
  read(unit)words;close(unit)
  call decode_macropore_material_words(words,s,ok)
  if(.not.ok)error stop 'schema3 guard input decode'
  before=s;config%physics_identity=s%material_history%physics_identity
  config%source_rule_identity=s%material_history%source_rule_identity
  call evaluate_history_reference(s%material_history,config,1,2d0,2d-15,clock)
  if(clock%valid.or.clock%status/=3.or.clock%work_used/=0)error stop 'old reference consumed pooled path'
  call evaluate_growing_history_exchange(s,config,1,1,-1d0,.8d0,1d0,1d0,.33d0, &
    [-.5773502691896257d0,.5773502691896257d0],[1d0,1d0],grow)
  if(grow%valid.or.grow%status/=3.or.grow%failure_stage/='contact-path-identity'.or.grow%work_used/=0) &
    error stop 'old GROW consumed pooled path'
  call evaluate_arrival_front_source(s,config,1,3d0,.8d0,1d0,1d0, &
    [-.5773502691896257d0,.5773502691896257d0],[1d0,1d0],arrival)
  if(arrival%valid.or.arrival%work_used/=0)error stop 'old arrival consumed pooled path'
  if(.not.s%same_values(before))error stop 'source guard changed accepted state'
  call encode_macropore_material_words(s,after,ok)
  if(.not.ok.or.any(after/=words))error stop 'guard native words changed'
  write(*,*)'SCHEMA3_CURRENT198_SOURCE_IDENTITY_GUARDS_PASS'
end program
