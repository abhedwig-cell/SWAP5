subroutine macro_replay_dump(tag,flux)
use MOD_macropore,only:NumDm,ICpBtDm,VlMpDmCp,WaUnMpDmCp,FlEndSrpEvt,ThtSrpRefDmCp,SorpDmCp,TimAbsCumDmCp, &
 VlMpDyCp,SubsidCp,FrMpWalWet,ICpBtDmPot,ICpTpWaSrDm,ZWaLevDm,ZBtDm,VlMpDm,VlMp,ArMpTp,ArMpTpDm, &
 ArMpSs,KsMpSs,FrArMtrx,WaSrMp,WaSrMpDm,WaUnMpDm,WaUnsat,QOutMtxSatDmCp,QOutMtxUnsDmCp, &
 QInMtxSatDmCp,QInIntSatDmCp,QInTopLatDm,QInTopVrtDm,QExcMpMtx
use MOD_grid,only:numnod
use variables,only:h,theta,gwl,pond,qrot,volact
implicit none
character(*),intent(in)::tag
logical,intent(in)::flux
integer::u
open(newunit=u,file='replay_'//tag//'_physical.bin',access='stream',form='unformatted',status='replace')
write(u)numnod,NumDm
@PHYSICAL_WRITES@
close(u)
open(newunit=u,file='replay_'//tag//'_matrix.bin',access='stream',form='unformatted',status='replace')
write(u)h(1:numnod),theta(1:numnod),gwl,pond
close(u)
if(flux)then
 open(newunit=u,file='replay_'//tag//'_flux.bin',access='stream',form='unformatted',status='replace')
 write(u)QOutMtxSatDmCp(1:NumDm,1:numnod),QOutMtxUnsDmCp(1:NumDm,1:numnod), &
 QInMtxSatDmCp(1:NumDm,1:numnod),QInIntSatDmCp(1:NumDm,1:numnod),QInTopLatDm(1:NumDm),QInTopVrtDm(1:NumDm), &
 QExcMpMtx(1:numnod),qrot(1:numnod),volact
 close(u)
end if
end subroutine

subroutine macro_replay_event(stage)
use variables,only:t1900,dt,fldecdt,numbit
use MOD_swap_mp,only:FlDecMpRat,IDecMpRat
use MOD_macropore,only:FrReduQ
implicit none
integer,intent(in)::stage
logical,save::ready=.false.,direct=.false.
character(20)::mode
integer,save::u=0
if(abs(t1900-35860.051999999996d0)>1d-10)return
if(stage==0)then
 if(ready.or.dt/=2d-3)return
 ready=.true.;call get_environment_variable('MACRO_REPLAY_MODE',mode)
 direct=trim(mode)=='DIRECT'
 open(newunit=u,file='replay_events.txt',status='replace')
 call macro_replay_dump('begin',.false.)
 write(u,*)stage,t1900,dt,numbit,fldecdt,FlDecMpRat,FrReduQ,IDecMpRat,direct
 if(direct)then
  fldecdt=.true.;call TimeControl(5)
  call macro_replay_dump('restored',.false.)
 end if
 return
end if
if(.not.ready)return
! Retain the first smaller proposal separately; later retries must not overwrite it.
if(abs(dt-2d-3/3d0)<1d-16)then
 if(stage==1)call macro_replay_dump('firstsmall_begin',.false.)
 if(stage==2)call macro_replay_dump('firstsmall_return',.true.)
 if(stage==3)call macro_replay_dump('firstsmall_restored',.false.)
end if
if(stage==3.and.dt==2d-3)call macro_replay_dump('large_restored',.false.)
write(u,*)stage,t1900,dt,numbit,fldecdt,FlDecMpRat,FrReduQ,IDecMpRat,direct
if(stage==1.and.dt<2d-3)call macro_replay_dump('small_begin',.false.)
if(stage==2)then
 if(dt==2d-3)then
  call macro_replay_dump('rejected',.true.)
 else
  call macro_replay_dump('small_return',.true.)
 end if
end if
if(stage==3)call macro_replay_dump('restored',.false.)
if(stage==4)call macro_replay_dump('committed',.true.)
end subroutine

subroutine macro_replay_active45()
use MOD_grid,only:numnod
use MOD_macropore,only:NumDm,QOutMtxUnsDmCp,ICpTpPerZon,ICpBtPerZon
use variables,only:h,t1900,dt,numbit,pegwl
implicit none
integer,save::u=0
integer::top,bottom,kind,i,d,active
real(8)::level,valid,q
if(abs(t1900-35860.051999999996d0)>1d-10)return
call macro_effective_flow_zone(2,top,bottom,level,kind,valid)
active=0;q=0d0
if(valid==1d0.and.kind==2)then
 do i=max(1,top),min(numnod,bottom)
  if(h(i)>=0d0)cycle
  do d=1,NumDm
   if(QOutMtxUnsDmCp(d,i)>0d0)then
    active=active+1;q=q+QOutMtxUnsDmCp(d,i)
   end if
  end do
 end do
end if
if(u==0)open(newunit=u,file='replay_active45.txt',status='replace')
write(u,*)t1900,dt,numbit,top,bottom,kind,valid,active,q,ICpTpPerZon,ICpBtPerZon,pegwl
flush(u)
end subroutine
