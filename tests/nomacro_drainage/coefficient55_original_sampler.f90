! Source-exact SWAP initialization and constitutive observations; no dynamic task.
program coefficient55_original_sampler
use ieee_arithmetic,only:ieee_is_finite
use MOD_arrays,only:fillen
use MOD_swap_base,only:swmacro,swtill
use MOD_grid,only:numnod,numlay,layer
use MOD_MvG,only:swsophy,fl_use_tables,n_entries,paramvg,watcon,moiscap,hconduc,dhconduc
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
real(8)::first,last,head,w,c,k,dk
integer::lay,node,j
character(len=fillen)::filename
filename='swap.swp';first=0d0;last=0d0
call SWAP(0,1,first,last,swp_file=filename)
if(swmacro/=0.or.swtill/=0)error stop 'Expected inactive macro and tillage'
write(*,'(a,3(1x,i0),1x,l1)')'COEFFICIENT55_INITIALIZED',swsophy,numnod,numlay,fl_use_tables
if(fl_use_tables)write(*,'(a,1x,i0)')'COEFFICIENT55_TABLE_ENTRIES',n_entries
do lay=1,numlay
 node=0
 do j=1,numnod
  if(layer(j)==lay)then
   node=j;exit
  end if
 end do
 if(node==0)error stop 'Unrepresented original horizon'
 write(*,'(a,1x,i0,9(1x,es25.17e3))')'COEFFICIENT55_SCALARS',lay,paramvg(1:9,lay)
 ! Bins follow the literal original coefficient lookup: 1+int(100*|h|),
 ! or 101+int(100*log10(|h|)). Include the upper endpoint of bin1000.
 do j=0,1000
  if(j<100)then
   head=-real(j,8)/100d0
  else
   head=-10d0**(real(j-100,8)/100d0)
  end if
  w=watcon(node,head);c=moiscap(node,head)
  k=hconduc(node,head,w,1d0);dk=dhconduc(node,head,w,c,1d0)
  if(.not.all(ieee_is_finite([head,w,c,k,dk])))error stop 'Nonfinite original constitutive sample'
  write(*,'(a,2(1x,i0),6(1x,es25.17e3))')'COEFFICIENT55_SAMPLE',lay,j,head,w,c,k,dk,1d0
 end do
end do
write(*,'(a)')'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED'
end program
