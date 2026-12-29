! MOD39 private observer: exact candidate, fixed accepted origin. No solver
! variables are assigned. This reconstruction is valid for the selected
! zero-flux pressure pulse with no candidate sources or moving matrix area.
subroutine mod39_snapshot()
   integer :: a,b,k,m,code,number,digit,offset,j,kmin,loc
   real(8) :: hh0(NN),minimum(NN),best,besth(NN),atbest(NN),besttotal
   real(8) :: hh(NN),f0(NN),fq0(NN),fp(NN),fm(NN),qp(NN),qm(NN)
   real(8) :: jac(NN,NN),eps
   logical :: good
   if(legacy_state_binding.or.NN/=10.or.numnod/=NN.or.swmacro/=0.or.swbotb/=2.or.swkimpl/=0) return
   if(.not.provider_constitutive_active.or..not.provider_macropore_active) return
   if(state%ftoph.or.provider_dynamic_top_active.or.fsi_ws%unsaturated_flags(3)) return
   if(abs(state%qtop)>1d-14.or.abs(state%qbot)>1d-14) return
   if(any(fsi_ws%sink(:NN)/=0d0).or.any(fsi_ws%source(:NN)/=0d0)) return
   if(dt<0.000999999999d0.or.dt>0.001000000001d0)return
   if(any([(root_sink_term(a)/=0d0,a=1,NN)]))return
   if(picard_conductivity_iteration.or.consistent_provider_conductivity)return
   hh=state%h(:NN)
   call mod39_residual(hh,f0,fq0)
   jac=0d0
   do a=1,NN
      jac(a,a)=fsi_ws%dfdh_main(a)
      if(a>1)jac(a,a-1)=fsi_ws%dfdh_upper(a)
      if(a<NN)jac(a,a+1)=fsi_ws%dfdh_lower(a)
   enddo
   if(storage_rank>0)jac=jac+matmul(storage_left(:NN,:),transpose(storage_right(:NN,:)))
   write(*,*)'M39_BEGIN',state%numbit,dt,storage_rank,provider_macropore_rate_active
   write(*,*)'M39_H',hh
   write(*,*)'M39_ORIGIN',state%hm1(:NN)
   write(*,*)'M39_F',fsi_ws%residual(:NN)
   write(*,*)'M39_F0',f0
   write(*,*)'M39_EX',fq0
   write(*,*)'M39_DQ',provider_macropore_dqdh(:NN)
   write(*,*)'M39_K',state%kmean(2:NN)
   write(*,*)'M39_TOL',CritDevBalCp,CritDevBalTot
   do a=1,NN
      write(*,*)'M39_J',a,jac(:,a)
   enddo
   if(state%numbit==6)then
      ! Exhaustive local representable-head stencil in the five saturated
      ! cells. The other five cells remain at the exact Newton candidate.
      hh0=hh;minimum=huge(1d0);best=huge(1d0);kmin=-1
      do code=0,3124
         hh=hh0;number=code
         do a=6,10
            digit=mod(number,5)-2;number=number/5
            do j=1,abs(digit)
               hh(a)=nearest(hh(a),real(sign(1,digit),8))
            enddo
         enddo
         call mod39_residual(hh,fp,qp)
         minimum=min(minimum,abs(fp))
         if(maxval(abs(fp))<best)then
            best=maxval(abs(fp));atbest=fp;besth=hh;kmin=code
         endif
      enddo
      write(*,*)'M39_LATTICE',3125,best,kmin
      write(*,*)'M39_LATMIN',minimum
      write(*,*)'M39_LATF',atbest
      write(*,*)'M39_LATH',besth
      write(*,*)'M39_SPACING',spacing(hh0)
      hh=hh0
   endif
   do k=1,2
      eps=1d-6
      if(k==2)eps=1d-8
      do a=1,NN
         hh(a)=state%h(a)+eps
         call mod39_residual(hh,fp,qp)
         hh(a)=state%h(a)-eps
         call mod39_residual(hh,fm,qm)
         hh(a)=state%h(a)
         write(*,*)'M39_FD',k,a,(fp-fm)/(2d0*eps)
         write(*,*)'M39_QD',k,a,(qp-qm)/(2d0*eps)
         write(*,*)'M39_FDP',k,a,(fp-f0)/eps
         write(*,*)'M39_FDM',k,a,(f0-fm)/eps
      enddo
   enddo
end subroutine mod39_snapshot

subroutine mod39_residual(hh,f,ex)
   real(8),intent(in)::hh(:)
   real(8),intent(out)::f(:),ex(:)
   real(8)::th(NN),kk(NN),cap(NN),dk(NN),inc(NN),face
   integer::a
   logical::active
   call evaluation_context%constitutive%evaluate(hh,th,kk,cap,dk)
   call evaluation_context%constitutive%evaluate_water_content_increment(hh,state%hm1(:NN),th,state%thetm1(:NN),inc)
   call evaluation_context%macropore%evaluate_rate(hh,th,ex,active)
   if(.not.active)ex=0d0
   do a=1,NN
      f(a)=inc(a)*matrix_fraction(a)*grid_dz(a)/dt-ex(a)
   enddo
   do a=2,NN
      face=state%kmean(a)*((hh(a-1)-hh(a))/grid_disnod(a)+1d0)
      f(a-1)=f(a-1)+face
      f(a)=f(a)-face
   enddo
   f(1)=f(1)+state%qtop
   f(NN)=f(NN)-state%qbot
end subroutine mod39_residual
