! APP I/O only. Every scientific label/unit/value is supplied by its native owner.
module mod_operational_b2_daily_output
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 public::operational_daily_t,initialize_operational_daily,accept_operational_daily,write_operational_daily
 public::accept_operational_daily_event
 type operational_daily_t
  private
  character(:),allocatable::flux_names(:),stock_names(:),residual_names(:)
  character(:),allocatable::flux_units(:),stock_units(:),residual_units(:)
  real(real64),allocatable::flux(:),initial(:),last(:),maximum(:)
  real(real64)::day_start=0,clock=0
  integer::day_index=0,count=0
  integer(int64)::next_ordinal=0
  logical::initialized=.false.,ready=.false.,header_written=.false.,has_initial=.false.
 end type
contains
 logical function valid_labels(names,units)
  character(*),intent(in)::names(:),units(:)
  integer::i,j
  valid_labels=.false.
  if(size(names)/=size(units))return
  do i=1,size(names)
   if(len_trim(names(i))==0.or.len_trim(units(i))==0)return
   if(scan(names(i),',"'//achar(10)//achar(13))/=0)return
   if(scan(units(i),',"'//achar(10)//achar(13))/=0)return
   do j=1,i-1
    if(trim(names(i))==trim(names(j)))return
   enddo
  enddo
  valid_labels=.true.
 end function
 subroutine initialize_operational_daily(a,day_index,start_clock,next_ordinal, &
   flux_names,flux_units,stock_names,stock_units,residual_names,residual_units,status)
  type(operational_daily_t),intent(out)::a
  integer,intent(in)::day_index
  integer(int64),intent(in)::next_ordinal
  real(real64),intent(in)::start_clock
  character(*),intent(in)::flux_names(:),flux_units(:),stock_names(:),stock_units(:),residual_names(:),residual_units(:)
  integer,intent(out)::status
  status=1
  if(.not.ieee_is_finite(start_clock).or.next_ordinal<1.or.day_index<0)return
  if(.not.valid_labels(flux_names,flux_units).or..not.valid_labels(stock_names,stock_units).or. &
     .not.valid_labels(residual_names,residual_units))return
  a%flux_names=flux_names;a%flux_units=flux_units;a%stock_names=stock_names;a%stock_units=stock_units
  a%residual_names=residual_names;a%residual_units=residual_units
  allocate(a%flux(size(flux_names)),a%initial(size(stock_names)),a%last(size(stock_names)),a%maximum(size(residual_names)))
  a%flux=0;a%initial=0;a%last=0;a%maximum=0
  a%day_index=day_index;a%day_start=start_clock;a%clock=start_clock;a%next_ordinal=next_ordinal
  a%initialized=.true.;status=0
 end subroutine
 subroutine accept_operational_daily(a,day_index,clock,seconds,ordinal,amounts,stocks_begin,stocks_end,residuals,status)
  type(operational_daily_t),intent(inout)::a
  integer,intent(in)::day_index
  integer(int64),intent(in)::ordinal
  real(real64),intent(in)::clock,seconds,amounts(:),stocks_begin(:),stocks_end(:),residuals(:)
  integer,intent(out)::status
  real(real64)::endpoint
  status=1
  if(.not.a%initialized.or.a%ready)return
  if(day_index/=a%day_index.or.ordinal/=a%next_ordinal.or.ordinal==huge(ordinal))return
  if(.not.ieee_is_finite(clock).or..not.ieee_is_finite(seconds))return
  if(seconds<=0.or.clock/=a%clock)return
  endpoint=clock+seconds
  if(.not.ieee_is_finite(endpoint).or.endpoint<=clock.or.endpoint>a%day_start+86400._real64)return
  if(size(amounts)/=size(a%flux).or.size(stocks_begin)/=size(a%last).or. &
     size(stocks_end)/=size(a%last).or.size(residuals)/=size(a%maximum))return
  if(.not.all(ieee_is_finite(amounts)).or..not.all(ieee_is_finite(stocks_begin)).or. &
     .not.all(ieee_is_finite(stocks_end)).or..not.all(ieee_is_finite(residuals)))return
  if(a%has_initial)then
   if(any(stocks_begin/=a%last))return
  endif
  if(.not.all(ieee_is_finite(a%flux+amounts)))return
  ! Mutation begins only after all request checks; rejected inputs leave a unchanged.
  if(.not.a%has_initial)a%initial=stocks_begin
  a%has_initial=.true.
  a%flux=a%flux+amounts;a%last=stocks_end;a%maximum=max(a%maximum,abs(residuals))
  a%clock=endpoint;a%next_ordinal=ordinal+1;a%count=a%count+1
  a%ready=endpoint==a%day_start+86400._real64;status=0
 end subroutine
 subroutine accept_operational_daily_event(a,day_index,clock,ordinal,amounts,stocks_begin,stocks_end,residuals,status)
  type(operational_daily_t),intent(inout)::a
  integer,intent(in)::day_index
  integer(int64),intent(in)::ordinal
  real(real64),intent(in)::clock,amounts(:),stocks_begin(:),stocks_end(:),residuals(:)
  integer,intent(out)::status
  status=1
  if(.not.a%initialized)return
  if(day_index/=a%day_index.or.ordinal/=a%next_ordinal.or.ordinal==huge(ordinal))return
  if(.not.ieee_is_finite(clock))return
  if(clock/=a%clock)return
  if(size(amounts)/=size(a%flux).or.size(stocks_begin)/=size(a%last).or. &
     size(stocks_end)/=size(a%last).or.size(residuals)/=size(a%maximum))return
  if(.not.all(ieee_is_finite(amounts)).or..not.all(ieee_is_finite(stocks_begin)).or. &
     .not.all(ieee_is_finite(stocks_end)).or..not.all(ieee_is_finite(residuals)))return
  if(a%has_initial)then
   if(any(stocks_begin/=a%last))return
  endif
  if(.not.all(ieee_is_finite(a%flux+amounts)))return
  ! Owner-declared instantaneous event; never invent seconds or a normal step.
  if(.not.a%has_initial)a%initial=stocks_begin
  a%has_initial=.true.;a%flux=a%flux+amounts;a%last=stocks_end
  a%maximum=max(a%maximum,abs(residuals));a%next_ordinal=ordinal+1
  status=0
 end subroutine
 subroutine write_operational_daily(a,unit,status)
  type(operational_daily_t),intent(inout)::a
  integer,intent(in)::unit
  integer,intent(out)::status
  integer::i,ios
  status=1
  if(.not.a%initialized.or..not.a%ready)return
  if(.not.a%header_written)then
   write(unit,'(a)',advance='no',iostat=ios)'day_index,clock_start_s,clock_end_s,accepted_steps'
   if(ios/=0)return
   do i=1,size(a%flux_names)
    write(unit,'(a)',advance='no',iostat=ios)','//trim(a%flux_names(i))
    if(ios/=0)return
   enddo
   do i=1,size(a%stock_names)
    write(unit,'(a)',advance='no',iostat=ios)','//trim(a%stock_names(i))//'_begin,'//trim(a%stock_names(i))//'_end'
    if(ios/=0)return
   enddo
   do i=1,size(a%residual_names)
    write(unit,'(a)',advance='no',iostat=ios)','//trim(a%residual_names(i))//'_max_abs'
    if(ios/=0)return
   enddo
   write(unit,*,iostat=ios)
   if(ios/=0)return
   write(unit,'(a)',advance='no',iostat=ios)'#units,1,s,s,1'
   if(ios/=0)return
   do i=1,size(a%flux_units)
    write(unit,'(a)',advance='no',iostat=ios)','//trim(a%flux_units(i))
    if(ios/=0)return
   enddo
   do i=1,size(a%stock_units)
    write(unit,'(a)',advance='no',iostat=ios)','//trim(a%stock_units(i))//','//trim(a%stock_units(i))
    if(ios/=0)return
   enddo
   do i=1,size(a%residual_units)
    write(unit,'(a)',advance='no',iostat=ios)','//trim(a%residual_units(i))
    if(ios/=0)return
   enddo
   write(unit,*,iostat=ios)
   if(ios/=0)return
   a%header_written=.true.
  endif
  write(unit,'(i0,2(",",es25.17e3),",",i0)',advance='no',iostat=ios)a%day_index,a%day_start,a%clock,a%count
  if(ios/=0)return
  do i=1,size(a%flux)
   write(unit,'(",",es25.17e3)',advance='no',iostat=ios)a%flux(i)
   if(ios/=0)return
  enddo
  do i=1,size(a%last)
   write(unit,'(2(",",es25.17e3))',advance='no',iostat=ios)a%initial(i),a%last(i)
   if(ios/=0)return
  enddo
  do i=1,size(a%maximum)
   write(unit,'(",",es25.17e3)',advance='no',iostat=ios)a%maximum(i)
   if(ios/=0)return
  enddo
  write(unit,*,iostat=ios)
  if(ios/=0)return
  flush(unit,iostat=ios)
  if(ios/=0)return
  a%day_index=a%day_index+1;a%day_start=a%clock;a%count=0;a%flux=0;a%maximum=0;a%ready=.false.
  a%has_initial=.false.
  status=0
 end subroutine
end module
