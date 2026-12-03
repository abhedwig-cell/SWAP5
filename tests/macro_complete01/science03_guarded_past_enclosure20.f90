program science03_guarded_past_enclosure20
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  use mod_macropore_material_codec,only:decode_macropore_material_words,encode_macropore_material_words
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_material_age_cache,only:material_age_cache_build_t
  use mod_macropore_excess_enclosure
  use mod_macropore_arrival_source
  implicit none
  type(macropore_continuation_state_t)::owner
  type(macropore_history_reference_config_t)::ref
  type(grown_arrival_context_t)::context
  type(material_age_cache_build_t)::built
  type(arrival_source_result_t)::source,retry,failed
  integer(int64),allocatable::words(:),after(:)
  real(real64),allocatable::x(:),w(:),day(:),wet(:),kh(:),shape(:)
  real(real64)::coeff(42),horizon
  integer::i,j,n,nq,used,law,selected,query_work
  logical::ok
  character(2048)::input,macro,queries,arg
  call get_command_argument(1,input);call get_command_argument(2,macro);call get_command_argument(3,queries)
  selected=0;call get_command_argument(4,arg)
  if(len_trim(arg)>0)read(arg,*)selected
  open(10,file=trim(input),status='old',action='read')
  read(10,*)coeff
  read(10,*)nq;allocate(ref%source_nodes(nq),ref%source_weights(nq))
  do i=1,nq
    read(10,*)ref%source_nodes(i),ref%source_weights(i)
  enddo
  read(10,*)n;allocate(x(n),w(n))
  do i=1,n
    read(10,*)x(i),w(i)
  enddo
  close(10)
  allocate(words(430))
  open(11,file=trim(macro),access='stream',form='unformatted',status='old',action='read')
  read(11)words;close(11)
  call decode_macropore_material_words(words,owner,ok)
  if(.not.ok.or..not.owner%ready())error stop 'native macro decode'
  call encode_macropore_material_words(owner,after,ok)
  if(.not.ok.or.size(after)/=430)error stop 'native encode'
  if(any(after/=words))error stop 'native roundtrip'
  ref%physics_identity=1001;ref%source_rule_identity=1002+nq
  ref%height_cm=[1d0,1d0];ref%diameter_cm=[10d0,10d0]
  ref%theta_s=[.405d0,.405d0];ref%theta_r=[.055d0,.055d0]
  ref%sorptivity_max=[2.129973435840454d0,2.129973435840454d0]
  ref%sorptivity_alpha=[.7873493975544719d0,.7873493975544719d0]
  ref%nominal_wall_fraction=reshape([1d0,1d0],[1,2])
  open(12,file=trim(queries),status='old',action='read')
  read(12,*)n,horizon;allocate(day(n),wet(n),kh(n),shape(n))
  do i=1,n
    read(12,*)day(i),wet(i),kh(i),shape(i)
  enddo
  close(12)
  call prepare_grown_arrival_context(owner,ref,1,horizon,context,built,20000)
  write(*,*)'PAST_ENCLOSURE_BUILD ',built%valid,built%status,built%work_used
  if(.not.built%valid)error stop 'native context prepare'
  used=built%work_used
  do i=1,n
    if(selected>0.and.i/=selected)cycle
    call evaluate_grown_arrival_front_source(owner,ref,1,day(i),wet(i),kh(i),shape(i),x,w,source,20000-used,context)
    used=used+source%work_used
    write(*,'(A,I4,L2,3I8,1X,A,5ES27.17)')'PAST_ENCLOSURE_VALUE ',i,source%valid,source%status, &
      source%work_used,used,trim(source%stage),source%reference,source%rate,source%rate_error,source%past_excess,day(i)
    if(.not.source%valid.or.used>20000)error stop 'bounded source still refused'
    call encode_macropore_material_words(owner,after,ok)
    if(.not.ok.or.any(after/=words))error stop 'source mutated native owner'
  enddo
  if(selected==0)then
    ! Reuse the last declared query, never search another physical context.
    i=n;query_work=source%work_used
    call evaluate_grown_arrival_front_source(owner,ref,1,day(i),wet(i),kh(i),shape(i),x,w,retry,query_work,context)
    used=used+retry%work_used
    if(.not.retry%valid.or.retry%rate/=source%rate.or.retry%rate_error/=source%rate_error)error stop 'exact budget replay'
    call evaluate_grown_arrival_front_source(owner,ref,1,day(i),wet(i),kh(i),shape(i),x,w,failed,query_work-1,context)
    used=used+failed%work_used
    if(failed%valid.or.failed%status/=2.or.failed%rate/=0)error stop 'onebelow source refusal'
    call evaluate_grown_arrival_front_source(owner,ref,1,day(i),wet(i),kh(i),shape(i),x,w,retry,20000-used,context)
    used=used+retry%work_used
    if(.not.retry%valid.or.retry%rate/=source%rate.or.retry%rate_error/=source%rate_error)error stop 'direct after refusal'
    call encode_macropore_material_words(owner,after,ok)
    if(.not.ok.or.any(after/=words))error stop 'refusal mutated native owner'
    if(used>20000)error stop 'aggregate unit work'
    write(*,*)'PAST_ENCLOSURE_BUDGET_ROLLBACK_PASS ',query_work,used
  endif
  write(*,*)'PAST_ENCLOSURE_NATIVE_SOURCE_PASS ',used
end program
