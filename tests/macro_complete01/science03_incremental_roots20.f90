program science03_incremental_roots20
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use mod_macropore_material_age_cache
  implicit none
  type(material_age_cache_t)::roots,full,failed,seed
  type(material_age_cache_build_t)::r,f,bad,completed
  type(material_age_cache_value_t)::v,w
  real(real64)::ages(5),weights(5),lo,hi,curv,lo2,hi2,curv2,t
  real(real128)::truth,deriv
  integer::i,j,cap
  logical::ok,ok2
  ages=[.2d0,2d-6,9d-7,1d-9,3d-5]
  weights=[2d-8,3d-9,1d-10,2d-12,7d-12]
  call build_material_age_cache(ages,weights,1d0,1d0+2d0**(-20),.5d0,2d-15, &
    1_int64,2_int64,3_int64,4_int64,1,1_int64,roots,r,20000,1d-16,.true.)
  call require(r%valid.and.roots%ready(),'positive roots constructor')
  call require(r%degree==0.and.r%recent_count==5.and.r%approximate_count==0,'all roots retained')
  call require(r%work_used==20,'only actual source and three derivative visits charged')
  cap=r%work_used
  call build_material_age_cache(ages,weights,1d0,1d0+2d0**(-20),.5d0,2d-15, &
    1_int64,2_int64,3_int64,4_int64,1,1_int64,full,f,20000,1d-16)
  call require(f%valid,'original full constructor')
  call roots%clock_bounds(lo,hi,curv,ok)
  call full%clock_bounds(lo2,hi2,curv2,ok2)
  call require(ok.and.ok2.and.all([lo,hi,curv]==[lo2,hi2,curv2]),'unchanged endpoint derivatives')
  do j=0,4
    t=1d0+real(j,real64)*2d0**(-22)
    call evaluate_material_age_cache(roots,1_int64,2_int64,3_int64,4_int64,1,1_int64,t,v,20000)
    call require(v%valid,'root value')
    truth=0;deriv=0
    do i=1,5
      truth=truth+real(weights(i),real128)*sqrt(real(ages(i),real128)+real(t-1d0,real128))
      deriv=deriv+real(weights(i),real128)/(2*sqrt(real(ages(i),real128)+real(t-1d0,real128)))
    enddo
    call require(abs(real(v%value,real128)-truth)<=real(v%error_allowance,real128),'independent128 point envelope')
    call require(deriv>=real(lo,real128).and.deriv<=real(hi,real128),'independent128 derivative bounds')
    if(j==0.or.j==4)then
      call evaluate_material_age_cache(full,1_int64,2_int64,3_int64,4_int64,1,1_int64,t,w,20000)
      call require(w%valid.and.transfer(v%value,0_int64)==transfer(w%value,0_int64),'original endpoint words')
    endif
  enddo
  call build_material_age_cache(ages,weights,1d0,1d0+2d0**(-20),.5d0,2d-15, &
    1_int64,2_int64,3_int64,4_int64,1,1_int64,failed,bad,cap,1d-16,.true.)
  call require(bad%valid.and.bad%work_used==cap,'exact construction budget')
  call build_material_age_cache(ages,weights,1d0,1d0+2d0**(-20),.5d0,2d-15, &
    1_int64,2_int64,3_int64,4_int64,1,1_int64,failed,bad,cap-1,1d-16,.true.)
  call require(.not.bad%valid.and..not.failed%ready().and.bad%status==2.and.bad%work_used==cap,'one below atomic refusal')
  call build_material_age_cache(ages,weights,1d0,1d0+2d0**(-20),.5d0,2d-15, &
    1_int64,2_int64,3_int64,4_int64,1,1_int64,failed,bad,positive_roots_only=.true.)
  call require(.not.bad%valid.and..not.failed%ready(),'value-only staging unsupported')
  call evaluate_material_age_cache(roots,1_int64,2_int64,99_int64,4_int64,1,1_int64,1d0,v,20)
  call require(.not.v%valid,'wrong owner refuses')
  call evaluate_material_age_cache(roots,1_int64,2_int64,3_int64,4_int64,1,1_int64,2d0,v,20)
  call require(.not.v%valid,'outside horizon refuses')
  seed=roots
  failed=seed
  call complete_material_age_cache(failed,bad,0)
  call require(.not.bad%valid.and.bad%status==2.and.bad%work_used==1.and.failed%ready(),'zero completion budget retains seed')
  call complete_material_age_cache(roots,completed,20000)
  call require(completed%valid.and.completed%degree==f%degree,'original polynomial completed')
  call require(r%work_used+completed%work_used==f%work_used+size(ages),'only fresh completion revisits added')
  do j=0,20
    t=1d0+real(j,real64)*2d0**(-20)/20
    call evaluate_material_age_cache(roots,1_int64,2_int64,3_int64,4_int64,1,1_int64,t,v,20000)
    call evaluate_material_age_cache(full,1_int64,2_int64,3_int64,4_int64,1,1_int64,t,w,20000)
    call require(v%valid.and.w%valid,'both completed point queries')
    call require(all(transfer([v%value,v%lower,v%upper,v%error_allowance],[0_int64],4)== &
      transfer([w%value,w%lower,w%upper,w%error_allowance],[0_int64],4)),'all point and error words unchanged')
    call evaluate_material_age_cache_mean(roots,1_int64,2_int64,3_int64,4_int64,1,1_int64,1d0+2d0**(-20),1d0+2d0**(-20)-t,v,20000)
    call evaluate_material_age_cache_mean(full,1_int64,2_int64,3_int64,4_int64,1,1_int64,1d0+2d0**(-20),1d0+2d0**(-20)-t,w,20000)
    call require(v%valid.and.w%valid,'both completed means')
    call require(all(transfer([v%value,v%lower,v%upper,v%error_allowance],[0_int64],4)== &
      transfer([w%value,w%lower,w%upper,w%error_allowance],[0_int64],4)),'all mean and error words unchanged')
  enddo
  failed=seed
  call complete_material_age_cache(failed,bad,completed%work_used)
  call require(bad%valid.and.bad%work_used==completed%work_used,'exact completion budget')
  failed=seed
  call complete_material_age_cache(failed,bad,completed%work_used-1)
  call require(.not.bad%valid.and.bad%status==2.and.bad%work_used==completed%work_used.and.failed%ready(), &
    'onebelow completion refusal retains original bound seed')
  call evaluate_material_age_cache(failed,1_int64,2_int64,3_int64,4_int64,1,1_int64,1d0+2d0**(-21),v,20000)
  call evaluate_material_age_cache(seed,1_int64,2_int64,3_int64,4_int64,1,1_int64,1d0+2d0**(-21),w,20000)
  call require(v%valid.and.w%valid.and.transfer(v%value,0_int64)==transfer(w%value,0_int64),'refused promotion atomic')
  failed=full
  call complete_material_age_cache(failed,bad,20000)
  call require(.not.bad%valid.and.bad%work_used==0,'already full completion unsupported')
  write(*,*)'INCREMENTAL_ROOTS_UNIT_PASS',r%work_used,completed%work_used,f%work_used
contains
  subroutine require(condition,label)
    logical,intent(in)::condition
    character(*),intent(in)::label
    if(.not.condition)then
      write(*,*)'BOUND_ROOTS_UNIT_FAIL ',label
      error stop 1
    endif
  end subroutine
end program
