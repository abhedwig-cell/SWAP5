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
    real(real64)::start_clock=0d0,end_clock=0d0,clock_origin_t1900=0d0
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
  subroutine read_swap_detailed_rain_files(paths,start_t1900,end_t1900,series,status,clock_origin_t1900)
    character(*),intent(in)::paths(:)
    real(real64),intent(in)::start_t1900,end_t1900
    type(swap_detailed_rain_series_t),intent(out)::series
    integer,intent(out)::status
    real(real64),intent(in),optional::clock_origin_t1900
    type(swap_detailed_rain_series_t)::candidate
    real(real64),allocatable::ends(:),rates(:)
    real(real64)::fraction,amount,clock,previous,rate,closure,local_start,local_end,origin_fraction
    integer::origin_day
    character(4096)::line
    character(4096)::station,fraction_word,amount_word,extra_word
    character(64)::first_station
    logical::decoded
    integer::nf,j,u,ios,close_status,nbytes,first,last,newline,d,m,y,ordinal,extra_status,nrecords,n,station_end
    series=swap_detailed_rain_series_t();status=SWAP_RAIN_FILE_INVALID
    if(.not.all(ieee_is_finite([start_t1900,end_t1900])))return
    if(start_t1900>end_t1900.or.abs(start_t1900)>4000000d0.or.abs(end_t1900)>4000000d0)return
    local_start=start_t1900;local_end=end_t1900;origin_day=0;origin_fraction=0d0
    if(present(clock_origin_t1900))then
      if(.not.ieee_is_finite(clock_origin_t1900))return
      if(abs(clock_origin_t1900)>4000000d0)return
      origin_day=floor(clock_origin_t1900);origin_fraction=clock_origin_t1900-real(origin_day,real64)
      local_start=(start_t1900-real(origin_day,real64))-origin_fraction
      local_end=(end_t1900-real(origin_day,real64))-origin_fraction
      candidate%clock_origin_t1900=clock_origin_t1900
    endif
    closure=local_end+2d0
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
        line=candidate%sources(j)%bytes(first:last)
        if(last>=first)then
          if(line(last-first+1:last-first+1)==achar(13))line(last-first+1:last-first+1)=' '
        endif
        first=last+2
        line=adjustl(line)
        if(len_trim(line)==0)cycle
        if(line(1:1)=='*'.or.index(line,'Station')==1)cycle
        if(index(line,'/')/=0.or.index(line,',')/=0.or.index(line,'*')/=0.or.index(line,achar(0))/=0)return
        ! Only the station may be quoted; do not silently coerce numeric text
        ! strings into the original TTUTIL real input type.
        if(line(1:1)==achar(39).or.line(1:1)=='"')then
          station_end=index(line(2:),line(1:1))+1
          if(station_end<=1)return
        else
          station_end=scan(trim(line),' '//achar(9))
          if(station_end==0)return
        endif
        if(index(line(station_end+1:),achar(39))/=0.or.index(line(station_end+1:),'"')/=0)return
        read(line,*,iostat=ios)station,d,m,y,fraction_word,amount_word
        if(ios/=0)return
        read(line,*,iostat=extra_status)station,d,m,y,fraction_word,amount_word,extra_word
        if(extra_status/=iostat_end)return
        call original_decimal_word(trim(fraction_word),fraction,decoded)
        if(.not.decoded)return
        call original_decimal_word(trim(amount_word),amount,decoded)
        if(.not.decoded)return
        ordinal=swap_weather_calendar_day(y,m,d)
        if(ordinal==0.or.y>3000.or.len_trim(station)==0.or.len_trim(station)>64)return
        if(.not.all(ieee_is_finite([fraction,amount])))return
        if(fraction<0d0.or.fraction>1d0.or.amount<0d0.or.amount>10000d0)return
        ! Form calendar difference before adding the fraction. No large-epoch
        ! cancellation in the opt-in frame; the absent-origin path is exact legacy.
        clock=real(ordinal-swap_weather_calendar_day(1899,12,31),real64)+fraction
        if(present(clock_origin_t1900))clock= &
          real(ordinal-swap_weather_calendar_day(1899,12,31)-origin_day,real64)+fraction-origin_fraction
        if(nrecords>0)then
          if(station/=first_station.or.clock-previous<MIN_RECORD_SEPARATION)return
        else
          first_station=station
        endif
        nrecords=nrecords+1
        if(nrecords>MAX_RECORDS)return
        if(clock>=local_start)then
          if(nrecords==1)then
            if(clock-local_start>MIN_RECORD_SEPARATION)then
              rate=amount*.1d0/(clock-local_start)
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
    candidate%start_clock=local_start;candidate%end_clock=local_end
    candidate%endpoints=ends(:n);candidate%rates=rates(:n)
    candidate%valid=.true.
    series=candidate;status=SWAP_RAIN_FILE_OK
  end subroutine

  ! TTUTIL.ZIP rdlex.for RDDECD accumulates decimal place values from left to
  ! right. Native list-directed real parsing rounds differently for e.g. .301.
  ! Preserve that original input interpretation without linking TTUTIL globals.
  ! Bounded lexical validation precedes arithmetic, including exponent limits.
  subroutine original_decimal_word(word,value,ok)
    character(*),intent(in)::word
    real(real64),intent(out)::value
    logical,intent(out)::ok
    real(real64),parameter::place(-15:15)=[1d-15,1d-14,1d-13,1d-12,1d-11,1d-10,1d-9,1d-8, &
      1d-7,1d-6,1d-5,1d-4,1d-3,1d-2,1d-1,0d0,1d0,1d1,1d2,1d3,1d4,1d5,1d6,1d7,1d8,1d9, &
      1d10,1d11,1d12,1d13,1d14]
    integer::n,i,start,dot,exp_at,dist,digit,sign,expo,expo_sign,digits,exp_start
    real(real64)::multiplier
    value=0d0;ok=.false.;n=len_trim(word)
    if(n<1.or.n>128)return
    start=1;sign=1
    if(word(1:1)=='-')then
      sign=-1;start=2
    else if(word(1:1)=='+')then
      start=2
    endif
    if(start>n)return
    dot=0;exp_at=0;digits=0
    do i=start,n
      if(index('EeDd',word(i:i))>0)then
        exp_at=i;exit
      endif
      if(word(i:i)=='.')then
        if(dot/=0)return
        dot=i
      else
        digit=iachar(word(i:i))-iachar('0')
        if(digit<0.or.digit>9)return
        digits=digits+1
      endif
    enddo
    if(digits==0)return
    expo=0;expo_sign=1
    if(exp_at>0)then
      exp_start=exp_at+1
      if(exp_start>n)return
      if(word(exp_start:exp_start)=='-')then
        expo_sign=-1;exp_start=exp_start+1
      else if(word(exp_start:exp_start)=='+')then
        exp_start=exp_start+1
      endif
      if(exp_start>n)return
      do i=exp_start,n
        digit=iachar(word(i:i))-iachar('0')
        if(digit<0.or.digit>9)return
        expo=expo*10+digit
        if(expo>99)return
      enddo
    endif
    if(dot==0)then
      if(exp_at>0)then
        dot=exp_at
      else
        dot=n+1
      endif
    endif
    do i=start,merge(exp_at-1,n,exp_at>0)
      if(word(i:i)=='.')cycle
      digit=iachar(word(i:i))-iachar('0');if(digit==0)cycle
      dist=dot-i
      if(dist>=-15.and.dist<=15)then
        multiplier=place(dist)
      else if(dist>15)then
        multiplier=10d0**(dist-1)
      else
        multiplier=10d0**dist
      endif
      value=value+multiplier*real(digit,real64)
    enddo
    if(sign<0)value=-value
    if(exp_at>0)value=value*10d0**(expo_sign*expo)
    ok=ieee_is_finite(value)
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
    if(self%clock_origin_t1900/=other%clock_origin_t1900)return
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
