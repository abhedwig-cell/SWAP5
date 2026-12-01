"""Bounded shadow constrained-root slices of the original operator, no commit.

Eliminate the other111 equations at h34=+/-1e-9, preserving other head signs.
This probes local branch feasibility; it cannot exclude distant global roots.
"""
from donor_sources import replace
from robustness_fd47 import render_dump
def render_head(source):
 s=source.replace('\r\n','\n')
 s=replace(s,'         call solve_stock_gradient()',
     '         call solve_stock_gradient()\n         call observe_root_slice49()')
 routine='''
   subroutine observe_root_slice49()
      use MOD_arrays,only:madm
      use MOD_macropore,only:NumDm
      implicit none
      logical,save::done=.false.
      integer::u,us,side,sample,iter,trial,j,l,mm,idx(macp),top,bottom,kind
      real(8)::targets(8)
      real(8)::hs(macp),ts(macp),ks(macp+1),kms(macp+1),gs(macp+1),fs(macp),caps(macp)
      real(8)::uu(macp,madm+2),vv(macp,madm+2),de(macp),meta(16),bl,bd
      real(8)::Jfull(macp,macp),A(macp,macp),rhs(macp),dx(macp),held(macp),alpha,oldnorm,newnorm
      real(8)::lev,valid,prevnorm,eps
      logical::eligible,ok
      if(done.or.abs(t1900-35860.052d0)>1d-9.or.dt/=2d-3.or.numbit/=1.or.SwKimpl/=0)return
      done=.true.;eps=1d-9
      hs=h;ts=theta;ks=k;kms=kmean;gs=hgrad;fs=F;caps=dimoca
      call macro_replay_dump('slice49_before',.true.)
      mm=0
      do j=1,NN
       if(j==34)cycle
       mm=mm+1;idx(mm)=j
      end do
      open(newunit=u,file='robust_root_map51.txt',status='replace')
      open(newunit=us,file='robust_root_map51_states.txt',status='replace')
      targets=[-2d0,-1d0,-.25d0,-1d-9,1d-9,.25d0,1d0,2d0]
      do sample=1,8
       side=merge(1,-1,targets(sample)>0d0)
       h=hs;theta=ts;k=ks;kmean=kms;hgrad=gs;h(34)=targets(sample)
       do iter=1,8
        call macro_restore_probe47('slice49_before')
        do j=1,NN
         theta(j)=watcon(j,h(j));dimoca(j)=moiscap(j,h(j))
        end do
        do j=2,NN
         hgrad(j)=(h(j-1)-h(j))/disnod(j)+1d0
        end do
        call vector_F(2,hgrad)
        oldnorm=maxval(abs(F(idx(1:mm))))
        call macro_effective_flow_zone(2,top,bottom,lev,kind,valid)
        write(u,*)side,iter,0,oldnorm,F(34),h(34),top,bottom,kind,gwl
        if(oldnorm<CritDevBalCp)then
         write(us,*)NN,t1900,dt,h(34),iter,oldnorm,F(34),top,bottom,kind,gwl
         write(us,*)h(1:NN),theta(1:NN),F(1:NN)
         exit
        end if
        call jacobian_F()
        call jac37_terms(NN,uu,vv,bl,bd,de,meta,eligible)
        if(.not.eligible)exit
        Jfull=0d0
        do j=1,NN
         Jfull(j,j)=dFdhM(j)+de(j)
         if(j>1)Jfull(j,j-1)=dFdhU(j)
         if(j<NN)Jfull(j,j+1)=dFdhL(j)
        end do
        j=int(meta(14));Jfull(j,j)=Jfull(j,j)+bd
        if(j>1)Jfull(j,j-1)=Jfull(j,j-1)+bl
        Jfull(1:NN,1:NN)=Jfull(1:NN,1:NN)+matmul(uu(1:NN,1:NumDm+2),transpose(vv(1:NN,1:NumDm+2)))
        do j=1,mm
         rhs(j)=-F(idx(j))
         do l=1,mm
          A(j,l)=Jfull(idx(j),idx(l))
         end do
        end do
        call dense_slice49(mm,A(1:mm,1:mm),rhs(1:mm),dx(1:mm),ok)
        if(.not.ok)exit
        held=h;alpha=1d0
        do j=1,mm
         l=idx(j)
         ! FREE_SIGN diagnostic: actual operator evaluates any new active regime.
        end do
        do trial=1,4
         h=held
         do j=1,mm
          h(idx(j))=held(idx(j))+alpha*dx(j)
         end do
         call macro_restore_probe47('slice49_before')
         do j=1,NN
          theta(j)=watcon(j,h(j))
         end do
         do j=2,NN
          hgrad(j)=(h(j-1)-h(j))/disnod(j)+1d0
         end do
         call vector_F(2,hgrad)
         newnorm=maxval(abs(F(idx(1:mm))))
         write(u,*)side,iter,trial,newnorm,F(34),h(34),alpha
         if(newnorm<oldnorm)exit
         alpha=alpha/3d0
        end do
        if(newnorm>=oldnorm)exit
       end do
      end do
      close(u);close(us)
      call macro_restore_probe47('slice49_before')
      h=hs;theta=ts;k=ks;kmean=kms;hgrad=gs;dimoca=caps
      call vector_F(2,hgrad)
      if(any(F(1:NN)/=fs(1:NN)))error stop 'Root slice changed baseline residual'
      call jacobian_F()
      call macro_restore_probe47('slice49_before')
      call macro_replay_dump('slice49_after',.true.)
   end subroutine

   subroutine dense_slice49(n,A,b,x,ok)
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
