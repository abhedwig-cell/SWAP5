"""D1: read-only complete linear/trial dossier at the first original day66 refusal.

No extra residual evaluation or altered direction, step, criterion or physical law.
Dense matrices are assembled from the same guarded terms used by jac37_solve;
eligibility and J*direction-F are retained to audit that reconstruction.
"""
from donor_sources import replace
def render_head(source):
 s=source.replace('\r\n','\n')
 s=replace(s,'         call solve_stock_gradient()',
     '         call solve_stock_gradient()\n         call observe_dossier46(1)')
 s=replace(s,'         if (sump < sumold .OR. Fmax < CritDevBalCp) goto 1',
     '         call observe_dossier46(2)\n         if (sump < sumold .OR. Fmax < CritDevBalCp) goto 1')
 routine='''
   subroutine observe_dossier46(stage)
      use MOD_arrays,only:madm
      use MOD_macropore,only:NumDm,ICpTpSatZon,ICpTpPerZon,ICpBtPerZon, &
         QInIntSatDmCp,QInMtxSatDmCp,QOutMtxSatDmCp,QOutMtxUnsDmCp,WaSrMpDm, &
         ThtSrpRefDmCp,TimAbsCumDmCp
      use variables,only:pegwl
      implicit none
      integer,intent(in)::stage
      integer,save::u=0
      real(8),save::Jsave(macp,macp),hsave(macp),fsave(macp),linear_valid=0d0
      real(8)::uu(macp,madm+2),vv(macp,madm+2),diag_extra(macp),meta(16),bl,bd
      real(8)::cm(24,madm),ps(macp,madm),pu(macp,madm),cv,lev,valid
      real(8)::pred(macp),storage(macp),vertical(macp),other(macp),header(24)
      integer::top,bottom,kind,j,cell
      logical::eligible
      if(abs(t1900-35860.052d0)>1d-9)return
      if(stage==1)then
       call jac37_terms(NN,uu,vv,bl,bd,diag_extra,meta,eligible)
       Jsave=0d0;linear_valid=0d0
       do j=1,NN
        Jsave(j,j)=dFdhM(j)
        if(j>1)Jsave(j,j-1)=dFdhU(j)
        if(j<NN)Jsave(j,j+1)=dFdhL(j)
       end do
       if(eligible)then
        linear_valid=1d0
        do j=1,NN
         Jsave(j,j)=Jsave(j,j)+diag_extra(j)
        end do
        cell=int(meta(14));Jsave(cell,cell)=Jsave(cell,cell)+bd
        if(cell>1)Jsave(cell,cell-1)=Jsave(cell,cell-1)+bl
        Jsave(1:NN,1:NN)=Jsave(1:NN,1:NN)+matmul(uu(1:NN,1:NumDm+2),transpose(vv(1:NN,1:NumDm+2)))
       end if
       hsave(1:NN)=h(1:NN);fsave(1:NN)=F(1:NN)
      end if
      call macro_effective_flow_zone(2,top,bottom,lev,kind,valid)
      call macro_saturated_data(cm,ps,pu,cv)
      pred(1:NN)=fsave(1:NN)+matmul(Jsave(1:NN,1:NN),h(1:NN)-hsave(1:NN))
      storage(1:NN)=(theta(1:NN)-thetm1(1:NN))*FrArMtrx(1:NN)*dz(1:NN)/dt
      other(1:NN)=sink(1:NN)-source(1:NN)+qrot(1:NN)
      ! Interior vertical divergence is evaluated independently. Boundary rows
      ! retain the exact boundary remainder, flagged separately in the dossier.
      vertical(1:NN)=F(1:NN)-storage(1:NN)-other(1:NN)+QExcMpMtx(1:NN)
      do j=2,NN-1
       vertical(j)=kmean(j+1)*hgrad(j+1)-kmean(j)*hgrad(j)
      end do
      header=[dble(stage),dble(NN),dble(NumDm),t1900,dt,dble(numbit),dble(itry),factor, &
         sumold,.5d0*dot_product(F(1:NN),F(1:NN)),maxval(abs(F(1:NN))),sum(F(1:NN)), &
         dble(ICpTpSatZon),dble(top),dble(bottom),dble(kind),lev,gwl,pegwl,valid,cv, &
         linear_valid,dble(ICpTpPerZon),dble(ICpBtPerZon)]
      if(u==0)open(newunit=u,file='robustness_dossier46r1.bin',access='stream',form='unformatted',status='replace')
      write(u)header,h(1:NN),theta(1:NN),F(1:NN),difh(1:NN),pred(1:NN),storage(1:NN), &
         other(1:NN),vertical(1:NN),QExcMpMtx(1:NN),z(1:NN),dz(1:NN), &
         sink(1:NN),source(1:NN),qrot(1:NN),thetm1(1:NN),FrArMtrx(1:NN),k(1:NN),kmean(1:NN+1),hgrad(1:NN+1), &
         QInIntSatDmCp(1:NumDm,1:NN),QInMtxSatDmCp(1:NumDm,1:NN), &
         QOutMtxSatDmCp(1:NumDm,1:NN),QOutMtxUnsDmCp(1:NumDm,1:NN),cm(:,1:NumDm), &
         ThtSrpRefDmCp(1:NumDm,1:NN),TimAbsCumDmCp(1:NumDm,1:NN),WaSrMpDm(1:NumDm)
      if(stage==1)write(u)Jsave(1:NN,1:NN)
      flush(u)
   end subroutine
'''
 return replace(s,'   subroutine solve_stock_gradient()',routine+'\n   subroutine solve_stock_gradient()')
