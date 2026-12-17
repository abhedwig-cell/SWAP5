program winter_material_golden
 use iso_fortran_env,only:real64,int64
 use mod_restricted_soil_temperature
 implicit none
 type(soil_temperature_parameters_t)::p
 real(real64)::heat(4),conductivity(4),theta(4),v(13)
 integer(int64)::bits(8)
 integer::i,status
 call initialize_soil_temperature_parameters([1d0,2d0,3d0,4d0],[.5d0,1.5d0,2.5d0,3.5d0], &
  [.4d0,.4d0,.4d0,.4d0],[.3d0,.2d0,.1d0,.15d0],[.2d0,.3d0,.2d0,.15d0], &
  [.1d0,.1d0,.3d0,.3d0],p,status)
 if(status/=0)error stop 'native warm material fixture'
 v=[0d0,.01d0,nearest(.02d0,-1d0),.02d0,nearest(.02d0,1d0),.03d0,.04d0, &
  nearest(.05d0,-1d0),.05d0,nearest(.05d0,1d0),.1d0,.3d0,.4d0]
 do i=1,size(v)
  theta=v(i);call evaluate_soil_temperature_material(p,theta,heat,conductivity,status)
  if(status/=0)error stop 'native warm material baseline'
  bits=transfer([heat,conductivity],bits)
  write(*,'(8(z16.16,1x))')bits
 enddo
end program
