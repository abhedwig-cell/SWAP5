module mod_macropore_material_reference
  use,intrinsic::iso_fortran_env,only:real64
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite,ieee_next_after
  implicit none
  private

  type,public::macropore_wall_geometry_epoch_t
    real(real64)::begin_day=0.0_real64,end_day=0.0_real64
    real(real64)::volume_begin_cm=0.0_real64,volume_end_cm=0.0_real64
    real(real64)::height_cm=0.0_real64,diameter_cm=0.0_real64
    real(real64)::nominal_wall_fraction=0.0_real64,matrix_reference_fraction=0.0_real64
  end type

  integer,parameter,public::MATERIAL_REFERENCE_INVALID=0,MATERIAL_REFERENCE_AVAILABLE=1
  integer,parameter,public::MATERIAL_REFERENCE_WORK_LIMIT=2,MATERIAL_REFERENCE_PANEL_LIMIT=3
  integer,parameter,public::MATERIAL_REFERENCE_ROUNDOFF_LIMIT=4

  type,public::macropore_material_reference_increment_t
    logical::valid=.false.
    integer::status=MATERIAL_REFERENCE_INVALID,work_used=0,panels=0
    real(real64)::increment=0.0_real64,lower=0.0_real64,upper=0.0_real64
    real(real64)::analytic_remainder=0.0_real64,roundoff_allowance=0.0_real64
  end type

  public::evaluate_material_reference_increment
contains
  subroutine evaluate_material_reference_increment(epoch,birth_day,initial_sorptivity,material_length_cm, &
      first_day,last_day,absolute_tolerance,result,work_limit)
    ! Explicit history primitive, not an actual-water transfer or an owner
    ! commit. Capacity is affine on this declared geometry epoch. Integrate
    ! S0*P*(4/d)*length/(Fref*height)*sqrt(1-V(t)/height) d sqrt(t-birth).
    ! Birth/death and activation ownership remain with the coupled caller.
    type(macropore_wall_geometry_epoch_t),intent(in)::epoch
    real(real64),intent(in)::birth_day,initial_sorptivity,material_length_cm,first_day,last_day,absolute_tolerance
    type(macropore_material_reference_increment_t),intent(out)::result
    integer,intent(in),optional::work_limit
    integer,parameter::max_panels=256
    real(real64)::left(max_panels),right(max_panels),area(max_panels),error(max_panels)
    real(real64)::qdt,u0,u1,du,beta,alpha,r0,r1,delta_r,coefficient,total,remainder,roundoff
    real(real64)::fraction,volume,al,ar,el,er,mid,oldright
    integer::limit,n,worst,depth,span
    logical::ok

    result=macropore_material_reference_increment_t();limit=20000
    if(present(work_limit))limit=work_limit
    if(limit<1.or.limit>20000)return
    if(.not.all(ieee_is_finite([epoch%begin_day,epoch%end_day,epoch%volume_begin_cm,epoch%volume_end_cm, &
      epoch%height_cm,epoch%diameter_cm,epoch%nominal_wall_fraction,epoch%matrix_reference_fraction, &
      birth_day,initial_sorptivity,material_length_cm,first_day,last_day,absolute_tolerance])))return
    if(epoch%begin_day<0.0_real64.or.epoch%end_day<=epoch%begin_day.or.birth_day<0.0_real64)return
    if(epoch%height_cm<=0.0_real64.or.epoch%diameter_cm<=0.0_real64.or. &
      min(epoch%volume_begin_cm,epoch%volume_end_cm)<0.0_real64.or. &
      max(epoch%volume_begin_cm,epoch%volume_end_cm)>=epoch%height_cm)return
    if(epoch%nominal_wall_fraction<0.0_real64.or.epoch%nominal_wall_fraction>1.0_real64.or. &
      epoch%matrix_reference_fraction<=0.0_real64.or.epoch%matrix_reference_fraction>1.0_real64)return
    if(initial_sorptivity<0.0_real64.or.material_length_cm<0.0_real64.or.material_length_cm>epoch%height_cm)return
    if(first_day<max(epoch%begin_day,birth_day).or.last_day>epoch%end_day.or.last_day<first_day.or. &
      absolute_tolerance<=0.0_real64)return
    if(last_day==first_day.or.initial_sorptivity==0.0_real64.or.material_length_cm==0.0_real64.or. &
      epoch%nominal_wall_fraction==0.0_real64)then
      result%valid=.true.;result%status=MATERIAL_REFERENCE_AVAILABLE;return
    endif
    qdt=last_day-first_day;u0=sqrt(first_day-birth_day);u1=sqrt(last_day-birth_day)
    ! Keep the small positive root-age increment when subtraction of two
    ! old sqrt ages would lose it. Normalized coordinates never form u0+du.
    du=qdt/(u0+u1);beta=du/(u0+u1);alpha=1.0_real64-beta
    fraction=(first_day-epoch%begin_day)/(epoch%end_day-epoch%begin_day)
    volume=(1-fraction)*epoch%volume_begin_cm+fraction*epoch%volume_end_cm
    r0=(epoch%height_cm-volume)/epoch%height_cm
    fraction=(last_day-epoch%begin_day)/(epoch%end_day-epoch%begin_day)
    volume=(1-fraction)*epoch%volume_begin_cm+fraction*epoch%volume_end_cm
    r1=(epoch%height_cm-volume)/epoch%height_cm
    if(min(r0,r1)<=0.0_real64)return
    delta_r=r1-r0
    coefficient=initial_sorptivity*(4.0_real64/epoch%diameter_cm)*epoch%nominal_wall_fraction* &
      (material_length_cm/epoch%height_cm)/epoch%matrix_reference_fraction
    n=1;left(1)=0.0_real64;right(1)=1.0_real64
    call panel(left(1),right(1),area(1),error(1),ok)
    if(.not.ok)return
    do
      total=positive_pair_sum(area,1,n);remainder=positive_pair_sum(error,1,n)
      depth=0;span=1
      do while(span<n)
        span=2*span;depth=depth+1
      enddo
      ! Analytic frozen-real Simpson remainder plus an exposed floating-point
      ! allowance. This is not a formal IEEE/libm interval proof.
      roundoff=(64.0_real64+4.0_real64*depth)*epsilon(total)*abs(total)
      result%panels=n;result%analytic_remainder=remainder;result%roundoff_allowance=roundoff
      if(remainder+roundoff<=absolute_tolerance)exit
      if(roundoff>absolute_tolerance.and.remainder<absolute_tolerance/2)then
        result%status=MATERIAL_REFERENCE_ROUNDOFF_LIMIT;return
      endif
      if(n==max_panels)then
        result%status=MATERIAL_REFERENCE_PANEL_LIMIT;return
      endif
      worst=maxloc(error(:n),dim=1);mid=(left(worst)+right(worst))/2;oldright=right(worst)
      call panel(left(worst),mid,al,el,ok)
      if(.not.ok)return
      call panel(mid,oldright,ar,er,ok)
      if(.not.ok)return
      n=n+1;left(n)=mid;right(n)=oldright;area(n)=ar;error(n)=er
      right(worst)=mid;area(worst)=al;error(worst)=el
    enddo
    result%increment=total
    result%lower=max(0.0_real64,ieee_next_after(total-remainder-roundoff,-huge(total)))
    result%upper=ieee_next_after(total+remainder+roundoff,huge(total))
    result%valid=.true.;result%status=MATERIAL_REFERENCE_AVAILABLE
  contains
    subroutine panel(l,r,amount,bound,available)
      real(real64),intent(in)::l,r
      real(real64),intent(out)::amount,bound
      logical,intent(out)::available
      real(real64)::f0,f1,fm,g0,g1,w,c1,c2,dg,minimum,derivative4,discriminant,scale_d
      integer::k
      real(real64)::x(3),value(3),s
      available=.false.;amount=0.0_real64;bound=0.0_real64
      x=[l,(l+r)/2,r]
      do k=1,3
        result%work_used=result%work_used+1
        if(result%work_used>limit)then
          result%status=MATERIAL_REFERENCE_WORK_LIMIT;return
        endif
        s=x(k)*(alpha+beta*x(k))
        value(k)=(1-s)*r0+s*r1
        if(value(k)<=0.0_real64)return
        if(k==1)g0=value(k)
        if(k==3)g1=value(k)
        value(k)=sqrt(value(k))
      enddo
      f0=value(1);fm=value(2);f1=value(3);w=r-l
      amount=coefficient*du*w*(f0+4*fm+f1)/6
      minimum=min(g0,g1)
      c1=delta_r*w*(alpha+2*beta*l);c2=delta_r*beta*w*w
      dg=max(abs(c1),abs(c1+2*c2))
      ! For sqrt(g), D=4*c0*c2-c1^2 is constant and
      ! f''''=-3*D*c2/(4*g^2.5)+15*D*(g')^2/(16*g^3.5).
      ! This also recognizes the exactly linear sqrt-age limit D=0.
      scale_d=abs(4*g0*c2)+c1*c1
      discriminant=abs(4*g0*c2-c1*c1)+16*epsilon(g0)*scale_d
      derivative4=discriminant*(.75_real64*abs(c2)/minimum**2.5_real64+ &
        (15.0_real64/16.0_real64)*dg*dg/minimum**3.5_real64)
      bound=abs(coefficient*du*w)*derivative4/2880.0_real64
      available=.true.
    end subroutine
  end subroutine evaluate_material_reference_increment

  recursive pure function positive_pair_sum(values,first,last) result(total)
    real(real64),intent(in)::values(:)
    integer,intent(in)::first,last
    real(real64)::total
    integer::middle
    if(first==last)then
      total=values(first)
    else
      middle=(first+last)/2
      total=positive_pair_sum(values,first,middle)+positive_pair_sum(values,middle+1,last)
    endif
  end function positive_pair_sum
end module mod_macropore_material_reference
