"""Generate actual full residual as well as macro-exchange FD witnesses."""
from pathlib import Path
D=Path(__file__).resolve().parent
s=(D/'coupled_jacobian_probe.py').read_text()
s=s.replace('only:NumDm,ICpTpSatZon','only:NumDm,ICpTpSatZon,QInIntSatDmCp')
s=s.replace('cols(3),rep','cols(3),rep,ftop,fbot,fkind,pupp,plow')
s=s.replace('madm+1),vv(macp,madm+1)','madm+2),vv(macp,madm+2)')
s=s.replace('integer,save::mask=0,tu=0','integer,save::mask=0,tu=0,fu=0')
s=s.replace('      logical::eligible', '''      real(8)::pcm(24,madm),ps(macp,madm),pus(macp,madm),pvalid,flevel
      real(8)::fullJ(macp),fp(macp),fm(macp),fp2(macp),fm2(macp)
      logical::eligible''')
a=s.index('      if(mask==7)return');b=s.index("      if(tu==0)open",a)
s=s[:a]+'''      if(mask==31)return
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
      kind=0;pupp=1;plow=lower
      if(fkind/=0.and.any(QInIntSatDmCp(1:NumDm,1:NN)>0d0))then
         if(any(pcm(16,1:NumDm)==0d0).or.any(pcm(8,1:NumDm)==0d0))return
         kind=fkind
         if(any(pcm(16,1:NumDm)<1d0).or.any(pcm(8,1:NumDm)<1d0))kind=3
         pupp=ftop-1;plow=ftop
         if(ftop==1.and.h(1)>=0d0)then
            pupp=1;plow=upper
         else if(h(plow)<0d0)then
            pupp=plow;plow=plow+1
         end if
      else if(cell==1)then
         kind=4;pupp=1;plow=2
      end if
      if(t1900>=35859.84799d0.and.t1900<35859.849d0)then
         kind=5;pupp=1;plow=upper
      end if
      if(kind==0)return
      if(btest(mask,kind-1))return
      mask=ibset(mask,kind-1)
'''+s[b:]
s=s.replace("      if(tu==0)open(newunit=tu,file='macro_live_jacobian_fd.txt',status='replace')", "      if(tu==0)open(newunit=tu,file='macro_live_jacobian_fd.txt',status='replace')\n      if(fu==0)open(newunit=fu,file='macro_full_residual_fd.txt',status='replace')")
s=s.replace('cols=[upper,lower,1]','cols=[pupp,plow,lower]')
s=s.replace('matmul(uu(1:NN,1:NumDm+1),vv(col,1:NumDm+1))','matmul(uu(1:NN,1:NumDm+2),vv(col,1:NumDm+2))')
s=s.replace('         do rep=1,2','''         fullJ(1:NN)=Jcol(1:NN)
         fullJ(col)=fullJ(col)+dFdhM(col)-native(col)
         if(col>1)fullJ(col-1)=fullJ(col-1)+dFdhL(col-1)
         if(col<NN)fullJ(col+1)=fullJ(col+1)+dFdhU(col+1)
         do rep=1,2''')
s=s.replace('            if(side==1)qplus(1:NN)=-QExcMpMtx(1:NN)','            if(side==1)then\n             qplus(1:NN)=-QExcMpMtx(1:NN);fp(1:NN)=F(1:NN)\n            end if')
s=s.replace('            if(side==-1)qminus(1:NN)=-QExcMpMtx(1:NN)','            if(side==-1)then\n             qminus(1:NN)=-QExcMpMtx(1:NN);fm(1:NN)=F(1:NN)\n            end if')
s=s.replace('            if(side==1)qplus2(1:NN)=-QExcMpMtx(1:NN)','            if(side==1)then\n             qplus2(1:NN)=-QExcMpMtx(1:NN);fp2(1:NN)=F(1:NN)\n            end if')
s=s.replace('            if(side==-1)qminus2(1:NN)=-QExcMpMtx(1:NN)','            if(side==-1)then\n             qminus2(1:NN)=-QExcMpMtx(1:NN);fm2(1:NN)=F(1:NN)\n            end if')
needle='         write(tu,*)hs(1:NN),ts(1:NN),Jcol(1:NN),qplus(1:NN),qminus(1:NN),qplus2(1:NN),qminus2(1:NN)'
assert s.count(needle)==1
s=s.replace(needle,needle+'''\n         write(fu,*)NN,kind,col,eps,t1900,dt,numbit,SwKimpl,cell
         write(fu,*)hs(1:NN),ts(1:NN),fullJ(1:NN),fp(1:NN),fm(1:NN),fp2(1:NN),fm2(1:NN)''')
(D/'attached_full_jacobian_probe39.py').write_text(s)
s=(D/'build_perched_fd_probe.py').read_text().replace('worker-coupled-perched-gradient-v36','worker-coupled-attached-contact-v39r1').replace('worker-live-perched-jacobian-v36','worker-live-attached-jacobian-v39r1').replace('PERCHEDFD36_','ATTACHEDFD39R1_').replace('perched_jacobian_probe','attached_full_jacobian_probe39')
(D/'build_attached_fd_probe39.py').write_text(s)
s=(D/'run_perched_fd_context.py').read_text().replace('from run_jacobian_context_window import compatible','from run_attached_contact_context import compatible').replace('worker-coupled-perched-gradient-v36','worker-coupled-attached-contact-v39r1').replace('perched_jacobian_probe','attached_full_jacobian_probe39')
(D/'run_attached_fd_context39.py').write_text(s)
s=(D/'run_attached_contact_window_r1.py').read_text().replace('run_attached_contact_context.py','run_attached_fd_context39.py').replace('worker-coupled-attached-contact-v39r1','worker-live-attached-jacobian-v39r1').replace('ATTACHED_V39R1_CONTEXT','ATTACHEDFD39R1_CONTEXT')
(D/'run_attached_fd_window39.py').write_text(s)
print('Prepared actual macro and full-F differential witnesses')
