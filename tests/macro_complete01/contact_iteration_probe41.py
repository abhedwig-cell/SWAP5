"""Read-only actual Newton/backtracking witness at the remaining native refusal."""
from donor_sources import replace

def render_head(source):
 s=source.replace('\r\n','\n')
 s=replace(s,'         if (sump < sumold .OR. Fmax < CritDevBalCp) goto 1',
     '         call observe_contact_iteration()\n         if (sump < sumold .OR. Fmax < CritDevBalCp) goto 1')
 routine='''
   subroutine observe_contact_iteration()
      use MOD_arrays,only:madm
      use MOD_macropore,only:NumDm,ICpTpSatZon,ICpTpPerZon,ICpBtPerZon, &
         QInIntSatDmCp,QInMtxSatDmCp,QOutMtxSatDmCp,QOutMtxUnsDmCp
      use variables,only:pegwl
      implicit none
      integer,save::u=0,count=0
      integer::ftop,fbot,fkind,imax
      real(8)::fl,valid,cm(24,madm),ps(macp,madm),pu(macp,madm),cv
      if(abs(t1900-35859.848d0)>1d-9.or.dt/=dtmin.or.count>=256)return
      count=count+1
      call macro_effective_flow_zone(2,ftop,fbot,fl,fkind,valid)
      call macro_saturated_data(cm,ps,pu,cv)
      imax=maxloc(abs(F(1:NN)),dim=1)
      if(u==0)open(newunit=u,file='macro_contact_newton.txt',status='replace')
      write(u,*)NN,NumDm,t1900,dt,numbit,itry,factor,sumold,sump,sum1,Fmax,imax, &
         gwl,pegwl,ICpTpSatZon,ICpTpPerZon,ICpBtPerZon,ftop,fbot,fl,fkind,valid,cv,pond
      write(u,*)h(1:NN),theta(1:NN),F(1:NN),hold(1:NN),difh(1:NN),cm(:,1:NumDm), &
         QInIntSatDmCp(1:NumDm,1:NN),QInMtxSatDmCp(1:NumDm,1:NN), &
         QOutMtxSatDmCp(1:NumDm,1:NN),QOutMtxUnsDmCp(1:NumDm,1:NN)
      flush(u)
   end subroutine
'''
 return replace(s,'   subroutine solve_stock_gradient()',routine+'\n   subroutine solve_stock_gradient()')
