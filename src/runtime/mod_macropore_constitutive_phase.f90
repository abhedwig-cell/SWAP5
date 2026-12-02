! Trial-only phase evidence from the actual default native wet branch.
! Stored theta can round to theta_s at negative pressure; it is not a phase
! bit. This classifier changes neither the callback nor the source law.
module mod_macropore_constitutive_phase
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_soil_water_solver_contract,only:constitutive_hydraulics_provider_t
  use mod_b110_default_mvg_provider,only:b110_default_mvg_provider_t
  implicit none
  private
  integer,parameter,public::MACRO_PHASE_UNSATURATED=1,MACRO_PHASE_BOUNDARY=2,MACRO_PHASE_SATURATED=3
  type,public::constitutive_phase_evidence_t
    logical::valid=.false.
    integer::status=3,work_used=0
    integer,allocatable::phase(:)
    real(real64),allocatable::positive_deficit(:),stored_deficit(:),rounding_allowance(:)
  end type
  public::evaluate_constitutive_phase
contains
  subroutine evaluate_constitutive_phase(provider,head,stored_theta,evidence,work_limit)
    class(constitutive_hydraulics_provider_t),intent(in)::provider
    real(real64),intent(in)::head(:),stored_theta(:)
    type(constitutive_phase_evidence_t),intent(out)::evidence
    integer,intent(in),optional::work_limit
    type(constitutive_phase_evidence_t)::local
    real(real64)::theta(size(head)),k(size(head)),c(size(head)),dk(size(head)),den,ab,a,ts,d
    integer::n,i,limit
    evidence=constitutive_phase_evidence_t();limit=20000;n=size(head)
    if(present(work_limit))limit=work_limit
    if(n<1.or.limit<1.or.limit>20000.or.size(stored_theta)/=n)return
    if(any(.not.ieee_is_finite(head)).or.any(.not.ieee_is_finite(stored_theta)))return
    select type(provider)
    type is(b110_default_mvg_provider_t)
      if(.not.associated(provider%parameters))return
      associate(p=>provider%parameters)
        if(p%active_nodes/=n.or..not.allocated(p%cofgen))return
        if(size(p%cofgen,1)<42.or.size(p%cofgen,2)/=n)return
        if(p%elastic_storage_active.or.p%ksatexm_extension_enabled.or.p%conductivity_power_tail_enabled.or. &
           p%continuous_saturation_conductivity)return
        if(.not.charge(n))return
        call provider%evaluate(head,theta,k,c,dk)
        if(any(theta/=stored_theta).or.any(.not.ieee_is_finite(theta)))return
        allocate(local%phase(n),local%positive_deficit(n),local%stored_deficit(n),local%rounding_allowance(n))
        do i=1,n
          if(.not.charge(1))return
          ts=p%cofgen(2,i);a=p%cofgen(41,i);ab=p%cofgen(42,i)
          if(any(.not.ieee_is_finite([ts,a,ab])).or.ts<=0)return
          local%stored_deficit(i)=ts-stored_theta(i)
          local%rounding_allowance(i)=8*epsilon(1d0)*abs(ts)
          local%positive_deficit(i)=0
          if(head(i)<0)then
            ! This explicit rational branch is the one actually selected by
            ! b110_watcon. Its derivative ab/(1+a*h)^2 is strictly positive.
            if(.not.ieee_is_finite(p%cofgen(9,i)))return
            if(p%cofgen(9,i)>-1d-2.or.head(i)<1.05d0*p%cofgen(9,i).or.ab<=0)return
            den=1+a*head(i)
            if(.not.ieee_is_finite(den).or.den<=0)return
            d=-ab*head(i)/den
            if(.not.ieee_is_finite(d).or.d<=0)return
            if(stored_theta(i)>ts.or.abs(local%stored_deficit(i)-d)>local%rounding_allowance(i))return
            local%phase(i)=MACRO_PHASE_UNSATURATED;local%positive_deficit(i)=d
          else
            if(stored_theta(i)/=ts)return
            local%phase(i)=MACRO_PHASE_SATURATED
            if(head(i)==0)local%phase(i)=MACRO_PHASE_BOUNDARY
          endif
        enddo
      end associate
    class default
      return
    end select
    local%valid=.true.;local%status=1;local%work_used=evidence%work_used;evidence=local
  contains
    logical function charge(amount) result(ok)
      integer,intent(in)::amount
      ok=amount<=limit-evidence%work_used
      if(ok)then
        evidence%work_used=evidence%work_used+amount
      else
        evidence%work_used=limit+1;evidence%status=2
      endif
    end function
  end subroutine
end module
