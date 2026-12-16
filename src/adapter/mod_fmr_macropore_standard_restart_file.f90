! Standard macro native file adapter; existing FMR owns identity and publication.
module mod_fmr_macropore_standard_restart_file
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_kernel_transactions,only:kernel_committed_state_t
  use mod_fmr_runtime_core,only:fmr_logical_column_t,fmr_template_t
  use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_state_t
  use mod_fmr_macropore_configuration,only:fmr_macropore_physical_config_t
  use mod_macropore_standard_codec,only:encode_macropore_standard_words,decode_macropore_standard_words
  use mod_fmr_macropore_restart_container,only:write_fmr_macropore_container,read_fmr_macropore_container, &
    MACRO_FILE_OK,MACRO_FILE_INVALID,MACRO_FILE_IO,MACRO_FILE_CHECKSUM
  implicit none
  private
  public::write_fmr_macropore_standard_restart,read_fmr_macropore_standard_restart
  public::validate_standard
  public::MACRO_FILE_OK,MACRO_FILE_INVALID,MACRO_FILE_IO,MACRO_FILE_CHECKSUM
contains
  subroutine write_fmr_macropore_standard_restart(path,column,template,parameter_id,config,owner,status)
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(in)::owner
    integer,intent(out)::status
    call write_fmr_macropore_container(path,column,template,parameter_id,config,owner,status,2_int64, &
      encode_macropore_standard_words,validate_standard)
  end subroutine

  subroutine read_fmr_macropore_standard_restart(path,column,template,parameter_id,config,owner,status)
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(inout)::owner
    integer,intent(out)::status
    call read_fmr_macropore_container(path,column,template,parameter_id,config,owner,status,2_int64, &
      decode_macropore_standard_words,validate_standard)
  end subroutine

  logical function validate_standard(q,c,time) result(ok)
    type(fmr_b110_physical_state_t),intent(in)::q
    type(fmr_macropore_physical_config_t),intent(in)::c
    real(real64),intent(in)::time
    integer(int64)::expected
    ok=.false.
    if(.not.allocated(q%macropore))return
    if(.not.q%macropore%ready())return
    expected=int(storage_size(0)/8,int64)*q%macropore%num_domains+ &
      8_int64*(5_int64*q%macropore%num_domains*q%macropore%num_nodes+q%macropore%num_nodes)
    ! The existing byte-inventory contract detects any unrepresented extension
    ! without importing an experimental history type into the standard codec.
    ok=q%macropore%payload_bytes()==expected
  end function
end module
