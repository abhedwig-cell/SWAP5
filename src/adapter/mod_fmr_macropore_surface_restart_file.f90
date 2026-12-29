! Explicit standard macro/Rutter/Boesten compound format. Shared IO and FMR
! retain integrity, lineage, revision, template and publication ownership.
module mod_fmr_macropore_surface_restart_file
  use,intrinsic::iso_fortran_env,only:int64
  use mod_fmr_serialized_reference_backend,only:fmr_b110_physical_parameters_t
  use mod_kernel_transactions,only:kernel_committed_state_t
  use mod_fmr_runtime_core,only:fmr_logical_column_t,fmr_template_t
  use mod_fmr_macropore_configuration,only:fmr_macropore_physical_config_t
  use mod_macropore_standard_codec,only:encode_macropore_standard_words,decode_macropore_standard_words
  use mod_fmr_macropore_standard_restart_file,only:validate_standard
  use mod_fmr_macropore_restart_container,only:write_fmr_macropore_container,read_fmr_macropore_container, &
    MACRO_FILE_OK,MACRO_FILE_INVALID,MACRO_FILE_IO,MACRO_FILE_CHECKSUM
  implicit none
  private
  public::write_fmr_macropore_surface_restart,read_fmr_macropore_surface_restart
  public::write_fmr_certified_macropore_surface_restart,read_fmr_certified_macropore_surface_restart
  public::MACRO_FILE_OK,MACRO_FILE_INVALID,MACRO_FILE_IO,MACRO_FILE_CHECKSUM
contains
  subroutine write_fmr_macropore_surface_restart(path,column,template,parameter_id,config,owner,status)
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(in)::owner
    integer,intent(out)::status
    call write_fmr_macropore_container(path,column,template,parameter_id,config,owner,status,3_int64, &
      encode_macropore_standard_words,validate_standard)
  end subroutine
  subroutine read_fmr_macropore_surface_restart(path,column,template,parameter_id,config,owner,status)
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(inout)::owner
    integer,intent(out)::status
    call read_fmr_macropore_container(path,column,template,parameter_id,config,owner,status,3_int64, &
      decode_macropore_standard_words,validate_standard)
  end subroutine
  subroutine write_fmr_certified_macropore_surface_restart(path,column,template,parameter_id,config,owner,status)
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(in)::owner
    integer,intent(out)::status
    call write_fmr_macropore_container(path,column,template,parameter_id,config,owner,status,4_int64, &
      encode_macropore_standard_words,validate_standard)
  end subroutine
  subroutine read_fmr_certified_macropore_surface_restart(path,column,template,parameter_id,config,owner,status,parameters)
    type(fmr_b110_physical_parameters_t),intent(in)::parameters
    character(*),intent(in)::path
    type(fmr_logical_column_t),intent(in)::column
    type(fmr_template_t),intent(in)::template
    integer(int64),intent(in)::parameter_id
    type(fmr_macropore_physical_config_t),intent(in)::config
    type(kernel_committed_state_t),intent(inout)::owner
    integer,intent(out)::status
    call read_fmr_macropore_container(path,column,template,parameter_id,config,owner,status,4_int64, &
      decode_macropore_standard_words,validate_standard,parameters)
  end subroutine
end module
