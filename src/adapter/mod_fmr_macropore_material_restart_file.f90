! Experimental same-platform file adapter for the explicitly selected material
! operator. FMR/kernel own provenance and restore; this unit owns bounded I/O.
module mod_fmr_macropore_material_restart_file
  use,intrinsic::iso_fortran_env,only:int8,int32,int64,real64,iostat_end
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_kernel_transactions,only:kernel_committed_state_t
  use mod_fmr_runtime_core,only:fmr_logical_column_t,fmr_template_t,FMR_OPTIONAL_STATE_LAYOUT_MACROPORE, &
    FMR_NUMERICAL_CONTINUATION_NONE,FMR_SOLUTE_STATE_LAYOUT_NONE,FMR_BACKEND_SERIALIZED_REFERENCE
  use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_state_t
  use mod_fmr_macropore_configuration,only:fmr_macropore_physical_config_t
  use mod_fmr_committed_restart,only:fmr_committed_restart_bundle_t,fmr_export_committed_restart, &
    fmr_restore_committed_restart,FMR_RESTART_OK
  use mod_macropore_material_codec,only:encode_macropore_material_words,decode_macropore_material_words, &
    encode_macropore_standard_words,decode_macropore_standard_words
  implicit none
  private
  integer,parameter,public::MACRO_FILE_OK=0,MACRO_FILE_INVALID=1,MACRO_FILE_IO=2,MACRO_FILE_CHECKSUM=3
  integer(int64),parameter::MAGIC=int(z'53354D4D30303031',int64),VERSION=1,MAX_BYTES=34603008
  public::write_fmr_macropore_material_restart,read_fmr_macropore_material_restart
  public::write_fmr_macropore_standard_restart,read_fmr_macropore_standard_restart
contains
  subroutine write_fmr_macropore_material_restart(path,column,template,parameter_id,config,owner,status)
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(in)::owner
    integer,intent(out)::status
    call write_restart(path,column,template,parameter_id,config,owner,status,.false.)
  end subroutine

  subroutine write_fmr_macropore_standard_restart(path,column,template,parameter_id,config,owner,status)
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(in)::owner
    integer,intent(out)::status
    call write_restart(path,column,template,parameter_id,config,owner,status,.true.)
  end subroutine

  subroutine read_fmr_macropore_material_restart(path,column,template,parameter_id,config,owner,status)
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(inout)::owner
    integer,intent(out)::status
    call read_restart(path,column,template,parameter_id,config,owner,status,.false.)
  end subroutine

  subroutine read_fmr_macropore_standard_restart(path,column,template,parameter_id,config,owner,status)
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(inout)::owner
    integer,intent(out)::status
    call read_restart(path,column,template,parameter_id,config,owner,status,.true.)
  end subroutine

  function template_words(t) result(w)
    type(fmr_template_t),intent(in)::t
    integer(int64)::w(9)
    w=[t%template_id,t%physics_topology_id,t%vertical_layout_id,t%state_layout_id,t%solver_interface_id, &
      t%optional_state_layout_id,t%solute_state_layout_id,t%numerical_continuation_layout_id,int(t%compatible_backend_id,int64)]
  end function

  logical function template_supported(t) result(ok)
    type(fmr_template_t),intent(in)::t
    ok=t%optional_state_layout_id==FMR_OPTIONAL_STATE_LAYOUT_MACROPORE.and. &
      t%numerical_continuation_layout_id==FMR_NUMERICAL_CONTINUATION_NONE.and. &
      t%solute_state_layout_id==FMR_SOLUTE_STATE_LAYOUT_NONE.and. &
      t%compatible_backend_id==FMR_BACKEND_SERIALIZED_REFERENCE
  end function

  logical function physical_supported(q,c,time,standard) result(ok)
    type(fmr_b110_physical_state_t),intent(in)::q
    type(fmr_macropore_physical_config_t),intent(in)::c
    real(real64),intent(in)::time
    logical,intent(in)::standard
    integer::n
    ok=.false.;n=q%active_nodes
    if(n<1.or.n>20000.or..not.ieee_is_finite(time))return
    if(.not.allocated(q%pressure_head).or..not.allocated(q%water_content))return
    if(size(q%pressure_head)/=n.or.size(q%water_content)/=n)return
    if(any(.not.ieee_is_finite(q%pressure_head)).or.any(.not.ieee_is_finite(q%water_content)))return
    if(any(q%water_content<0).or.any(q%water_content>1))return
    if(.not.ieee_is_finite(q%ponding_depth).or..not.ieee_is_finite(q%groundwater_level))return
    if(q%ponding_depth<0)return
    ! Every other physical store must be added explicitly to a future format.
    ! Never export a partial state under the appearance of a full restart.
    if(allocated(q%snow).or.allocated(q%soil_temperature).or.allocated(q%salt).or.allocated(q%rutter).or. &
      allocated(q%hysteresis).or.allocated(q%reactive_solute).or.allocated(q%micro_drought_factor_carry))return
    if(.not.allocated(q%macropore))return
    if(standard)then
      if(allocated(c%owned_material).or.allocated(q%macropore%material_history))return
    else
      if(.not.allocated(c%owned_material))return
    endif
    if(.not.c%valid_for_nodes(n))return
    if(.not.c%matches_material_state(q%macropore))return
    if(.not.standard)then
      if(.not.allocated(q%macropore%material_history))return
      if(q%macropore%material_history%accepted_day/=time)return
    endif
    ok=.true.
  end function

  subroutine write_restart(path,column,template,parameter_id,config,owner,status,standard)
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(in)::owner
    integer,intent(out)::status
    logical,intent(in)::standard
    type(fmr_committed_restart_bundle_t)::b
    integer(int64),allocatable::words(:),material(:)
    integer(int8),allocatable::bytes(:)
    integer(int64)::count
    integer(int32)::checksum
    integer::n,u,io,close_io
    logical::ok
    status=MACRO_FILE_INVALID
    if(column%state_handle/=1.or..not.template_supported(template))return
    call fmr_export_committed_restart([column],[template],[owner],parameter_id,b,ok,io)
    if(.not.ok.or.io/=FMR_RESTART_OK)return
    associate(r=>b%records(1))
      if(.not.r%time_bound)return
      select type(q=>r%physical_state)
      type is(fmr_b110_physical_state_t)
        if(.not.physical_supported(q,config,r%committed_time,standard))return
        if(standard)then
          call encode_macropore_standard_words(q%macropore,material,ok)
        else
          call encode_macropore_material_words(q%macropore,material,ok)
        endif
        if(.not.ok)return
        n=q%active_nodes;count=26_int64+2_int64*n+size(material,kind=int64)
        if(8*count+4>MAX_BYTES)return
        allocate(words(count),stat=io)
        if(io/=0)return
        words(:15)=[MAGIC,merge(2_int64,VERSION,standard),int(b%schema_version,int64),parameter_id,int(r%schema_version,int64), &
          int(r%kernel_schema_version,int64),r%column_id,r%parameter_ref,r%forcing_handle,r%lineage_id,r%revision, &
          transfer(r%committed_time,0_int64),1_int64,int(n,int64),size(material,kind=int64)]
        words(16:24)=template_words(template)
        words(25:26)=transfer([q%ponding_depth,q%groundwater_level],[0_int64],2)
        words(27:26+n)=transfer(q%pressure_head,[0_int64],n)
        words(27+n:26+2*n)=transfer(q%water_content,[0_int64],n)
        words(27+2*n:)=material
      class default
        return
      end select
    end associate
    bytes=transfer(words,[0_int8],8*size(words));checksum=crc32(bytes)
    ! Immutable checkpoint creation: semantic refusal never touches a path,
    ! and an existing checkpoint is never replaced by this adapter.
    status=MACRO_FILE_IO
    open(newunit=u,file=path,access='stream',form='unformatted',status='new',action='write',iostat=io)
    if(io/=0)return
    write(u,iostat=io)bytes,checksum
    close(u,iostat=close_io)
    if(io==0.and.close_io==0)status=MACRO_FILE_OK
  end subroutine

  subroutine read_restart(path,column,template,parameter_id,config,owner,status,standard)
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(inout)::owner
    integer,intent(out)::status
    logical,intent(in)::standard
    type(fmr_committed_restart_bundle_t)::b
    type(kernel_committed_state_t)::trial(1)
    type(fmr_b110_physical_state_t)::q
    integer(int8),allocatable::bytes(:)
    integer(int64),allocatable::words(:)
    integer(int64)::length,count,nm
    integer(int32)::expected
    integer(int8)::extra
    integer::n,u,io,close_io,end_io
    logical::ok
    status=MACRO_FILE_INVALID
    if(owner%ready().or.column%state_handle/=1.or..not.template_supported(template))return
    status=MACRO_FILE_IO
    inquire(file=path,size=length,iostat=io)
    if(io/=0)return
    status=MACRO_FILE_INVALID
    if(length<212.or.length>MAX_BYTES)return
    if(mod(length-4,8_int64)/=0)return
    allocate(bytes(length),stat=io)
    if(io/=0)return
    status=MACRO_FILE_IO
    open(newunit=u,file=path,access='stream',form='unformatted',status='old',action='read',iostat=io)
    if(io/=0)return
    read(u,iostat=io)bytes
    end_io=0
    if(io==0)read(u,iostat=end_io)extra
    close(u,iostat=close_io)
    if(io/=0.or.close_io/=0)return
    status=MACRO_FILE_INVALID
    if(end_io/=iostat_end)return
    ! Decode exactly the bytes whose CRC was checked, without reopening the
    ! path or rereading mutable on-disk fields after integrity validation.
    expected=transfer(bytes(length-3:length),0_int32)
    status=MACRO_FILE_CHECKSUM
    if(crc32(bytes(:length-4))/=expected)return
    status=MACRO_FILE_INVALID
    count=(length-4)/8;words=transfer(bytes(:length-4),[0_int64],int(count))
    if(words(1)/=MAGIC.or.words(2)/=merge(2_int64,VERSION,standard).or.words(4)/=parameter_id)return
    if(any(words(16:24)/=template_words(template)).or.words(13)/=1)return
    if(words(14)<1.or.words(14)>20000.or.words(15)<1.or.words(15)>4194304)return
    n=int(words(14));nm=words(15)
    if(count/=26+2_int64*n+nm)return
    if(any(words([3,5,6])<0).or.any(words([3,5,6])>int(huge(0),int64)))return
    if(.not.finite_word(words(12)))return
    do io=25,26+2*n
      if(.not.finite_word(words(io)))return
    enddo
    q%active_nodes=n;q%ponding_depth=transfer(words(25),0d0);q%groundwater_level=transfer(words(26),0d0)
    q%pressure_head=transfer(words(27:26+n),[0d0],n)
    q%water_content=transfer(words(27+n:26+2*n),[0d0],n)
    allocate(q%macropore)
    if(standard)then
      call decode_macropore_standard_words(words(27+2*n:),q%macropore,ok)
    else
      call decode_macropore_material_words(words(27+2*n:),q%macropore,ok)
    endif
    if(.not.ok)return
    if(.not.physical_supported(q,config,transfer(words(12),0d0),standard))return
    b%schema_version=int(words(3));b%parameter_set_identity=words(4);allocate(b%records(1))
    associate(r=>b%records(1))
      r%schema_version=int(words(5));r%kernel_schema_version=int(words(6));r%column_id=words(7)
      r%parameter_ref=words(8);r%forcing_handle=words(9);r%lineage_id=words(10);r%revision=words(11)
      r%committed_time=transfer(words(12),0d0);r%time_bound=.true.;r%template_identity=template
      allocate(r%physical_state,source=q)
    end associate
    call fmr_restore_committed_restart(b,parameter_id,[column],[template],trial,ok,io)
    if(.not.ok.or.io/=FMR_RESTART_OK)return
    owner=trial(1);status=MACRO_FILE_OK
  end subroutine

  pure logical function finite_word(word) result(finite)
    integer(int64),intent(in)::word
    finite=iand(word,int(z'7FF0000000000000',int64))/=int(z'7FF0000000000000',int64)
  end function

  function crc32(bytes) result(crc)
    integer(int8),intent(in)::bytes(:)
    integer(int32)::crc,table(0:255),entry
    integer::i,j,k
    ! Same reflected CRC-32/ISO-HDLC algorithm as the existing joint adapters.
    do k=0,255
      entry=int(k,int32)
      do j=1,8
        entry=ieor(shiftr(entry,1),iand(-iand(entry,1_int32),int(z'EDB88320',int32)))
      enddo
      table(k)=entry
    enddo
    crc=not(0_int32)
    do i=1,size(bytes)
      k=int(iand(ieor(crc,int(bytes(i),int32)),255_int32))
      crc=ieor(shiftr(crc,8),table(k))
    enddo
    crc=not(crc)
  end function
end module
