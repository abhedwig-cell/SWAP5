! Qualification-only wrapper. Original rejection/reset logic remains the owner.
subroutine science07_headcalc() bind(C,name='__wrap_headcalc_')
 use iso_fortran_env,only:int8
 use MOD_grid,only:numnod
 use MOD_swap_base,only:swmacro
 use MOD_macropore,only:hybrid_macro_checkpoint
 use plant_interface,only:sicact
 use variables,only:h,theta,hm1,thetm1,gwl,gwlm1,pond,pondm1,k,kmean,dt,maxit,fldecdt,numbit,t1900,dtold
 implicit none
 interface
  subroutine original_headcalc() bind(C,name='__real_headcalc_')
  end subroutine
 end interface
 logical,save::configured=.false.,force=.false.,done=.false.
 character(len=8)::mode
 character(len=80)::before_name,after_name
 integer,save::attempt=0
 integer::oldmax,u,bytes0,bytes1,changed,rename_status
 integer(int8),allocatable::before(:),after(:)
 real(8)::head0(numnod),water0(numnod),conductivity0(numnod),canopy,oldstep
 real(8)::level0,pond0
 if(.not.configured)then
  call get_environment_variable('SWAP5_SCIENCE07_FORCE',mode)
  force=trim(mode)=='1';configured=.true.
 end if
 if(.not.force.or.done)then
  call original_headcalc();return
 end if
 if(swmacro/=0)error stop 'Science07 requires inactive macropores'
 head0=h(1:numnod);water0=theta(1:numnod);conductivity0=k(1:numnod)
 level0=gwl;pond0=pond;canopy=sicact;oldstep=dtold
 attempt=attempt+1
 write(before_name,'(a,i0,a)')'science07-before-',attempt,'.bin'
 write(after_name,'(a,i0,a)')'science07-after-',attempt,'.bin'
 call hybrid_macro_checkpoint(.false.,t1900,oldstep,canopy)
 call rename('macro.bin',trim(before_name),rename_status)
 if(rename_status/=0)error stop 'Science07 before snapshot move failed'
 inquire(file=trim(before_name),size=bytes0);allocate(before(bytes0))
 open(newunit=u,file=trim(before_name),access='stream',form='unformatted',status='old',action='read');read(u)before;close(u)
 oldmax=maxit;maxit=1
 call original_headcalc()
 maxit=oldmax
 ! A real Newton exhaustion is mandatory. A converged one-iteration attempt
 ! does not count as refusal; try the next actual original call instead.
 if(.not.fldecdt)return
 done=.true.;canopy=sicact;oldstep=dtold
 call hybrid_macro_checkpoint(.false.,t1900,oldstep,canopy)
 call rename('macro.bin',trim(after_name),rename_status)
 if(rename_status/=0)error stop 'Science07 after snapshot move failed'
 inquire(file=trim(after_name),size=bytes1);allocate(after(bytes1))
 open(newunit=u,file=trim(after_name),access='stream',form='unformatted',status='old',action='read');read(u)after;close(u)
 changed=-1
 if(bytes0==bytes1)changed=count(before/=after)
 open(newunit=u,file='science07-inner-rollback.txt',status='new',action='write')
 write(u,'(a,1x,*(g0,1x))')'INNER_ROLLBACK',t1900,dt,numbit,bytes0,bytes1,changed, &
  all(h(1:numnod)==head0),all(theta(1:numnod)==water0),gwl==level0,pond==pond0, &
  maxval(abs(k(1:numnod)-conductivity0)),all(h(1:numnod)==hm1(1:numnod)), &
  all(theta(1:numnod)==thetm1(1:numnod)),gwl==gwlm1,pond==pondm1
 close(u)
end subroutine
