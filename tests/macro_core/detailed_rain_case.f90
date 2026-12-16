program detailed_rain_case
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_swap_detailed_rain_file_adapter
  implicit none
  type(swap_detailed_rain_series_t)::series,other
  real(real64),allocatable::ends(:),rates(:),expected_ends(:),expected_rates(:)
  real(real64)::begin,finish,until,rate,cursor,amount,expected,lo,hi,previous,starts(6),finishes(6)
  character(1024)::mode,first,second,oracle,output
  character(:),allocatable::origin,bytes
  integer::status,u,i,j,n
  integer(int64)::count
  logical::ok
  call get_command_argument(1,mode);call get_command_argument(2,first);call get_command_argument(3,second)
  if(trim(mode)=='first-after'.or.trim(mode)=='interior-start')then
    call read_swap_detailed_rain_files([first],35795d0,35797d0,series,status)
    call require(status==SWAP_RAIN_FILE_OK,'valid source start fixture')
    call series%segment(35795d0,35796d0,until,rate,status)
    expected=.2d0
    if(trim(mode)=='interior-start')expected=.4d0
    call require(status==SWAP_RAIN_FILE_OK.and.until==35795.5d0.and.rate==expected,'first effective interval follows source rule')
    call series%integral(35795d0,35795.5d0,amount,status)
    call require(status==SWAP_RAIN_FILE_OK.and.amount==.5d0*expected,'first effective amount preserved')
    print *,'DETAILED_RAIN_START_RULE_PASS';stop
  endif
  if(trim(mode)=='invalid')then
    call read_swap_detailed_rain_files([first],35795d0,35797d0,series,status)
    call require(status/=SWAP_RAIN_FILE_OK.and..not.series%ready(),'invalid source refused without owner')
    print *,'DETAILED_RAIN_INVALID_PASS';stop
  endif
  if(trim(mode)=='replace')then
    call read_swap_detailed_rain_files([first],35795d0,35797d0,series,status)
    call require(status==SWAP_RAIN_FILE_OK.and.series%ready(),'valid replacement predecessor')
    other=series
    call read_swap_detailed_rain_files([second],35795d0,35797d0,series,status)
    call require(status/=SWAP_RAIN_FILE_OK.and..not.series%ready(),'failed replacement has no ready owner')
    call require(other%ready(),'independent input owner preserved')
    print *,'DETAILED_RAIN_REPLACE_PASS';stop
  endif
  call get_command_argument(4,oracle);call get_command_argument(5,output)
  open(newunit=u,file=trim(oracle),access='stream',form='unformatted',status='old',action='read')
  read(u)count,begin,finish
  call require(count>0.and.count<=200001,'bounded original oracle')
  n=int(count);allocate(expected_ends(n),expected_rates(n))
  read(u)expected_ends,expected_rates;close(u)
  if(trim(mode)=='reversed')then
    call read_swap_detailed_rain_files([second,first],begin,finish,series,status)
    call require(status/=SWAP_RAIN_FILE_OK.and..not.series%ready(),'reversed source chronology refused')
    print *,'DETAILED_RAIN_REVERSED_PASS';stop
  endif
  call read_swap_detailed_rain_files([first,second],begin,finish,series,status)
  call require(status==SWAP_RAIN_FILE_OK.and.series%ready(),'original detailed rain input loaded')
  call series%events(ends,rates,ok);call require(ok,'detached events available')
  call require(size(ends)==n.and.size(rates)==n,'original event count exact')
  call require(all(ends==expected_ends),'original prepared endpoints bit exact')
  call require(all(rates==expected_rates),'original prepared rates bit exact')
  open(newunit=u,file=trim(output),access='stream',form='unformatted',status='new',action='write')
  write(u)count,begin,finish,ends,rates;close(u)
  do i=1,2
    call series%source_identity(i,origin,bytes,ok);call require(ok,'exact source bytes available')
    if(i==1)then
      call require(origin==trim(first),'first source origin exact')
      open(newunit=u,file=trim(output)//'.source1',access='stream',form='unformatted',status='new',action='write')
    else
      call require(origin==trim(second),'second source origin exact')
      open(newunit=u,file=trim(output)//'.source2',access='stream',form='unformatted',status='new',action='write')
    endif
    write(u)bytes;close(u)
  enddo
  other=series;call require(series%same_input(other),'immutable input copy identity')
  ends=0d0;rates=-1d0
  cursor=begin
  do i=1,n
    if(expected_ends(i)<=cursor)cycle
    call series%segment(cursor,expected_ends(n),until,rate,status)
    call require(status==SWAP_RAIN_FILE_OK,'covered event segment')
    call require(until==expected_ends(i).and.rate==expected_rates(i),'detached edits do not affect original sampling')
    call require(until>cursor,'sampling progresses without duplicated event')
    cursor=until
  enddo
  call require(cursor==expected_ends(n),'event sampling covers original explicit closure')
  starts=begin+[0d0,1d0,2d0,.9d0,364.99d0,0d0]
  finishes=begin+[.5d0,2d0,3d0,1.01d0,365.01d0,finish-begin]
  do j=1,6
    lo=starts(j);hi=finishes(j);expected=0d0;previous=begin
    do i=1,n
      if(expected_ends(i)>lo.and.previous<hi)expected=expected+ &
        max(0d0,min(expected_ends(i),hi)-max(previous,lo))*expected_rates(i)
      previous=expected_ends(i)
    enddo
    call series%integral(lo,hi,amount,status)
    call require(status==SWAP_RAIN_FILE_OK,'selected original interval covered')
    call require(amount==expected,'independent original event integral exact')
    write(*,*)'DETAILED_RAIN_INTEGRAL ',lo,hi,amount
  enddo
  call series%segment(begin-1d0,begin,until,rate,status)
  call require(status==SWAP_RAIN_FILE_OUTSIDE.and.rate==0d0,'pre-start interval refuses')
  call series%integral(begin,expected_ends(n)+1d0,amount,status)
  call require(status==SWAP_RAIN_FILE_OUTSIDE.and.amount==0d0,'uncovered integral never publishes partial rain')
  call series%segment(begin,begin,until,rate,status)
  call require(status==SWAP_RAIN_FILE_INVALID,'nonforward interval refuses')
  write(*,*)'DETAILED_RAIN_ORIGINAL_PASS ',n
contains
  subroutine require(condition,message)
    logical,intent(in)::condition
    character(*),intent(in)::message
    if(.not.condition)then
      print *,'DETAILED_RAIN_FAIL ',message
      error stop 1
    endif
  end subroutine
end program
