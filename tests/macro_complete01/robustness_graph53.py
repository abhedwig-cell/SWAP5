"""Scientific feasibility prototype, NEVER original-operator acceptance.

At a COMMON h with h34=0, solve (1-gamma)Fminus+gamma Fplus=0,
0<gamma<1, using coalescing +/-epsilon branch limits. This is the interior
active block of a possible graph completion, a CHANGED discrete operator.
It is a restored shadow experiment in the existing original HeadCalc runtime.
"""
from donor_sources import replace
from robustness_fd47 import render_dump
def render_head(source):
 s=replace(source.replace('\r\n','\n'),'         call solve_stock_gradient()',
     '         call solve_stock_gradient()\n         call observe_graph52()')
 routine='''
   subroutine observe_graph52()
      implicit none
      logical,save::done=.false.
      real(8)::hs(macp),ts(macp),ks(macp+1),kms(macp+1),gs(macp+1),fs(macp),caps(macp)
      real(8)::common(macp),held(macp),G(NN),J(NN,NN),A(NN,NN),rhs(NN),dx(NN), &
         fm(NN),fp(NN),oldnorm,newnorm,gamma,gamma0,eps,alpha,mass_m,mass_p
      integer::u,ue,e,iter,trial,ii,l,mm,idx(NN)
      logical::valid,ok
      if(done.or.abs(t1900-35860.052d0)>1d-9.or.dt/=2d-3.or.numbit/=1.or.SwKimpl/=0)return
      done=.true.;hs=h;ts=theta;ks=k;kms=kmean;gs=hgrad;fs=F;caps=dimoca
      call macro_replay_dump('graph52_before',.true.)
      mm=0
      do ii=1,NN
       if(ii==34)cycle
       mm=mm+1;idx(mm)=ii
      end do
      open(newunit=u,file='robust_graph53.txt',status='replace')
      open(newunit=ue,file='robust_graph53_states.txt',status='replace')
      do e=7,9,2
       eps=10d0**(-e);common=hs;common(34)=0d0;gamma=.5d0
       do iter=1,8
        call evaluate_graph52(common,eps,gamma,.true.,G,J,fm,fp,mass_m,mass_p,valid)
        if(.not.valid)exit
        oldnorm=maxval(abs(G));write(u,*)e,iter,0,gamma,oldnorm,maxval(abs(fm)),maxval(abs(fp)), &
           (1d0-gamma)*mass_m+gamma*mass_p
        if(oldnorm<CritDevBalCp.and.abs(sum(G))<CritDevBalTot)then
         write(ue,*)NN,eps,gamma,oldnorm,sum(G),maxval(abs(fm)),maxval(abs(fp)), &
            (1d0-gamma)*mass_m+gamma*mass_p
         write(ue,*)common(1:NN),G,fm,fp
         call check_graph53(common,eps,gamma)
         exit
        end if
        A=J;rhs=-G
        call dense_graph52(NN,A,rhs,dx,ok)
        if(.not.ok)exit
        held=common;gamma0=gamma;alpha=1d0
        if(dx(NN)>0d0)alpha=min(alpha,.99d0*(1d0-gamma)/dx(NN))
        if(dx(NN)<0d0)alpha=min(alpha,.99d0*gamma/abs(dx(NN)))
        do trial=1,4
         common=held
         do ii=1,mm
          common(idx(ii))=held(idx(ii))+alpha*dx(ii)
         end do
         gamma=gamma0+alpha*dx(NN)
         call evaluate_graph52(common,eps,gamma,.false.,G,J,fm,fp,mass_m,mass_p,valid)
         newnorm=maxval(abs(G));write(u,*)e,iter,trial,gamma,newnorm
         if(valid.and.newnorm<oldnorm)exit
         alpha=alpha/3d0
        end do
        if(.not.valid.or.newnorm>=oldnorm)exit
       end do
      end do
      close(u);close(ue)
      call macro_restore_probe47('graph52_before')
      h=hs;theta=ts;k=ks;kmean=kms;hgrad=gs;dimoca=caps
      call vector_F(2,hgrad)
      if(any(F(1:NN)/=fs(1:NN)))error stop 'Graph shadow changed original residual'
      call jacobian_F();call macro_restore_probe47('graph52_before')
      call macro_replay_dump('graph52_after',.true.)
   end subroutine

   subroutine evaluate_graph52(common,eps,gamma,wantJ,G,J,fm,fp,mass_m,mass_p,valid)
      use MOD_arrays,only:madm
      use MOD_macropore,only:NumDm,QOutMtxSatDmCp,QOutMtxUnsDmCp,QInMtxSatDmCp,QInIntSatDmCp
      implicit none
      real(8),intent(in)::common(macp),eps,gamma
      logical,intent(in)::wantJ
      real(8),intent(out)::G(NN),J(NN,NN),fm(NN),fp(NN),mass_m,mass_p
      logical,intent(out)::valid
      real(8)::uu(macp,madm+2),vv(macp,madm+2),de(macp),meta(16),bl,bd,jp(NN,NN),jm(NN,NN), &
         cm(24,madm),ps(macp,madm),pu(macp,madm),cv,stor(NN),vertical(NN),projected(madm),mp_external,mbalance
      integer::side,k,l,col,cell
      logical::eligible
      valid=.true.;J=0d0
      do side=-1,1,2
       call macro_restore_probe47('graph52_before')
       h=common;h(34)=dble(side)*eps
       do k=1,NN
        theta(k)=watcon(k,h(k));dimoca(k)=moiscap(k,h(k))
       end do
       do k=2,NN
        hgrad(k)=(h(k-1)-h(k))/disnod(k)+1d0
       end do
       call vector_F(2,hgrad)
       call jacobian_F()
       call macro_saturated_data(cm,ps,pu,cv)
       if(cv/=1d0)then
        write(error_unit,*)'GRAPH52_CACHE_FAILURE',side,eps,cv
        valid=.false.;return
       end if
       stor=(theta(1:NN)-thetm1(1:NN))*FrArMtrx(1:NN)*dz(1:NN)/dt
       vertical=F(1:NN)-stor-(sink(1:NN)-source(1:NN)+qrot(1:NN))+QExcMpMtx(1:NN)
       projected(1:NumDm)=cm(1,1:NumDm)+cm(8,1:NumDm)*cm(5,1:NumDm)-cm(16,1:NumDm)*cm(6,1:NumDm)
       mp_external=sum(cm(8,1:NumDm)*(cm(9,1:NumDm)+cm(10,1:NumDm))-cm(16,1:NumDm)*cm(15,1:NumDm))
       mbalance=dt*sum(stor+sink(1:NN)-source(1:NN)+qrot(1:NN)+vertical) &
          +sum(projected(1:NumDm)-cm(1,1:NumDm))-mp_external
       if(side==-1)then
        fm=F(1:NN);mass_m=mbalance
       else
        fp=F(1:NN);mass_p=mbalance
       end if
       if(wantJ)then
        call jac37_terms(NN,uu,vv,bl,bd,de,meta,eligible)
        if(.not.eligible)then
         write(error_unit,*)'GRAPH52_TANGENT_SCOPE',side,eps,meta
         valid=.false.;return
        end if
        jp=0d0
        do k=1,NN
         jp(k,k)=dFdhM(k)+de(k)
         if(k>1)jp(k,k-1)=dFdhU(k)
         if(k<NN)jp(k,k+1)=dFdhL(k)
        end do
        cell=int(meta(14));jp(cell,cell)=jp(cell,cell)+bd
        if(cell>1)jp(cell,cell-1)=jp(cell,cell-1)+bl
        jp=jp+matmul(uu(1:NN,1:NumDm+2),transpose(vv(1:NN,1:NumDm+2)))
        if(side==-1)then
         jm=jp
        else
         jp=(1d0-gamma)*jm+gamma*jp;col=0
         do k=1,NN
          if(k==34)cycle
          col=col+1;J(:,col)=jp(:,k)
         end do
        end if
       end if
      end do
      G=(1d0-gamma)*fm+gamma*fp
      if(wantJ)J(:,NN)=fp-fm
   end subroutine

   subroutine check_graph53(common,eps,gamma)
      implicit none
      real(8),intent(in)::common(macp),eps,gamma
      real(8)::Jbase(NN,NN),unused(NN,NN),base(NN),gp(NN),gm(NN),fm(NN),fp(NN), &
         work_h(macp),work_gamma,e,delta,errors(2),mmass,pmass
      logical::valid
      integer::u,col,var,rep
      call evaluate_graph52(common,eps,gamma,.true.,base,Jbase,fm,fp,mmass,pmass,valid)
      if(.not.valid)error stop 'Graph candidate tangent unavailable'
      open(newunit=u,file='robust_graph53_fd.txt',status='unknown',position='append')
      do col=1,NN
       var=col
       if(col>=34)var=col+1
       e=1d-5
       if(col<NN)e=min(e*max(1d0,abs(common(var))),.1d0*abs(common(var)))
       if(e<1d-12)error stop 'Graph finite difference crosses unresolved regime'
       do rep=1,2
        delta=e/dble(rep);work_h=common;work_gamma=gamma
        if(col==NN)then
         work_gamma=gamma+delta
        else
         work_h(var)=common(var)+delta
        end if
        call evaluate_graph52(work_h,eps,work_gamma,.false.,gp,unused,fm,fp,mmass,pmass,valid)
        if(.not.valid)error stop 'Graph FD plus unavailable'
        work_h=common;work_gamma=gamma
        if(col==NN)then
         work_gamma=gamma-delta
        else
         work_h(var)=common(var)-delta
        end if
        call evaluate_graph52(work_h,eps,work_gamma,.false.,gm,unused,fm,fp,mmass,pmass,valid)
        if(.not.valid)error stop 'Graph FD minus unavailable'
        errors(rep)=maxval(abs(Jbase(:,col)-(gp-gm)/(2d0*delta)))
       end do
       write(u,*)eps,col,e,errors
      end do
      close(u)
   end subroutine

   subroutine dense_graph52(n,A,b,x,ok)
      implicit none
      integer,intent(in)::n
      real(8),intent(inout)::A(n,n),b(n)
      real(8),intent(out)::x(n)
      logical,intent(out)::ok
      real(8)::row(n),v,f
      integer::i,j,k
      ok=.false.
      do k=1,n
       j=k-1+maxloc(abs(A(k:n,k)),dim=1)
       if(abs(A(j,k))<1d-14)return
       row=A(k,:);A(k,:)=A(j,:);A(j,:)=row;v=b(k);b(k)=b(j);b(j)=v
       do i=k+1,n
        f=A(i,k)/A(k,k);A(i,k:n)=A(i,k:n)-f*A(k,k:n);b(i)=b(i)-f*b(k)
       end do
      end do
      do i=n,1,-1
       x(i)=(b(i)-dot_product(A(i,i+1:n),x(i+1:n)))/A(i,i)
      end do
      ok=.true.
   end subroutine
'''
 return replace(s,'   subroutine solve_stock_gradient()',routine+'\n   subroutine solve_stock_gradient()')
