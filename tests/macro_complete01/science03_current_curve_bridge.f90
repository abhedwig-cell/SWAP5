module science03_current_curve_bridge
  use,intrinsic::iso_c_binding,only:c_ptr,c_null_ptr,c_associated,c_f_pointer,c_loc,c_int,c_char,c_null_char
  use,intrinsic::iso_fortran_env,only:int64,real128
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference,only:macropore_history_reference_config_t
  use mod_macropore_current_reference_curve
  implicit none
  private
  public::science03_curve_create,science03_curve_query,science03_curve_bound,science03_curve_destroy
contains
  subroutine science03_curve_create(path,length,limit,handle,status,work,order1,order2) bind(C)
    character(c_char),intent(in)::path(*)
    integer(c_int),value::length,limit
    type(c_ptr),intent(out)::handle
    integer(c_int),intent(out)::status,work,order1,order2
    type(current_reference_curve_t),pointer::curve
    type(current_reference_curve_report_t)::r
    type(macropore_continuation_state_t)::state
    type(macropore_history_reference_config_t)::config
    integer(int64),allocatable::words(:)
    character(2048)::file
    integer::i,bytes,unit,ios
    logical::ok
    handle=c_null_ptr;status=0;work=0;order1=0;order2=0
    if(length<1.or.length>len(file))return
    file=' '
    do i=1,length
      file(i:i)=path(i)
    enddo
    inquire(file=trim(file),size=bytes,iostat=ios)
    if(ios/=0.or.bytes<=0.or.mod(bytes,8)/=0)return
    allocate(words(bytes/8))
    open(newunit=unit,file=trim(file),access='stream',form='unformatted',status='old',iostat=ios)
    if(ios/=0)return
    read(unit,iostat=ios)words;close(unit)
    if(ios/=0)return
    call decode_macropore_material_words(words,state,ok)
    if(.not.ok)return
    ! Qualification bridge for the declared original fixture only. The
    ! actual process API always takes the caller's typed config directly.
    config%physics_identity=state%material_history%physics_identity
    config%source_rule_identity=state%material_history%source_rule_identity
    config%theta_s=[.405d0,.405d0];config%theta_r=[.055d0,.055d0]
    config%sorptivity_max=spread(2.129973435840454d0,1,2)
    config%sorptivity_alpha=spread(.7873493975544719d0,1,2)
    config%height_cm=[1d0,1d0];config%diameter_cm=[10d0,10d0]
    allocate(config%nominal_wall_fraction(2,2));config%nominal_wall_fraction=.5d0
    allocate(curve)
    call prepare_current_reference_curve(state,config,1,curve,r,int(limit))
    status=r%status;work=r%work_used;order1=r%orders(1);order2=r%orders(2)
    if(r%available)then
      handle=c_loc(curve)
    else
      deallocate(curve)
    endif
  end subroutine

  subroutine science03_curve_query(handle,delta_text,delta_length,error_text,error_length,limit,status,work,value,error,echo) bind(C)
    type(c_ptr),value::handle
    character(c_char),intent(in)::delta_text(*),error_text(*)
    integer(c_int),value::delta_length,error_length,limit
    integer(c_int),intent(out)::status,work
    character(c_char),intent(out)::value(64),error(64),echo(64)
    type(current_reference_curve_t),pointer::curve
    type(current_reference_curve_report_t)::r
    real(real128)::delta,de
    logical::ok
    status=0;work=0;value=c_null_char;error=c_null_char;echo=c_null_char
    if(.not.c_associated(handle))return
    call parse_number(delta_text,delta_length,delta,ok);if(.not.ok)return
    call parse_number(error_text,error_length,de,ok);if(.not.ok)return
    call c_f_pointer(handle,curve)
    call evaluate_current_reference_delta(curve,delta,r,int(limit),de)
    status=r%status;work=r%work_used
    call encode_number(r%value,value);call encode_number(r%error_allowance,error);call encode_number(delta,echo)
  end subroutine

  subroutine science03_curve_bound(handle,centre_text,centre_length,radius_text,radius_length,limit,status,work,value,error,echo) bind(C)
    type(c_ptr),value::handle
    character(c_char),intent(in)::centre_text(*),radius_text(*)
    integer(c_int),value::centre_length,radius_length,limit
    integer(c_int),intent(out)::status,work
    character(c_char),intent(out)::value(64),error(64),echo(64)
    type(current_reference_curve_t),pointer::curve
    type(current_reference_curve_report_t)::r
    real(real128)::centre,radius
    logical::ok
    status=0;work=0;value=c_null_char;error=c_null_char;echo=c_null_char
    if(.not.c_associated(handle))return
    call parse_number(centre_text,centre_length,centre,ok);if(.not.ok)return
    call parse_number(radius_text,radius_length,radius,ok);if(.not.ok)return
    call c_f_pointer(handle,curve)
    call bound_current_reference_rate(curve,centre,radius,r,int(limit))
    status=r%status;work=r%work_used
    call encode_number(r%value,value);call encode_number(r%error_allowance,error);call encode_number(centre,echo)
  end subroutine

  subroutine science03_curve_destroy(handle) bind(C)
    type(c_ptr),intent(inout)::handle
    type(current_reference_curve_t),pointer::curve
    if(c_associated(handle))then
      call c_f_pointer(handle,curve);deallocate(curve);handle=c_null_ptr
    endif
  end subroutine

  subroutine parse_number(text,length,number,ok)
    character(c_char),intent(in)::text(*)
    integer(c_int),intent(in)::length
    real(real128),intent(out)::number
    logical,intent(out)::ok
    character(256)::buffer
    integer::i,ios
    number=0;ok=.false.
    if(length<1.or.length>len(buffer))return
    buffer=' '
    do i=1,length
      buffer(i:i)=text(i)
    enddo
    read(buffer,*,iostat=ios)number;ok=ios==0
  end subroutine
  subroutine encode_number(number,text)
    real(real128),intent(in)::number
    character(c_char),intent(out)::text(64)
    character(48)::buffer
    integer::i
    write(buffer,'(es48.37e4)')number;text=c_null_char
    do i=1,len(buffer)
      text(i)=buffer(i:i)
    enddo
  end subroutine
end module
