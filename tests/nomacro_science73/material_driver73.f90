program material_driver73
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_material_transport73
 use mod_restricted_soil_temperature,only:soil_temperature_parameters_t, &
  initialize_soil_temperature_from_texture,evaluate_soil_temperature_material,SOIL_TEMP_OK
 implicit none
 integer,parameter::n=34
 type(material_transport73_t)::c,invalid
 type(material_transport73_observation_t)::o,bad,again
 type(soil_temperature_parameters_t)::reference
 real(real64)::dz(n),distance(n),phi(n),sand(n),silt(n),clay(n),organic(n),theta0(n),theta1(n)
 real(real64)::cp(n),k(n),a(n),b(n),dt,values(9),control(8),invalid_theta(n)
 real(real64),allocatable::outdz(:),outdistance(:),outphi(:),solid(:)
 character(64)::identity,returned
 character(1024)::path
 integer::i,j,u,status,refstatus
 integer(int64)::bits(9)
 call get_command_argument(1,path);call get_command_argument(2,identity)
 open(newunit=u,file=trim(path),status='old',action='read')
 read(u,'(z16)')bits(1);dt=transfer(bits(1),dt)
 do i=1,n
  read(u,'(9(z16,1x))')bits;values=transfer(bits,values)
  dz(i)=values(1);distance(i)=values(2);phi(i)=values(3)
  sand(i)=values(4);silt(i)=values(5);clay(i)=values(6);organic(i)=values(7)
  theta0(i)=values(8);theta1(i)=values(9)
 enddo
 close(u)
 call create_material_transport73(identity,dz,distance,phi,sand,silt,clay,organic,c,status)
 if(status/=MT73_OK)error stop 'material constructor'
 call inspect_material_transport73(c,returned,outdz,outdistance,outphi,solid,status)
 if(status/=MT73_OK.or.returned/=identity)error stop 'material identity'
 if(any(outdz/=dz).or.any(outdistance/=distance).or.any(outphi/=phi))error stop 'immutable geometry'
 call initialize_soil_temperature_from_texture(dz,distance,phi,sand,silt,clay,organic,reference,refstatus)
 if(refstatus/=SOIL_TEMP_OK)error stop 'unchanged source constructor'
 control=[0d0,.01d0,.02d0,.020000000000000004d0,.035d0,.049999999999999996d0,.05d0,1d0]
 do j=0,8
  if(j==0)then
   a=theta0;b=theta1
  elseif(j==8)then
   a=phi;b=phi
  else
   a=control(j);b=a
  endif
  call query_material_transport73(c,a,b,dt,o)
  if(.not.o%available.or.o%status/=MT73_OK.or.o%material_identity/=identity)error stop 'material query'
  if(any(o%theta_mid/=0.5d0*(a+b)))error stop 'actual midpoint'
  call evaluate_soil_temperature_material(reference,0.5d0*(a+b),cp,k,refstatus)
  if(refstatus/=SOIL_TEMP_OK)error stop 'unchanged source material'
  if(any(o%capacity_J_cm3_K/=cp).or.any(o%conductivity_J_cm_K_day/=k))error stop 'source delegation'
  do i=1,n
   write(*,'(a,2(1x,i0),6(1x,z16.16))')'CELL',j,i,transfer(o%theta_mid(i),0_int64), &
    transfer(cp(i),0_int64),transfer(k(i),0_int64),transfer(solid(i),0_int64), &
    transfer(phi(i),0_int64),transfer(dz(i),0_int64)
  enddo
  do i=1,n-1
   write(*,'(a,2(1x,i0),2(1x,z16.16))')'FACE',j,i,transfer(o%interior_W_m2_K(i),0_int64), &
    transfer(distance(i+1),0_int64)
  enddo
  write(*,'(a,1x,i0,1x,z16.16)')'BOTTOM',j,transfer(o%bottom_J_m2_K,0_int64)
 enddo
 call query_material_transport73(c,theta0,theta1,dt,o)
 call query_material_transport73(invalid,theta0,theta1,dt,bad)
 if(bad%available.or.bad%status==MT73_OK)error stop 'unknown material accepted'
 call query_material_transport73(c,theta0(:n-1),theta1,dt,bad)
 if(bad%available.or.bad%status==MT73_OK)error stop 'wrong size accepted'
 call query_material_transport73(c,theta0,theta1,0d0,bad)
 if(bad%available.or.bad%status==MT73_OK)error stop 'invalid interval accepted'
 invalid_theta=theta0;invalid_theta(1)=ieee_value(0d0,ieee_quiet_nan)
 call query_material_transport73(c,invalid_theta,theta1,dt,bad)
 if(bad%available.or.bad%status==MT73_OK)error stop 'nonfinite endpoint accepted'
 invalid_theta=theta0;invalid_theta(1)=-.001d0
 call query_material_transport73(c,invalid_theta,theta1,dt,bad)
 if(bad%available.or.bad%status==MT73_OK)error stop 'invalid endpoint hidden by average'
 invalid_theta=theta1;invalid_theta(1)=phi(1)+.001d0
 call query_material_transport73(c,theta0,invalid_theta,dt,bad)
 if(bad%available.or.bad%status==MT73_OK)error stop 'supersaturation accepted'
 call query_material_transport73(c,theta0,theta1,dt,again)
 if(.not.again%available)error stop 'retry refused'
 if(any(again%capacity_J_cm3_K/=o%capacity_J_cm3_K).or. &
  any(again%conductivity_J_cm_K_day/=o%conductivity_J_cm_K_day).or. &
  any(again%interior_W_m2_K/=o%interior_W_m2_K).or.again%bottom_J_m2_K/=o%bottom_J_m2_K)error stop 'query mutated context'
 write(*,'(a)')'MATERIAL73_SOURCE_EXACT_9_QUERIES_6_REFUSALS_RETRY_EXACT'
end program
