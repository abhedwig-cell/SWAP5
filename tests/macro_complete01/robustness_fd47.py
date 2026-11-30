"""Bounded live finite-difference discriminator of the current macro operator."""
from donor_sources import replace

def render_head(source):
 source=source.replace('\r\n','\n')
 source=replace(source,'         call solve_stock_gradient()','         call observe_current_macro_jacobian()\n         call solve_stock_gradient()')
 routine='''
   subroutine observe_current_macro_jacobian()
      use MOD_macropore,only:NumDm,ICpTpSatZon,QInIntSatDmCp,QOutMtxUnsDmCp,SorpDmCp
      integer,save::mask=0,tu=0,fu=0,cu=0
      integer::kind,cell,upper,lower,col,jj,side,e,cols(macp),rep,ftop,fbot,fkind,pupp,plow
      real(8)::uu(macp,madm+2),vv(macp,madm+2),meta(16),bl,bd,diag_extra(macp),hs(macp),ts(macp),ks(macp),kms(macp+1),gs(macp+1),fs(macp)
      real(8)::Jcol(macp),qplus(macp),qminus(macp),qplus2(macp),qminus2(macp),eps,pdelta,native(macp)
      real(8)::pcm(24,madm),ps(macp,madm),pus(macp,madm),pvalid,flevel
      real(8)::fullJ(macp),fp(macp),fm(macp),fp2(macp),fm2(macp),matrix_diag(macp),matrix_valid
      integer::ju,jump_e,jump_side
      real(8)::jump_eps,jump_cm(24,madm)
      logical::eligible
      real(8)::sorp_saved(madm,macp)
      character(40)::tag
      if(mask==7.or.abs(t1900-35860.052d0)>1d-9.or.dt/=2d-3)return
      call jac37_terms(NN,uu,vv,bl,bd,diag_extra,meta,eligible)
      if(.not.eligible)return
      call macro_saturated_data(pcm,ps,pus,pvalid)
      if(pvalid/=1d0)return
      call macro_effective_flow_zone(2,ftop,fbot,flevel,fkind,pvalid)
      if(pvalid/=1d0)return
      cell=ICpTpSatZon;upper=max(1,cell-1);lower=max(2,cell)
      if(h(cell)<0d0)then
         upper=cell;lower=cell+1
      end if
      kind=0
      if(numbit==1)kind=1
      if(numbit==5)kind=2
      if(numbit==6)kind=3
      if(kind==0)return
      if(btest(mask,kind-1))return
      mask=ibset(mask,kind-1)
      if(tu==0)open(newunit=tu,file='macro_live_jacobian_fd.txt',status='replace')
      if(fu==0)open(newunit=fu,file='macro_full_residual_fd.txt',status='replace')
      matrix_diag=0d0
      call macro_matrix_tangent_correction(NN,matrix_diag,matrix_valid)
      if(matrix_valid/=1d0)error stop 'FullFD matrix correction unavailable'
      if(cu==0)open(newunit=cu,file='macro_full_fd_context.txt',status='replace')
      write(cu,*)NN,NumDm,t1900,dt,numbit,kind,fkind,ftop,fbot
      write(cu,*)pcm(:,1:NumDm),matrix_diag(1:NN)
      sorp_saved=SorpDmCp
      hs(1:NN)=h(1:NN);ts(1:NN)=theta(1:NN);ks(1:NN)=k(1:NN);kms=kmean;gs=hgrad;fs=F
      native(1:NN)=-dFdhMp(1:NN)
      write(tag,'(A,I1,A)')'fd_',kind,'_before'
      call macro_replay_dump(trim(tag),.true.)
      do jj=1,NN
       cols(jj)=jj
      end do
      do jj=1,NN
         col=cols(jj);eps=min(1d-5*max(1d0,abs(hs(col))),.1d0*abs(hs(col)))
         if(eps<=1d-12)cycle
         Jcol(1:NN)=0d0;Jcol(col)=native(col)+diag_extra(col)-matrix_diag(col)
         Jcol(1:NN)=Jcol(1:NN)+matmul(uu(1:NN,1:NumDm+2),vv(col,1:NumDm+2))
         if(col==cell-1)Jcol(cell)=Jcol(cell)+bl
         if(col==cell)Jcol(cell)=Jcol(cell)+bd
         fullJ(1:NN)=Jcol(1:NN)
         fullJ(col)=fullJ(col)+dFdhM(col)-native(col)+matrix_diag(col)
         if(col>1)fullJ(col-1)=fullJ(col-1)+dFdhL(col-1)
         if(col<NN)fullJ(col+1)=fullJ(col+1)+dFdhU(col+1)
         do rep=1,2
          pdelta=eps/dble(rep)
          do side=-1,1,2
           h(1:NN)=hs(1:NN);theta(1:NN)=ts(1:NN);k(1:NN)=ks(1:NN);kmean=kms;hgrad=gs
           call macro_restore_probe47(trim(tag))
           SorpDmCp=sorp_saved
           h(col)=hs(col)+dble(side)*pdelta
           theta(col)=watcon(col,h(col))
           if(SwKimpl==1)then
            k(col)=FrArMtrx(col)*hconduc(col,h(col),theta(col),rfcp(col))
           end if
           do j=2,NN
            hgrad(j)=(h(j-1)-h(j))/disnod(j)+1d0
           end do
           call vector_F(2,hgrad)
           if(rep==1)then
            if(side==1)then
             qplus(1:NN)=-QExcMpMtx(1:NN);fp(1:NN)=F(1:NN)
            end if
            if(side==-1)then
             qminus(1:NN)=-QExcMpMtx(1:NN);fm(1:NN)=F(1:NN)
            end if
           else
            if(side==1)then
             qplus2(1:NN)=-QExcMpMtx(1:NN);fp2(1:NN)=F(1:NN)
            end if
            if(side==-1)then
             qminus2(1:NN)=-QExcMpMtx(1:NN);fm2(1:NN)=F(1:NN)
            end if
           end if
          end do
         end do
         write(tu,*)NN,kind,col,eps,t1900,dt,numbit,SwKimpl,cell
         write(tu,*)hs(1:NN),ts(1:NN),Jcol(1:NN),qplus(1:NN),qminus(1:NN),qplus2(1:NN),qminus2(1:NN)
         write(fu,*)NN,kind,col,eps,t1900,dt,numbit,SwKimpl,cell
         write(fu,*)hs(1:NN),ts(1:NN),fullJ(1:NN),fp(1:NN),fm(1:NN),fp2(1:NN),fm2(1:NN)
      end do
      if(kind==1)then
       open(newunit=ju,file='robust_jump47.txt',status='replace')
       do jump_e=3,9,2
        jump_eps=10d0**(-jump_e)
        do jump_side=-1,1,2
         call macro_restore_probe47(trim(tag))
         h(1:NN)=hs(1:NN);theta(1:NN)=ts(1:NN);k(1:NN)=ks(1:NN);kmean=kms;hgrad=gs
         h(34)=dble(jump_side)*jump_eps;theta(34)=watcon(34,h(34))
         if(SwKimpl==1)k(34)=FrArMtrx(34)*hconduc(34,h(34),theta(34),rfcp(34))
         do j=2,NN
          hgrad(j)=(h(j-1)-h(j))/disnod(j)+1d0
         end do
         call vector_F(2,hgrad)
         call macro_effective_flow_zone(2,ftop,fbot,flevel,fkind,pvalid)
         call macro_saturated_data(jump_cm,ps,pus,pvalid)
         write(ju,*)NN,NumDm,t1900,dt,numbit,jump_eps,jump_side,ICpTpSatZon,ftop,fbot,fkind
         write(ju,*)h(1:NN),theta(1:NN),F(1:NN),QExcMpMtx(1:NN),jump_cm(:,1:NumDm)
        end do
       end do
       close(ju)
      end if
      call macro_restore_probe47(trim(tag))
      h(1:NN)=hs(1:NN);theta(1:NN)=ts(1:NN);k(1:NN)=ks(1:NN);kmean=kms;hgrad=gs
      call vector_F(2,hgrad)
      if(any(F(1:NN)/=fs(1:NN)))error stop 'Macro finite-difference probe changed current residual'
      call jacobian_F()
      SorpDmCp=sorp_saved
      call macro_restore_probe47(trim(tag))
      write(tag,'(A,I1,A)')'fd_',kind,'_after'
      call macro_replay_dump(trim(tag),.true.)
   end subroutine
'''
 source=replace(source,'   subroutine solve_stock_gradient()',routine+'\n   subroutine solve_stock_gradient()')
 return replace(source,'   use MOD_arrays,         only: macp, mabbc','   use MOD_arrays,         only: macp, mabbc,madm')


def render_dump(source):
 prefix=source[source.index('use MOD_macropore'):source.index('implicit none')]
 writes=[line.strip().replace('write(u)','read(u)',1) for line in source.splitlines() if line.startswith('write(u)') and not line.startswith('write(u)numnod') and 'QOutMtx' not in line and not line.startswith('write(u)h(')]
 # Physical field writes occupy the block preceding the first close(u).
 block=source[source.index('write(u)numnod,NumDm'):source.index('close(u)')]
 reads=[x.replace('write(u)','read(u)',1) for x in block.splitlines()[1:] if x.strip()]
 restore='subroutine macro_restore_probe47(tag)\n'+prefix+"""implicit none
character(*),intent(in)::tag
integer::u,nn_check,nd_check
open(newunit=u,file='replay_'//tag//'_physical.bin',access='stream',form='unformatted',status='old',action='read')
read(u)nn_check,nd_check
if(nn_check/=numnod.or.nd_check/=NumDm)error stop 'Diagnostic restore layout mismatch'
"""+ '\n'.join(reads)+'\nclose(u)\nend subroutine\n'
 return source+restore
