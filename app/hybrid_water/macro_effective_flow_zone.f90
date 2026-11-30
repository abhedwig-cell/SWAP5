! Ephemeral SATFLOW contact selection. Independent perched classification is untouched.
subroutine macro_effective_flow_zone(task,top,bottom,lev,kind,valid)
use MOD_arrays,only:macp
use MOD_grid,only:numnod,z,dz
use MOD_macropore,only:ICpTpSatZon,ICpTpPerZon,ICpBtPerZon
use MOD_swap_mp,only:CritUndSatVol
use variables,only:h,theta,thetas,pond,pegwl,t1900,dt
implicit none
integer,intent(in)::task
integer,intent(out)::top,bottom,kind
real(8),intent(out)::lev,valid
integer,save::cached_top=0,cached_bottom=-1,cached_kind=0
real(8),save::cached_level=999d0,clock=0d0,step=0d0,heads(macp),moisture(macp)
logical,save::ready=.false.
integer::i,j,lo,hi,node,seek
real(8)::gap,level,air
logical::saturated,found_wet
top=0;bottom=-1;kind=0;lev=999d0;valid=0d0
if(task==1)then
 ready=.false.;cached_top=ICpTpPerZon;cached_bottom=ICpBtPerZon;cached_level=pegwl;cached_kind=0
 if(ICpBtPerZon>=ICpTpPerZon.and.ICpTpPerZon>0.and.pegwl<990d0)then
  cached_kind=1
 else if(ICpTpSatZon>1.and.ICpTpSatZon<=numnod)then
  i=ICpTpSatZon-1;gap=0d0
  do while(i>0)
   if(h(i)>=0d0)exit
   gap=gap+max(0d0,thetas(i)-theta(i))*dz(i)
   i=i-1
  end do
  if(i>0)then
   ! The independent classifier already rejected this as a distinct perched zone.
   ! Its positive-pressure matrix block still has SATFLOW contact; do not drop it.
   if(gap>CritUndSatVol-1d-8)return
   cached_bottom=i
   ! Original bottom-interface NODLEV convention, including its partial cell.
   j=i+1
   if(j<=numnod.and.h(j)<0d0)then
    level=z(j)+h(j)/(h(j)-h(i))*(z(i)-z(j))
    if(level<z(i)-.5d0*dz(i))cached_bottom=j
   end if
   ! Apply the original WATERTABLE search also within this connected region.
   ! Small air pockets inside it do not terminate the saturated contact domain.
   node=i;saturated=.true.
   do while(saturated.and.node>1)
    node=node-1
    if(h(node)<0d0)then
     air=0d0;found_wet=.false.;seek=node
     do while(air<CritUndSatVol.and..not.found_wet.and.seek>0)
      air=air+max(0d0,thetas(seek)-theta(seek))*dz(seek)
      if(h(seek)>-1d-7)found_wet=.true.
      seek=seek-1
     end do
     if(seek==0.or.air>CritUndSatVol-1d-8)then
      saturated=.false.
     else if(found_wet)then
      node=seek+1
     end if
    end if
   end do
   if(saturated)then
    cached_top=1
    if(pond<1d-8)then
     cached_level=min(z(1)+h(1),pond)
    else
     cached_level=pond
    end if
   else
    hi=node;lo=node+1
    if(h(lo)>=0d0)then
     level=z(lo)+h(lo)/(h(lo)-h(hi))*(z(hi)-z(lo))
    else
     level=min(z(hi),max(z(hi)-.5d0*dz(hi),z(hi)-.5d0*dz(hi)-h(hi)))
    end if
    j=max(node-2,1)
    do while(z(j)-.5d0*dz(j)>level.and.j<numnod)
     j=j+1
    end do
    cached_top=j
    cached_level=level
   end if
   cached_kind=2
  end if
 end if
 clock=t1900;step=dt;heads(1:numnod)=h(1:numnod);moisture(1:numnod)=theta(1:numnod)
 ready=.true.
else if(task/=2)then
 return
end if
if(.not.ready.or.clock/=t1900.or.step/=dt)return
if(any(heads(1:numnod)/=h(1:numnod)).or.any(moisture(1:numnod)/=theta(1:numnod)))return
top=cached_top;bottom=cached_bottom;lev=cached_level;kind=cached_kind;valid=1d0
end subroutine

! Correction to the original native matrix tangent, not to the physical residual.
subroutine macro_matrix_tangent_correction(n,diag,valid)
use MOD_grid,only:dz,disnod
use MOD_top,only:ftoph,macro_top_final_pond_gradient
use MOD_swap_mp,only:FrArMtrx
use MOD_MvG,only:moiscap
use variables,only:h,theta,thetas,dt,kmean
implicit none
integer,intent(in)::n
real(8),intent(out)::diag(n),valid
integer::i
real(8)::dp,pvalid
diag=0d0;valid=0d0
do i=1,n
 ! WATCON is exactly constant at positive pressure in this donor. MOISCAP's
 ! positive minimum is a numerical regularizer, not d(theta)/dh there.
 if(h(i)>=0d0.and.theta(i)==thetas(i))diag(i)=-moiscap(i,h(i))*FrArMtrx(i)*dz(i)/dt
end do
if(ftoph)then
 call macro_top_final_pond_gradient(dp,pvalid)
 if(pvalid/=1d0)return
 diag(1)=diag(1)-kmean(1)/disnod(1)*dp
end if
valid=1d0
end subroutine
