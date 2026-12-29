! Linked observer: every root and integral equation executes its original object.
module shared_slice16_probe
 use iso_fortran_env,only:int8,int64,real64
 use iso_c_binding,only:c_int64_t
 use MOD_arrays,only:macp
 use MOD_grid,only:numnod
 use MOD_re_global
 use MOD_rootextraction,only:RootExtraction
 use MOD_integral,only:integral
 use MOD_integral_global,only:ialpwet_day,ialpdry_day,inqredrot_day
 use MOD_meteo,only:ptra
 use MOD_cropdevelopment,only:swdmi2rd
 use plant_interface,only:fl_cropemergence,rd,noddrz,sw_drought
 use variables,only:h,qrot,dt
 implicit none
 interface
  function compact_current_rss14()bind(C)result(value)
   import c_int64_t
   integer(c_int64_t)::value
  end function
 end interface
contains
subroutine rollback16()
 call hps_mod_re_global_rollback()
 call hps_mod_re_global_capture()
end subroutine
 subroutine seed_gate16()
 use private_process_state10,only:private_apply,private_write,private_capture,private_rollback,private_read
 use plant_interface,only:hps_plant_interface_write
 integer::u,n,m,plant_bytes,root_bytes
 integer(int8),allocatable::actual(:),expected(:)
 character(40)::mode
 logical::ok
 ! Test-only explicit boundary: task1 stages the original native owners. Apply
 ! once here, then terminate in observe16 before any future SWAP TimeControl.
 call private_apply(.true.)
 open(newunit=u,file='actual-private16.bin',status='replace',access='stream',form='unformatted')
 call private_write(u);inquire(unit=u,size=n);allocate(actual(n));read(u,pos=1)actual;close(u)
 open(newunit=u,file='seed-private16.bin',status='old',access='stream',form='unformatted')
 inquire(unit=u,size=m);allocate(expected(m));read(u)expected;close(u)
 call require16(n==m,'native staged full private image length')
 call require16(all(actual==expected),'entire retained private image restored before any probe physics')
 call private_capture()
 fl_cropemergence=.not.fl_cropemergence;alpwetnoddrz=alpwetnoddrz+0.125d0
 call private_rollback()
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call private_write(u);inquire(unit=u,size=m)
 call require16(m==size(expected),'global rollback fullprivate size exact')
 read(u,pos=1)actual;close(u)
 call require16(all(actual==expected),'global capture dirty plant root rollback fullprivate exact')
 print *,'SHARED_SLICE16_GLOBAL_CAPTURE_DIRTY_ROLLBACK_EXACT_PASS'
 call get_environment_variable('SHARED_SLICE16_CONTEXT_MODE',mode)
 if(trim(mode)=='apply'.or.trim(mode)=='rollback')then
  if(trim(mode)=='apply')then
   open(newunit=u,file='seed-private16.bin',status='old',access='stream',form='unformatted')
   call private_read(u,ok);close(u);call require16(ok,'real complete global staged read')
  else
   call private_capture()
  endif
  fl_cropemergence=.not.fl_cropemergence;alpwetnoddrz=alpwetnoddrz+0.25d0
#ifdef SHARED_SLICE16
  ! Keep real geometry and thermal context valid: only the root snapshot's
  ! diagnostic extent metadata is malformed, so its specific guard must fire.
  if(trim(mode)=='apply')then
   hps_pending%hps_extent=numnod-1
  else
   hps_origin%hps_extent=numnod-1
  endif
  call require16(hps_mod_re_global_live_ready(),'live root geometry/tails remain valid for metadata refusal')
#else
  error stop 'projected metadata control not applicable to old reference'
#endif
  print *,'SHARED_SLICE16_NEGATIVE_BEGIN ',trim(mode)
  if(trim(mode)=='apply')then
   call private_apply(.true.)
  else
   call private_rollback()
  endif
  error stop 'invalid root snapshot extent reached end instead of production refusal'
 endif
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call hps_plant_interface_write(u);inquire(unit=u,size=plant_bytes);close(u)
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call hps_mod_re_global_write(u);inquire(unit=u,size=root_bytes);close(u)
 print *,'SHARED_SLICE16_AUTHENTIC_PRIVATE_AND_ROOT_OFFSET',n,72+plant_bytes,root_bytes,numnod
 end subroutine
 subroutine require16(ok,message)
 logical,intent(in)::ok
 character(*),intent(in)::message
 if(.not.ok)then
  print *,'SHARED_SLICE16_FAILURE ',message
  error stop 16
 endif
 end subroutine
 subroutine image16(bytes)
 integer(int8),allocatable,intent(out)::bytes(:)
 integer::u,n
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 call hps_mod_re_global_write(u);inquire(unit=u,size=n)
 allocate(bytes(n));read(u,pos=1)bytes;close(u)
 end subroutine
 subroutine save16(name)
 character(*),intent(in)::name
 integer(int8),allocatable::bytes(:)
 integer::u
 call image16(bytes)
 open(newunit=u,file=name,status='replace',access='stream',form='unformatted')
 write(u)numnod,bytes;close(u)
 open(newunit=u,file=trim(name)//'.logical',status='replace',access='stream',form='unformatted')
 write(u)numnod,qrosum,qredwetsum,qreddrysum,qredsolsum,qredfrssum,alpwetnoddrz,alpdrynodrtz
 write(u)hroot(:numnod),mflux(:numnod),mroot(:numnod),qpotrot(:numnod),qredwet(:numnod), &
  qreddry(:numnod),qredsol(:numnod),qredfrs(:numnod),qredrwu(:numnod)
 call heap16(u,alpwet);call heap16(u,alpsol);call heap16(u,alpfrs)
 call heap16(u,alpdry);call heap16(u,alptot);close(u)
 end subroutine
 subroutine heap16(u,value)
 integer,intent(in)::u
 real(real64),allocatable,intent(in)::value(:)
 write(u)allocated(value)
 if(allocated(value))write(u)lbound(value),ubound(value),value
 end subroutine
 subroutine consumers16(label,zero_history,answer,keep_stress,zero_component)
 character(*),intent(in)::label
 logical,intent(in)::zero_history
 real(real64),intent(out)::answer(3)
 logical,intent(in),optional::keep_stress
 integer,intent(in),optional::zero_component
 logical::preserve_stress
 preserve_stress=.false.
 if(present(keep_stress))preserve_stress=keep_stress
 if(zero_history)then
  if(.not.preserve_stress)then
   if(present(zero_component))then
    if(zero_component==1)alpwetnoddrz=0d0
    if(zero_component==2)alpdrynodrtz=0d0
   else
    alpwetnoddrz=0d0;alpdrynodrtz=0d0
   endif
  endif
  qredwet=0d0;qreddry=0d0;qredsol=0d0;qredfrs=0d0
 endif
 ialpwet_day=0d0;ialpdry_day=0d0;inqredrot_day=0d0
 call integral(3)
 answer=[ialpwet_day,ialpdry_day,sum(inqredrot_day(:numnod))]
 print *,'SHARED_SLICE16_ORIGINAL_CONSUMER ',label,answer
 end subroutine
 subroutine observe16()
 type(hps_state_t),allocatable::population(:)
 integer(int8),allocatable::origin(:),restored(:),a(:),b(:)
 real(real64),allocatable::heads(:),public_root(:),wet(:),dry(:),sol(:),frs(:)
 real(real64)::demand,depth,stress(2),answer(3),negative(3),old_tail
 integer::u,n,saved_n
 integer::i,population_count
 integer::original_swdmi2rd
 integer(int64)::rss_before,rss_after,owner_bytes
 character(40)::word
 logical::emerged,ok
 call require16(fl_cropemergence.and.rd>0d0.and.sw_drought==1,'actual evolved Feddes crop required')
 heads=h;public_root=qrot;demand=ptra;depth=rd;emerged=fl_cropemergence
 original_swdmi2rd=swdmi2rd
 call require16(original_swdmi2rd/=2,'actual original Grass diagnostic crop gate is disabled')
 ! The native task1 boundary precedes TimeControl. Supply an explicit common
 ! process-observer integration duration; this is not an accepted water step.
 dt=1d0/64d0
 print *,'SHARED_SLICE16_MANUFACTURED_PROCESS_DURATION',dt
 ! The actual Grass input leaves this diagnostic crop-consumer gate disabled.
 ! Select it only inside this process experiment, after retained-state equality.
 swdmi2rd=2
 print *,'SHARED_SLICE16_MANUFACTURED_CROP_HISTORY_GATE',original_swdmi2rd,swdmi2rd
 call image16(origin)
 call hps_mod_re_global_capture()
 ! Manufactured drought forcing, evaluated by the genuine original owner.
 h(:numnod)=-2500d0;ptra=max(demand,0.2d0)
 call RootExtraction(2)
 stress=[alpwetnoddrz,alpdrynodrtz]
 call require16(all(stress>0d0).and.stress(1)/=stress(2),'both actual histories positive and unequal')
 call image16(a);call hps_mod_re_global_capture()
 population_count=128;call get_environment_variable('SHARED_SLICE16_POPULATION',word)
 if(len_trim(word)>0)read(word,*)population_count
 call require16(population_count>=1.and.population_count<=4096,'bounded root-owner population')
 owner_bytes=int(storage_size(hps_origin),int64)/8_int64
#ifdef SHARED_SLICE16
 owner_bytes=hps_mod_re_global_payload_bytes()
#endif
 rss_before=compact_current_rss14();allocate(population(population_count))
 do i=1,population_count
  population(i)=hps_origin
 enddo
 rss_after=compact_current_rss14()
 print *,'SHARED_SLICE16_OWNER_POPULATION_BYTES_RSS',population_count,owner_bytes, &
  owner_bytes*population_count,rss_before,rss_after
 deallocate(population)
 ptra=0d0;call RootExtraction(2)
 call require16(all([alpwetnoddrz,alpdrynodrtz]==stress),'zero demand retains both stress histories')
 call consumers16('zero-demand-retained',.false.,answer)
 call consumers16('zero-demand-only-wet-zero',.true.,negative,zero_component=1)
 call require16(answer(1)/=negative(1).and.answer(2)==negative(2),'wet history independent actual integral discriminator')
 call rollback16();ptra=0d0;call RootExtraction(2)
 call consumers16('zero-demand-only-dry-zero',.true.,negative,zero_component=2)
 call require16(answer(2)/=negative(2).and.answer(1)==negative(1),'dry history independent actual integral discriminator')
 call rollback16();ptra=0d0;call RootExtraction(2)
 call consumers16('zero-demand-zeroed-negative',.true.,negative)
 call require16(any(answer/=negative),'zero reconstructed stress must change actual integral')
 call rollback16()
 rd=0d0;call RootExtraction(2)
 call require16(all([alpwetnoddrz,alpdrynodrtz]==stress),'no roots retains both stress histories')
 call consumers16('no-roots-retained',.false.,answer)
 call consumers16('no-roots-zeroed-negative',.true.,negative)
 call require16(any(answer/=negative),'no roots history reaches actual integral')
 rd=depth;ptra=max(demand,0.2d0);call rollback16()
 wet=qredwet;dry=qreddry;sol=qredsol;frs=qredfrs
 call require16(sum(abs(wet(:numnod)))+sum(abs(dry(:numnod)))+ &
  sum(abs(sol(:numnod)))+sum(abs(frs(:numnod)))>0d0,'nonvacuous real reduction history')
 fl_cropemergence=.false.;call RootExtraction(2)
 call require16(all(qredwet==wet).and.all(qreddry==dry).and.all(qredsol==sol).and.all(qredfrs==frs), &
  'nonemerged exit retains all four reduction arrays')
 call consumers16('nonemerged-retained',.false.,answer)
 call consumers16('nonemerged-zeroed-negative',.true.,negative,keep_stress=.true.)
 call require16(answer(3)/=negative(3),'nonemerged reduction arrays reach actual integral independently of stress')
 ! A/B/A restore: the dirty live owner must not veto an accepted origin.
 fl_cropemergence=emerged;rd=depth
 call rollback16();call image16(b)
 call require16(size(a)==size(b),'rollback shape')
 call require16(all(a==b),'rollback all21 fields exact')
 h(:numnod)=-2500d0;ptra=0.3d0;call RootExtraction(2)
 call rollback16();call image16(b)
 call require16(all(a==b),'A B A full owner exact')
#ifdef SHARED_SLICE16
 call require16(hps_mod_re_global_live_ready(),'valid active owner')
 saved_n=numnod;numnod=0
 call require16(.not.hps_mod_re_global_origin_ready(),'wrong N origin refused')
 numnod=saved_n
 if(numnod<macp)then
  old_tail=qredwet(numnod+1)
  qredwet(numnod+1)=1d0
  call require16(.not.hps_mod_re_global_live_ready(),'nonzero omitted tail refused')
  call require16(hps_mod_re_global_origin_ready(),'dirty tail does not invalidate saved origin')
  call rollback16()
  qredwet(numnod+1)=transfer(int(z'8000000000000000',int64),0d0)
  call require16(.not.hps_mod_re_global_live_ready(),'negative zero omitted tail refused')
  call rollback16()
  call require16(transfer(qredwet(numnod+1),0_int64)==0_int64,'rollback positive zero tail bits')
  qredwet(numnod+1)=transfer(int(z'7ff8000000000001',int64),0d0)
  call require16(.not.hps_mod_re_global_live_ready(),'NaN omitted tail refused by bits')
  call rollback16()
 endif
 print *,'SHARED_SLICE16_ACTUAL_PAYLOAD_BYTES',hps_mod_re_global_payload_bytes()
#endif
 call image16(a)
#ifdef SHARED_SLICE16
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 write(u)a;rewind(u);saved_n=numnod;numnod=max(1,saved_n-1)
 call hps_mod_re_global_read(u,ok);close(u);numnod=saved_n
 call require16(.not.ok,'wrong extent staged image refused')
 call image16(b);call require16(all(a==b),'wrong extent preserves accepted live owner')
#endif
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 n=max(0,size(a)-1);write(u)a(:n);rewind(u)
 call hps_mod_re_global_read(u,ok);close(u)
 call require16(.not.ok,'truncated staged root image refused')
 call image16(b);call require16(all(a==b),'truncated read live owner atomic')
 call save16('root-owner16.bin')
 ! A real next root evaluation after rollback, with the original input fields.
 h=heads;ptra=demand;rd=depth;fl_cropemergence=emerged;qrot=public_root
 swdmi2rd=original_swdmi2rd
 print *,'SHARED_SLICE16_RESTORED_ORIGINAL_CROP_HISTORY_GATE',swdmi2rd
 call RootExtraction(2);call consumers16('next-original-root-process',.false.,answer)
 call save16('root-next16.bin')
 print *,'SHARED_SLICE16_REAL_ROOT_HISTORY_ROLLBACK_CONSUMERS_PASS'
 ! This observer terminates its test process: integral has intentionally consumed
 ! several manufactured alternatives. It must not publish that diagnostic run.
 stop 100
 end subroutine
end module
