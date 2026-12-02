program material_reference_probe
  use,intrinsic::iso_fortran_env,only:real64
  use mod_macropore_material_reference
  implicit none
  type(macropore_wall_geometry_epoch_t)::epoch
  type(macropore_material_reference_increment_t)::result
  real(real64)::birth,s0,length,first,last,tolerance,coefficient,volume,wall,stable_end,naive_age
  integer::limit
  character(2048)::filename
  call get_command_argument(1,filename)
  open(10,file=trim(filename),status='old',action='read')
  read(10,*)epoch%begin_day,epoch%end_day,epoch%volume_begin_cm,epoch%volume_end_cm, &
    epoch%height_cm,epoch%diameter_cm,epoch%nominal_wall_fraction,epoch%matrix_reference_fraction
  read(10,*)birth,s0,length,first,last,tolerance,limit
  close(10)
  call evaluate_material_reference_increment(epoch,birth,s0,length,first,last,tolerance,result,limit)
  stable_end=0;naive_age=0
  if(result%valid.and.last>first)then
    coefficient=s0*(4/epoch%diameter_cm)*epoch%nominal_wall_fraction*length/(epoch%height_cm*epoch%matrix_reference_fraction)
    volume=epoch%volume_begin_cm+(epoch%volume_end_cm-epoch%volume_begin_cm)* &
      (last-epoch%begin_day)/(epoch%end_day-epoch%begin_day)
    wall=sqrt(1-volume/epoch%height_cm)
    stable_end=coefficient*wall*(last-first)/(sqrt(last-birth)+sqrt(first-birth))
    naive_age=coefficient*wall*(sqrt(last-birth)-sqrt(first-birth))
  endif
  write(*,'(4I6,1X,*(ES26.17E3,1X))')merge(1,0,result%valid),result%status,result%work_used,result%panels, &
    result%increment,result%lower,result%upper,result%analytic_remainder,result%roundoff_allowance,stable_end,naive_age
end program
