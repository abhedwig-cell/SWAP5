"""Construct source-bound FD and pressure-zero operator witnesses, never physics."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];D=ROOT/'tests/macro_complete01'
s=(D/'geometry_jacobian_probe_smooth.py').read_text()
s=s.replace('only:NumDm,ICpTpSatZon','only:NumDm,ICpTpSatZon,ICpTpPerZon,QInIntSatDmCp,QOutMtxSatDmCp,QOutMtxUnsDmCp')
s=s.replace('use variables,only:thetas','use variables,only:thetas,gwl,pegwl')
s=s.replace('cols(3),rep','cols(3),rep,pupp,plow,bunit')
s=s.replace('madm+1),vv(macp,madm+1)','madm+2),vv(macp,madm+2)')
s=s.replace('      logical::eligible', '''      real(8)::pcm(24,madm),ps(macp,madm),pus(macp,madm),pvalid
      logical::eligible''')
a=s.index('      if(mask==1)return');b=s.index("      if(tu==0)open",a)
s=s[:a]+'''      if(mask==7)return
      call jac37_terms(NN,uu,vv,bl,bd,diag_extra,meta,eligible)
      if(.not.eligible)return
      call macro_saturated_data(pcm,ps,pus,pvalid)
      if(pvalid/=1d0)return
      cell=ICpTpSatZon;upper=cell-1;lower=cell
      if(h(cell)<0d0)then
         upper=cell;lower=cell+1
      end if
      kind=0;pupp=upper;plow=lower
      if(any(QInIntSatDmCp(1:NumDm,1:NN)>0d0))then
         if(any(pcm(16,1:NumDm)==0d0).or.any(pcm(8,1:NumDm)==0d0))return
         kind=1
         if(any(pcm(16,1:NumDm)<1d0).or.any(pcm(8,1:NumDm)<1d0))kind=3
         pupp=ICpTpPerZon-1;plow=ICpTpPerZon
         if(h(plow)<0d0)then
            pupp=plow;plow=plow+1
         end if
      else if(t1900>=35859.89199d0.and.t1900<35859.893d0)then
         if(h(upper)>=0d0.or.abs(h(upper))>=5d-3.or.abs(h(upper))<=1d-7)return
         kind=2
      end if
      if(kind==0)return
      if(btest(mask,kind-1))return
      mask=ibset(mask,kind-1)
'''+s[b:]
s=s.replace('cols=[upper,lower,max(1,upper-1)]','cols=[pupp,plow,upper]')
s=s.replace('matmul(uu(1:NN,1:NumDm+1),vv(col,1:NumDm+1))','matmul(uu(1:NN,1:NumDm+2),vv(col,1:NumDm+2))')
needle='      h(1:NN)=hs(1:NN);theta(1:NN)=ts(1:NN);k(1:NN)=ks(1:NN);kmean=kms;hgrad=gs\n      call vector_F(2,hgrad)'
assert s.count(needle)==1
s=s.replace(needle,'''      if(kind==2)then
         open(newunit=bunit,file='macro_zero_contact_operator.txt',status='replace')
         col=upper
         do rep=1,3
          eps=1d-3/10d0**(rep-1)
          do side=-1,1,2
           h(1:NN)=hs(1:NN);theta(1:NN)=ts(1:NN);k(1:NN)=ks(1:NN);kmean=kms;hgrad=gs
           h(col)=dble(side)*eps;theta(col)=watcon(col,h(col))
           if(SwKimpl==1)k(col)=FrArMtrx(col)*hconduc(col,h(col),theta(col),rfcp(col))
           do j=2,NN
            hgrad(j)=(h(j-1)-h(j))/disnod(j)+1d0
           end do
           call vector_F(2,hgrad)
           call macro_saturated_data(pcm,ps,pus,pvalid)
           write(bunit,*)NN,NumDm,t1900,dt,numbit,col,eps,side,gwl,pegwl
           write(bunit,*)h(1:NN),theta(1:NN),F(1:NN),QExcMpMtx(1:NN), &
              QOutMtxSatDmCp(1:NumDm,1:NN),QOutMtxUnsDmCp(1:NumDm,1:NN),pcm(:,1:NumDm)
          end do
         end do
         close(bunit)
      end if
'''+needle)
(D/'perched_jacobian_probe.py').write_text(s)
s=(D/'build_geometry_fd_probe_r2.py').read_text()
s=s.replace('worker-coupled-original-geometry-v33','worker-coupled-perched-gradient-v36')
s=s.replace('worker-live-geometry-jacobian-v33r2','worker-live-perched-jacobian-v36')
s=s.replace('GEOMETRYFD33R2_','PERCHEDFD36_').replace('geometry_jacobian_probe_smooth','perched_jacobian_probe')
(D/'build_perched_fd_probe.py').write_text(s)
s=(D/'run_geometry_fd_smooth_context.py').read_text()
s=s.replace('worker-coupled-original-geometry-v33','worker-coupled-perched-gradient-v36')
s=s.replace('geometry_jacobian_probe_smooth','perched_jacobian_probe')
s=s.replace('LIVE_GEOMETRY_FD_CONTEXT_WINDOW_COMPLETE','LIVE_PERCHED_FD_CONTEXT_WINDOW_COMPLETE')
(D/'run_perched_fd_context.py').write_text(s)
s=(D/'run_perched_window.py').read_text()
s=s.replace('run_jacobian_context_window.py','run_perched_fd_context.py')
s=s.replace("'--bundle',str(b/'worker-coupled-perched-gradient-v36')", "'--bundle',str(b/'worker-live-perched-jacobian-v36')")
s=s.replace("b/'PERCHED_V36_CONTEXT64TO65'", "b/'PERCHEDFD36_CONTEXT64TO65'")
(D/'run_perched_fd_window.py').write_text(s)
print('Built bounded perched FD / pressure-zero diagnostic source recipes')
