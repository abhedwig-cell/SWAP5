program daily_output_driver
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_operational_b2_daily_output
 implicit none
 type(operational_daily_t)::a
 integer::s,u,i
 character(512)::path,line
 real(real64)::bad
 call get_command_argument(1,path)
 open(newunit=u,file=trim(path),status='new',action='write')
 call initialize_operational_daily(a,0,0._real64,1_int64, &
   ['owner_flux'],['mm'],['owner_stock'],['mm'],['owner_residual'],['J/m2'],s)
 if(s/=0)stop 1
 call write_operational_daily(a,u,s)
 if(s==0)stop 2 ! Never publish a partial day.
 bad=ieee_value(0._real64,ieee_quiet_nan)
 call accept_operational_daily(a,0,0._real64,3600._real64,1_int64,[bad],[10._real64],[11._real64],[0._real64],s)
 if(s==0)stop 3
 call accept_operational_daily(a,0,0._real64,3600._real64,2_int64,[1._real64],[10._real64],[11._real64],[0._real64],s)
 if(s==0)stop 4
 do i=1,24
  call accept_operational_daily(a,0,real(i-1,real64)*3600,3600._real64,int(i,int64), &
    [1._real64],[real(i+9,real64)],[real(i+10,real64)],[-real(i,real64)],s)
  if(s/=0)stop 5
 enddo
 call accept_operational_daily(a,1,86400._real64,3600._real64,25_int64, &
    [1._real64],[34._real64],[35._real64],[0._real64],s)
 if(s==0)stop 6 ! Full day must be written before the following day.
 call write_operational_daily(a,u,s)
 if(s/=0)stop 7
 call write_operational_daily(a,u,s)
 if(s==0)stop 8
 call accept_operational_daily(a,1,86400._real64,86401._real64,25_int64, &
    [1._real64],[34._real64],[35._real64],[0._real64],s)
 if(s==0)stop 9
 call accept_operational_daily(a,1,86400._real64,86400._real64,25_int64, &
    [2._real64],[34._real64],[36._real64],[.5_real64],s)
 if(s/=0)stop 10
 call write_operational_daily(a,u,s)
 if(s/=0)stop 11
 close(u)
 open(newunit=u,file=trim(path),status='old',action='read')
 do i=1,4
  read(u,'(a)',iostat=s)line
  if(s/=0)stop 12
 enddo
 read(u,'(a)',iostat=s)line
 if(s>=0)stop 13
 close(u)
 print '(a)','PASS daily sums/stocks/max; NaN/ordinal/partial/overrun/repeated-write refusals'
end program
