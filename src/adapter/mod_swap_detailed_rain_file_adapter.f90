! Immutable original SWRAIN3 input. No hydraulic or physical-state ownership.
module mod_swap_detailed_rain_file_adapter
  use,intrinsic::iso_fortran_env,only:real64,iostat_end
  use,intrinsic::ieee_arithmetic,only:ieee_is_finite
  use mod_swap_daily_weather_file_adapter,only:swap_weather_calendar_day
  implicit none
  private
  integer,parameter,public::SWAP_RAIN_FILE_OK=0,SWAP_RAIN_FILE_INVALID=1, &
    SWAP_RAIN_FILE_IO=2,SWAP_RAIN_FILE_OUTSIDE=3
  integer,parameter::MAX_FILES=16,MAX_BYTES=1048576,MAX_RECORDS=200000
  real(real64),parameter::MIN_RECORD_SEPARATION=1d-8
  type::rain_source_t
    character(:),allocatable::origin,bytes
  end type
  type,public::swap_detailed_rain_series_t
    private
    logical::valid=.false.
    real(real64)::start_clock=0d0,end_clock=0d0
    real(real64),allocatable::endpoints(:),rates(:)
    type(rain_source_t),allocatable::sources(:)
  contains
    procedure::ready=>rain_ready
    procedure::events=>rain_events
    procedure::source_identity=>rain_source_identity
    procedure::same_input=>rain_same_input
    procedure::segment=>rain_segment
    procedure::integral=>rain_integral
  end type
  public::read_swap_detailed_rain_files
contains
  subroutine read_swap_detailed_rain_files(paths,start_t1900,end_t1900,series,status)
    character(*),intent(in)::paths(:)
    real(real64),intent(in)::start_t1900,end_t1900
    type(swap_detailed_rain_series_t),intent(out)::series
    integer,intent(out)::status
    type(swap_detailed_rain_series_t)::candidate
    real(real64),allocatable::ends(:),rates(:)
    real(real64)::fraction,amount,extra,clock,previous,rate,closure
    character(4096)::line
    character(64)::station,first_station
    integer::nf,j,u,ios,close_status,nbytes,first,last,newline,d,m,y,ordinal,extra_status,nrecords,n
    series=swap_detailed_rain_series_t();status=SWAP_RAIN_FILE_INVALID
    if(.not.all(ieee_is_finite([start_t1900,end_t1900])))return
    if(start_t1900>end_t1900.or.abs(start_t1900)>4000000d0.or.abs(end_t1900)>4000000d0)return
    closure=end_t1900+2d0
    nf=size(paths);if(nf<1.or.nf>MAX_FILES)return
    allocate(candidate%sources(nf),ends(MAX_RECORDS+1),rates(MAX_RECORDS+1))
    previous=0d0;nrecords=0;n=0;first_station=''
    do j=1,nf
      if(len_trim(paths(j))==0)return
      status=SWAP_RAIN_FILE_IO
      open(newunit=u,file=trim(paths(j)),status='old',action='read',access='stream',form='unformatted',iostat=ios)
      if(ios/=0)return
      inquire(unit=u,size=nbytes,iostat=ios)
      if(ios/=0.or.nbytes<1.or.nbytes>MAX_BYTES)then
        close(u,iostat=close_status);return
      endif
      allocate(character(nbytes)::candidate%sources(j)%bytes)
      read(u,iostat=ios)candidate%sources(j)%bytes
      close(u,iostat=close_status)
      if(ios/=0.or.close_status/=0)return
      candidate%sources(j)%origin=trim(paths(j))
      status=SWAP_RAIN_FILE_INVALID
      first=1
      do
        if(first>nbytes)exit
        newline=index(candidate%sources(j)%bytes(first:),achar(10))
        last=nbytes
        if(newline/=0)last=first+newline-2
        if(last-first+1>=len(line))return
        line=candidate%sources(j)%bytes(first:last);first=last+2
        line=adjustl(line)
        if(len_trim(line)==0)cycle
        if(line(1:1)=='*'.or.index(line,'Station')==1)cycle
        if(index(line,'/')/=0.or.index(line,',')/=0.or.index(line,'*')/=0.or.index(line,achar(0))/=0)return
        read(line,*,iostat=ios)station,d,m,y,fraction,amount
        if(ios/=0)return
        read(line,*,iostat=extra_status)station,d,m,y,fraction,amount,extra
        if(extra_status/=iostat_end)return
        ordinal=swap_weather_calendar_day(y,m,d)
        if(ordinal==0.or.y>3000.or.len_trim(station)==0)return
        if(.not.all(ieee_is_finite([fraction,amount])))return
        if(fraction<0d0.or.fraction>1d0.or.amount<0d0.or.amount>10000d0)return
        clock=real(ordinal-swap_weather_calendar_day(1899,12,31),real64)+fraction
        if(nrecords>0)then
          if(station/=first_station.or.clock-previous<MIN_RECORD_SEPARATION)return
        else
          first_station=station
        endif
        nrecords=nrecords+1
        if(nrecords>MAX_RECORDS)return
        if(clock>=start_t1900)then
          if(nrecords==1)then
            if(clock-start_t1900>MIN_RECORD_SEPARATION)then
              rate=amount*.1d0/(clock-start_t1900)
              n=n+1;ends(n)=clock;rates(n)=rate
            endif
          else
            rate=amount*.1d0/(clock-previous)
            n=n+1;ends(n)=clock;rates(n)=rate
          endif
        endif
        previous=clock
      enddo
    enddo
    if(nrecords==0)return
    if(n>0)then
      if(closure<=ends(n))return
    endif
    n=n+1;ends(n)=closure;rates(n)=0d0
    candidate%start_clock=start_t1900;candidate%end_clock=end_t1900
    candidate%endpoints=ends(:n);candidate%rates=rates(:n)
    candidate%valid=.true.
    series=candidate;status=SWAP_RAIN_FILE_OK
  end subroutine

  pure logical function rain_ready(self)result(ok)
    class(swap_detailed_rain_series_t),intent(in)::self
    ok=self%valid
  end function

  subroutine rain_events(self,endpoints,rates,available)
    class(swap_detailed_rain_series_t),intent(in)::self
    real(real64),allocatable,intent(out)::endpoints(:),rates(:)
    logical,intent(out)::available
    available=self%ready();if(.not.available)return
    endpoints=self%endpoints;rates=self%rates
  end subroutine

  subroutine rain_source_identity(self,index,origin,bytes,available)
    class(swap_detailed_rain_series_t),intent(in)::self
    integer,intent(in)::index
    character(:),allocatable,intent(out)::origin,bytes
    logical,intent(out)::available
    origin='';bytes='';available=.false.
    if(.not.self%ready())return
    if(index<1.or.index>size(self%sources))return
    origin=self%sources(index)%origin;bytes=self%sources(index)%bytes;available=.true.
  end subroutine

  logical function rain_same_input(self,other)result(ok)
    class(swap_detailed_rain_series_t),intent(in)::self
    type(swap_detailed_rain_series_t),intent(in)::other
    integer::i
    ok=.false.
    if(.not.self%ready().or..not.other%ready())return
    if(self%start_clock/=other%start_clock.or.self%end_clock/=other%end_clock)return
    if(size(self%sources)/=size(other%sources))return
    do i=1,size(self%sources)
      if(self%sources(i)%bytes/=other%sources(i)%bytes)return
    enddo
    ok=.true.
  end function

  ! Endpoint at cursor belongs to the interval just completed. A binary search
  ! skips it (including an interior record exactly at simulation start).
  integer function next_event(self,cursor)result(index)
    class(swap_detailed_rain_series_t),intent(in)::self
    real(real64),intent(in)::cursor
    integer::lo,hi,mid
    lo=1;hi=size(self%endpoints)+1
    do while(lo<hi)
      mid=lo+(hi-lo)/2
      if(self%endpoints(mid)<=cursor)then
        lo=mid+1
      else
        hi=mid
      endif
    enddo
    index=lo
  end function

  subroutine rain_segment(self,cursor,limit,until,rate,status)
    class(swap_detailed_rain_series_t),intent(in)::self
    real(real64),intent(in)::cursor,limit
    real(real64),intent(out)::until,rate
    integer,intent(out)::status
    integer::i
    until=cursor;rate=0d0;status=SWAP_RAIN_FILE_INVALID
    if(.not.self%ready().or..not.all(ieee_is_finite([cursor,limit])))return
    if(limit<=cursor)return
    status=SWAP_RAIN_FILE_OUTSIDE
    if(cursor<self%start_clock.or.limit>self%endpoints(size(self%endpoints)))return
    i=next_event(self,cursor);if(i>size(self%endpoints))return
    until=min(limit,self%endpoints(i));rate=self%rates(i);status=SWAP_RAIN_FILE_OK
  end subroutine

  subroutine rain_integral(self,begin,finish,amount,status)
    class(swap_detailed_rain_series_t),intent(in)::self
    real(real64),intent(in)::begin,finish
    real(real64),intent(out)::amount
    integer,intent(out)::status
    real(real64)::cursor,until,rate,total
    integer::local_status
    amount=0d0;total=0d0;status=SWAP_RAIN_FILE_INVALID
    if(.not.self%ready().or..not.all(ieee_is_finite([begin,finish])))return
    if(finish<=begin)return
    cursor=begin
    do while(cursor<finish)
      call self%segment(cursor,finish,until,rate,local_status)
      if(local_status/=SWAP_RAIN_FILE_OK)then
        status=local_status;return
      endif
      total=total+(until-cursor)*rate;cursor=until
    enddo
    amount=total;status=SWAP_RAIN_FILE_OK
  end subroutine
end module
