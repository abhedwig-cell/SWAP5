module science03_sat_fd_increment_adversary
  use,intrinsic::iso_fortran_env,only:real64
  use mod_soil_water_solver_contract,only:constitutive_hydraulics_provider_t
  implicit none
  type,extends(constitutive_hydraulics_provider_t)::increment_adversary_t
    class(constitutive_hydraulics_provider_t),pointer::base=>null()
    real(real64)::anchor=0
  contains
    procedure::evaluate=>same_values
    procedure::evaluate_water_content_increment=>different_increment
  end type
contains
  subroutine same_values(self,pressure_head,water_content,conductivity,capacity,dconductivity_dhead)
    class(increment_adversary_t),intent(in)::self
    real(real64),intent(in)::pressure_head(:)
    real(real64),intent(out)::water_content(:),conductivity(:),capacity(:),dconductivity_dhead(:)
    call self%base%evaluate(pressure_head,water_content,conductivity,capacity,dconductivity_dhead)
  end subroutine
  subroutine different_increment(self,pressure_head,previous_pressure_head,water_content,previous_water_content,increment)
    class(increment_adversary_t),intent(in)::self
    real(real64),intent(in)::pressure_head(:),previous_pressure_head(:),water_content(:),previous_water_content(:)
    real(real64),intent(out)::increment(:)
    call self%base%evaluate_water_content_increment(pressure_head,previous_pressure_head,water_content,previous_water_content,increment)
    increment(2)=increment(2)+1d-4*(pressure_head(2)-self%anchor)
  end subroutine
end module
