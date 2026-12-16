program material_contract
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_restricted_soil_temperature
 implicit none
 include 'qualified_material_parameters.inc'
 type(soil_temperature_parameters_t)::p,bad
 real(real64)::theta(n),cp(n),k(n),refcp(n),refk(n),small(n-1),cp_error,k_error
 integer::status,j,refusals
 call initialize_soil_temperature_parameters(dz,dist,theta_sat,fq,fc,fo,p,status)
 if(status/=SOIL_TEMP_OK)error stop 'canonical constructor'
 cp_error=0; k_error=0; refusals=0
 do j=1,7
  select case(j)
  case(1);theta=0.0_real64
  case(2);theta=0.01_real64
  case(3);theta=0.02_real64
  case(4);theta=0.035_real64
  case(5);theta=0.05_real64
  case(6);theta=theta_sat
  case(7);theta=[.01_real64,.018_real64,.03_real64,.06_real64,.2_real64]
  end select
  call independent_devries(theta,refcp,refk)
  call evaluate_soil_temperature_material(p,theta,cp,k,status)
  if(status/=SOIL_TEMP_OK)error stop 'valid material rejected'
  cp_error=max(cp_error,maxval(abs(cp-refcp)));k_error=max(k_error,maxval(abs(k-refk)))
  if(cp_error>1e-12_real64.or.k_error>1e-10_real64)error stop 'independent material law differs'
 end do
 ! Each failed call clears the entire profile even when an invalid last cell
 ! is encountered after the private evaluator has already calculated others.
 theta=.2_real64;theta(n)=ieee_value(0.0_real64,ieee_quiet_nan)
 call evaluate_soil_temperature_material(p,theta,cp,k,status);call refused()
 theta=.2_real64;theta(n)=theta_sat(n)+.1_real64
 call evaluate_soil_temperature_material(p,theta,cp,k,status);call refused()
 theta=.2_real64;theta(n)=-.1_real64
 call evaluate_soil_temperature_material(p,theta,cp,k,status);call refused()
 call evaluate_soil_temperature_material(bad,theta,cp,k,status);call refused()
 bad=p;deallocate(bad%node_depth_cm)
 call evaluate_soil_temperature_material(bad,theta,cp,k,status);call refused()
 bad=p;bad%fk_qco_dry(n)=bad%fk_qco_dry(n)+1
 call evaluate_soil_temperature_material(bad,theta,cp,k,status);call refused()
 bad=p;bad%theta_sat(n)=ieee_value(0.0_real64,ieee_quiet_nan)
 call evaluate_soil_temperature_material(bad,theta,cp,k,status);call refused()
 bad=p;bad%dz_cm(n)=-1
 call evaluate_soil_temperature_material(bad,theta,cp,k,status);call refused()
 theta=.2_real64
 call evaluate_soil_temperature_material(p,theta(:n-1),cp,k,status);call refused()
 small=-1
 call evaluate_soil_temperature_material(p,theta,small,k,status)
 if(status==SOIL_TEMP_OK.or.any(small/=0).or.any(k/=0))error stop 'output shape atomic refusal'
 refusals=refusals+1
 call evaluate_soil_temperature_material(p,theta,cp,k,status)
 if(status/=SOIL_TEMP_OK)error stop 'refusal poisoned original material'
 call independent_devries(theta,refcp,refk)
 if(any(cp/=refcp).or.maxval(abs(k-refk))>1e-10_real64)error stop 'material query mutated parameters'
 print '(a,i0)','ATOMIC_REFUSALS=',refusals
 print '(a,es26.17e3)','MAX_CAPACITY_ERROR=',cp_error
 print '(a,es26.17e3)','MAX_CONDUCTIVITY_ERROR=',k_error
 print '(a)','REAL_MATERIAL_INTERFACE_INDEPENDENT_ORACLE_AND_ATOMIC_REFUSAL_PASS'
contains
 subroutine refused()
  if(status==SOIL_TEMP_OK.or.any(cp/=0).or.any(k/=0))error stop 'non-atomic material refusal'
  refusals=refusals+1
 end subroutine
 include 'qualified_material_oracle.inc'
end program

