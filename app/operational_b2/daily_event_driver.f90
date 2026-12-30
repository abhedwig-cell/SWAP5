! APP-I/O fixture only: supplied transfers are not a native physics experiment.
program daily_event_driver
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_operational_b2_daily_output
 implicit none
 type(operational_daily_t)::a
 integer::s,u
 character(512)::path
 real(real64)::nan
 call get_command_argument(1,path)
 open(newunit=u,file=trim(path),status='new',action='write')
 call initialize_operational_daily(a,1,0._real64,1_int64, &
   ['ET'],['mm'],['Cw  ','Pond'],['mm','mm'],['owner_residual'],['J/m2'],s)
 if(s/=0)stop 1
 call accept_operational_daily(a,1,0._real64,86400._real64,1_int64, &
   [0._real64],[2._real64,0._real64],[2._real64,0._real64],[0._real64],s)
 if(s/=0)stop 2
 call accept_operational_daily_event(a,1,86400._real64,2_int64, &
   [0._real64],[2._real64,0._real64],[0._real64,2._real64],[.25_real64],s)
 if(s/=0)stop 3
 call accept_operational_daily_event(a,1,86400._real64,2_int64, &
   [0._real64],[0._real64,2._real64],[2._real64,0._real64],[0._real64],s)
 if(s==0)stop 4
 nan=ieee_value(0._real64,ieee_quiet_nan)
 call accept_operational_daily_event(a,1,86400._real64,3_int64, &
   [nan],[0._real64,2._real64],[2._real64,0._real64],[0._real64],s)
 if(s==0)stop 5
 call accept_operational_daily_event(a,1,86401._real64,3_int64, &
   [0._real64],[0._real64,2._real64],[2._real64,0._real64],[0._real64],s)
 if(s==0)stop 6
 call accept_operational_daily_event(a,1,86400._real64,3_int64, &
   [0._real64],[2._real64,0._real64],[0._real64,2._real64],[0._real64],s)
 if(s==0)stop 7
 call write_operational_daily(a,u,s)
 if(s/=0)stop 8
 ! First event of the new day must retain PRE-event initial stocks.
 call accept_operational_daily_event(a,2,86400._real64,3_int64, &
   [0._real64],[0._real64,2._real64],[1._real64,1._real64],[.5_real64],s)
 if(s/=0)stop 9
 call write_operational_daily(a,u,s)
 if(s==0)stop 10
 call accept_operational_daily(a,2,86400._real64,86400._real64,4_int64, &
   [0._real64],[1._real64,1._real64],[1._real64,1._real64],[0._real64],s)
 if(s/=0)stop 11
 call write_operational_daily(a,u,s)
 if(s/=0)stop 12
 close(u)
 print '(a)','PASS zero-time events, duplicate/NaN/clock/stock guards, first-event initial stocks'
end program
