program mean7_constituents61_real_sorption_component
use ieee_arithmetic,only:ieee_is_finite
use MOD_arrays,only:fillen
use MOD_grid,only:numnod,layer,dz
use MOD_swap_base,only:swmacro,swsolu,swtill
use MOD_solute,only:solute,cml,cmsy,sampro,dectot
use MOD_texture_orgmat,only:bdens
use MOD_meteo,only:nraidt
use MOD_irrigation,only:nird
use MOD_drain,only:qdra,qdrtot
use variables,only:dt,theta,q,qrot,qtop,qbot,pond,flzerointr,flzerocumu
use swap_exchange,only:swap_input,swap_output
implicit none
interface
subroutine SWAP(iCaller,iTask,tstart_in,tend_in,swp_file,outfile,toswap,fromswap)
use MOD_arrays,only:fillen
use swap_exchange,only:swap_input,swap_output
integer,intent(in)::iCaller,iTask
real(8),intent(inout)::tstart_in,tend_in
character(len=fillen),intent(in),optional::swp_file,outfile
type(swap_input),intent(in),optional::toswap
type(swap_output),intent(out),optional::fromswap
end subroutine
end interface
real(8)::first,last
integer::i
character(len=fillen)::filename
filename='swap.swp';first=0d0;last=0d0
call SWAP(0,1,first,last,swp_file=filename)
if(swmacro/=0.or.swtill/=0.or.swsolu/=1.or.numnod/=34)error stop 'Foreign actual CDE component domain'
do i=1,numnod
 write(*,'(a,1x,i0,6(1x,es25.17e3))')'MEAN7_CDE61_INVERSE_BEFORE',i,theta(i),cml(i),cmsy(i),dz(i),bdens(layer(i)),sampro
end do
! Keep conserved CMSY fixed while supplying a deliberately perturbed numerical
! concentration guess. This is a process contract trial, never accepted state.
cml(1:numnod)=1.01d0*cml(1:numnod)
dt=1d-3;q=0d0;qrot=0d0;qtop=0d0;qbot=0d0;pond=0d0
qdra=0d0;qdrtot=0d0;nraidt=0d0;nird=0d0
flzerointr=.true.;flzerocumu=.true.
call solute(2)
if(.not.all(ieee_is_finite(cml(1:numnod))))error stop 'Nonfinite returned CDE concentration'
do i=1,numnod
 write(*,'(a,1x,i0,6(1x,es25.17e3))')'MEAN7_CDE61_INVERSE_AFTER',i,theta(i),cml(i),cmsy(i),dz(i),bdens(layer(i)),sampro
end do
write(*,'(a,2(1x,es25.17e3))')'MEAN7_CDE61_REAL_ORIGINAL_PROCESS_COMPLETED',sampro,dectot
write(*,'(a)')'NO_DYNAMIC_SWAP_TASK_OR_FULL_MODEL_PERIOD_EXECUTED'
end program
