! Shared bounded native FMR envelope. Codec/route selection is explicit;
! this unit owns IO/integrity and FMR retains provenance/publication authority.
module mod_fmr_macropore_restart_container
  use,intrinsic::iso_fortran_env,only:int8,int32,int64,real64,iostat_end
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_kernel_transactions,only:kernel_committed_state_t,kernel_parameter_identity_t, &
    kernel_reconstruct_committed_state_trusted,KERNEL_TRUSTED_RECONSTRUCTION_OK
  use mod_fmr_runtime_core,only:fmr_logical_column_t,fmr_template_t,FMR_OPTIONAL_STATE_LAYOUT_MACROPORE, &
    FMR_OPTIONAL_STATE_LAYOUT_RUTTER_BOESTEN_MACROPORE, &
    FMR_NUMERICAL_CONTINUATION_NONE,FMR_SOLUTE_STATE_LAYOUT_NONE,FMR_BACKEND_SERIALIZED_REFERENCE
  use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_state_t,fmr_b110_boesten_macropore_state_t,fmr_b110_physical_parameters_t
  use mod_restricted_surface_evaporation,only:boesten_evaporation_state_t
  use mod_macropore_surface_codec,only:MACRO_SURFACE_WORDS,encode_macropore_surface_fields,decode_macropore_surface_fields
  use mod_fmr_macropore_configuration,only:fmr_macropore_physical_config_t
  use mod_fmr_committed_restart,only:fmr_committed_restart_bundle_t,fmr_export_committed_restart, &
    fmr_restore_committed_restart,FMR_RESTART_OK
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  implicit none
  private
  integer,parameter,public::MACRO_FILE_OK=0,MACRO_FILE_INVALID=1,MACRO_FILE_IO=2,MACRO_FILE_CHECKSUM=3
  integer(int64),parameter::MAGIC=int(z'53354D4D30303031',int64),MAX_BYTES=34603008
  public::write_fmr_macropore_container,read_fmr_macropore_container
  abstract interface
    subroutine encode_macro_iface(state,words,ok)
      import::macropore_continuation_state_t,int64
      type(macropore_continuation_state_t),intent(in)::state
      integer(int64),allocatable,intent(out)::words(:)
      logical,intent(out)::ok
    end subroutine
    subroutine decode_macro_iface(words,state,ok)
      import::macropore_continuation_state_t,int64
      integer(int64),intent(in)::words(:)
      type(macropore_continuation_state_t),intent(inout)::state
      logical,intent(out)::ok
    end subroutine
    logical function validate_macro_iface(q,c,time) result(ok)
      import::fmr_b110_physical_state_t,fmr_macropore_physical_config_t,real64
      type(fmr_b110_physical_state_t),intent(in)::q
      type(fmr_macropore_physical_config_t),intent(in)::c
      real(real64),intent(in)::time
    end function
  end interface
contains
  function template_words(t) result(w)
    type(fmr_template_t),intent(in)::t
    integer(int64)::w(9)
    w=[t%template_id,t%physics_topology_id,t%vertical_layout_id,t%state_layout_id,t%solver_interface_id, &
      t%optional_state_layout_id,t%solute_state_layout_id,t%numerical_continuation_layout_id,int(t%compatible_backend_id,int64)]
  end function

  logical function template_supported(t,version) result(ok)
    type(fmr_template_t),intent(in)::t
    integer(int64),intent(in)::version
    logical::layout
    layout=t%optional_state_layout_id==FMR_OPTIONAL_STATE_LAYOUT_MACROPORE
    if(version>=3_int64)layout=t%optional_state_layout_id==FMR_OPTIONAL_STATE_LAYOUT_RUTTER_BOESTEN_MACROPORE
    ok=layout.and. &
      t%numerical_continuation_layout_id==FMR_NUMERICAL_CONTINUATION_NONE.and. &
      t%solute_state_layout_id==FMR_SOLUTE_STATE_LAYOUT_NONE.and. &
      t%compatible_backend_id==FMR_BACKEND_SERIALIZED_REFERENCE
  end function

  logical function physical_supported(q,c,time,with_surface) result(ok)
    type(fmr_b110_physical_state_t),intent(in)::q
    type(fmr_macropore_physical_config_t),intent(in)::c
    real(real64),intent(in)::time
    logical,intent(in)::with_surface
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
    if(allocated(q%rutter).neqv.with_surface)return
    if(allocated(q%snow).or.allocated(q%soil_temperature).or.allocated(q%salt).or. &
      allocated(q%hysteresis).or.allocated(q%reactive_solute).or.allocated(q%micro_drought_factor_carry))return
    if(.not.allocated(q%macropore))return
    if(.not.c%valid_for_nodes(n).or..not.q%macropore%ready())return
    if(q%macropore%num_nodes/=n.or.q%macropore%num_domains/=c%geometry%num_domains)return
    ok=.true.
  end function

  subroutine write_fmr_macropore_container(path,column,template,parameter_id,config,owner,status,version,encode,validate)
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(in)::owner
    integer,intent(out)::status
    integer(int64),intent(in)::version
    procedure(encode_macro_iface)::encode
    procedure(validate_macro_iface)::validate
    type(fmr_committed_restart_bundle_t)::b
    type(fmr_b110_physical_state_t)::physical
    integer(int64),allocatable::words(:),material(:),identity_words(:)
    type(kernel_parameter_identity_t)::identity
    logical::identity_available
    integer(int8),allocatable::bytes(:)
    integer(int64)::count
    integer(int64)::surface_words(MACRO_SURFACE_WORDS)
    integer(int32)::checksum
    integer::n,u,io,close_io
    logical::ok
    status=MACRO_FILE_INVALID
    if(column%state_handle/=1.or..not.template_supported(template,version))return
    call owner%certified_parameter_identity(identity,identity_available)
    if(version==4_int64)then
      if(.not.identity_available)return
      if(identity%parameter_set_id/=parameter_id.or.identity%heat_enabled)return
      if(.not.identity%matches(identity))return
      identity_words=[1_int64,identity%parameter_set_id,int(identity%active_nodes,int64),0_int64, &
        transfer(identity%z,[0_int64],identity%active_nodes),transfer(identity%dz,[0_int64],identity%active_nodes)]
    else
      ! Legacy envelopes have no certificate slot: never silently erase one.
      if(identity_available)return
    endif
    call fmr_export_committed_restart([column],[template],[owner],parameter_id,b,ok,io)
    if(.not.ok.or.io/=FMR_RESTART_OK)return
    associate(r=>b%records(1))
      if(.not.r%time_bound)return
      select type(q=>r%physical_state)
      type is(fmr_b110_physical_state_t)
        if(version>=3_int64)return
        physical=q
      type is(fmr_b110_boesten_macropore_state_t)
        if(version<3_int64.or..not.allocated(q%rutter))return
        physical=q%fmr_b110_physical_state_t
        call encode_macropore_surface_fields(q%boesten_evaporation,q%rutter,r%committed_time,surface_words,ok)
        if(.not.ok)return
      class default
        return
      end select
      associate(q=>physical)
        if(.not.physical_supported(q,config,r%committed_time,version>=3_int64))return
        if(.not.validate(q,config,r%committed_time))return
        call encode(q%macropore,material,ok)
        if(.not.ok)return
        if(version>=3_int64)material=[material,surface_words]
        if(version==4_int64)then
          if(identity%active_nodes/=q%active_nodes)return
          material=[material,identity_words]
        endif
        n=q%active_nodes;count=26_int64+2_int64*n+size(material,kind=int64)
        if(8*count+4>MAX_BYTES)return
        allocate(words(count),stat=io)
        if(io/=0)return
        words(:15)=[MAGIC,version,int(b%schema_version,int64),parameter_id,int(r%schema_version,int64), &
          int(r%kernel_schema_version,int64),r%column_id,r%parameter_ref,r%forcing_handle,r%lineage_id,r%revision, &
          transfer(r%committed_time,0_int64),1_int64,int(n,int64),size(material,kind=int64)]
        words(16:24)=template_words(template)
        words(25:26)=transfer([q%ponding_depth,q%groundwater_level],[0_int64],2)
        words(27:26+n)=transfer(q%pressure_head,[0_int64],n)
        words(27+n:26+2*n)=transfer(q%water_content,[0_int64],n)
        words(27+2*n:)=material
      end associate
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

  subroutine read_fmr_macropore_container(path,column,template,parameter_id,config,owner,status,version,decode,validate,parameters)
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(inout)::owner
    integer,intent(out)::status
    integer(int64),intent(in)::version
    procedure(decode_macro_iface)::decode
    procedure(validate_macro_iface)::validate
    type(fmr_b110_physical_parameters_t),intent(in),optional::parameters
    type(fmr_committed_restart_bundle_t)::b
    type(kernel_parameter_identity_t)::identity
    type(kernel_committed_state_t)::certified_owner
    integer::identity_count,identity_start,surface_start,identity_index
    type(kernel_committed_state_t)::trial(1)
    type(fmr_b110_physical_state_t)::q
    type(boesten_evaporation_state_t)::pair
    integer(int8),allocatable::bytes(:)
    integer(int64),allocatable::words(:)
    integer(int64)::length,count,nm
    integer(int32)::expected
    integer(int8)::extra
    integer::n,u,io,close_io,end_io,extra_words
    logical::ok
    status=MACRO_FILE_INVALID
    if(owner%ready().or.column%state_handle/=1.or..not.template_supported(template,version))return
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
    if(words(1)/=MAGIC.or.words(2)/=version.or.words(4)/=parameter_id)return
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
    extra_words=0
    if(version>=3_int64)extra_words=MACRO_SURFACE_WORDS
    identity_count=0
    if(version==4_int64)then
      if(.not.present(parameters))return
      identity_count=4+2*n;extra_words=extra_words+identity_count
      identity_start=int(count)-identity_count+1
      if(identity_start<27+2*n)return
      if(any(words(identity_start:identity_start+3)/=[1_int64,parameter_id,int(n,int64),0_int64]))return
      do identity_index=identity_start+4,int(count)
        if(.not.finite_word(words(identity_index)))return
      enddo
      identity%parameter_set_id=words(identity_start+1);identity%active_nodes=n;identity%heat_enabled=.false.
      identity%z=transfer(words(identity_start+4:identity_start+3+n),[0d0],n)
      identity%dz=transfer(words(identity_start+4+n:),[0d0],n)
      identity%valid=.true.
      if(.not.identity%matches(identity))return
    endif
    if(nm<=extra_words)return
    call decode(words(27+2*n:int(count)-extra_words),q%macropore,ok)
    if(.not.ok)return
    if(version>=3_int64)then
      allocate(q%rutter)
      surface_start=int(count)-identity_count-MACRO_SURFACE_WORDS+1
      call decode_macropore_surface_fields(words(surface_start:surface_start+MACRO_SURFACE_WORDS-1), &
        transfer(words(12),0d0),pair,q%rutter,ok)
      if(.not.ok)return
    endif
    if(.not.physical_supported(q,config,transfer(words(12),0d0),version>=3_int64))return
    if(.not.validate(q,config,transfer(words(12),0d0)))return
    b%schema_version=int(words(3));b%parameter_set_identity=words(4);allocate(b%records(1))
    associate(r=>b%records(1))
      r%schema_version=int(words(5));r%kernel_schema_version=int(words(6));r%column_id=words(7)
      r%parameter_ref=words(8);r%forcing_handle=words(9);r%lineage_id=words(10);r%revision=words(11)
      r%committed_time=transfer(words(12),0d0);r%time_bound=.true.;r%template_identity=template
      if(version>=3_int64)then
        allocate(fmr_b110_boesten_macropore_state_t::r%physical_state)
        select type(s=>r%physical_state)
        type is(fmr_b110_boesten_macropore_state_t)
          s%fmr_b110_physical_state_t=q
          s%boesten_evaporation=pair
        end select
      else
        allocate(r%physical_state,source=q)
      endif
    end associate
    call fmr_restore_committed_restart(b,parameter_id,[column],[template],trial,ok,io)
    if(.not.ok.or.io/=FMR_RESTART_OK)return
    if(version==4_int64)then
      ! The original identity comes from the same verified bytes, never from
      ! the caller's current parameters. Existing trusted reconstruction
      ! compares both and publishes only the complete certified owner.
      associate(record=>b%records(1))
        call kernel_reconstruct_committed_state_trusted(certified_owner,record%lineage_id,record%revision, &
          record%physical_state,record%committed_time,record%time_bound,ok,io,parameters,identity)
      end associate
      if(.not.ok.or.io/=KERNEL_TRUSTED_RECONSTRUCTION_OK)return
      owner=certified_owner
    else
      owner=trial(1)
    endif
    status=MACRO_FILE_OK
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
