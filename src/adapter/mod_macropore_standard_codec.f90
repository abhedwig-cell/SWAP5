! Exact same-platform standard macro continuation. No research-history dependency.
module mod_macropore_standard_codec
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  implicit none
  private
  integer(int64),parameter::STANDARD_MAGIC=int(z'53354D5357303031',int64)
  integer(int64),parameter::MAX_WORDS=4194304,MAX_RECORDS=20000
  public::encode_macropore_standard_words,decode_macropore_standard_words
contains
  logical function standard_values_valid(s) result(ok)
    type(macropore_continuation_state_t),intent(in)::s
    ! Shape/finiteness have already been checked before arithmetic here.
    ok=all(s%icp_bottom_domain>=0).and.all(s%icp_bottom_domain<=s%num_nodes).and. &
      all(s%sorptivity>=0).and.all(s%theta_sorption_ref>=0).and.all(s%theta_sorption_ref<=1).and. &
      all(s%absorption_time>=0).and.all(s%volume_domain_cp>=0).and.all(s%water_domain_cp>=0).and. &
      all(s%dynamic_volume_cp>=0)
  end function

  ! Standard continuation has no material-history owner. Use a distinct payload
  ! identity, preserving every native stock and sorption-memory bit.
  subroutine encode_macropore_standard_words(state,words,ok)
    type(macropore_continuation_state_t),intent(in)::state
    integer(int64),allocatable,intent(out)::words(:)
    logical,intent(out)::ok
    integer::n,nd,p
    integer(int64)::count
    ok=.false.
    if(.not.state%ready())return
    if(state%payload_bytes()/=int(storage_size(0)/8,int64)*state%num_domains+ &
      8_int64*(5_int64*state%num_domains*state%num_nodes+state%num_nodes))return
    n=state%num_nodes;nd=state%num_domains
    if(max(n,nd)>MAX_RECORDS.or.int(n,int64)*nd>MAX_RECORDS)return
    count=7_int64+nd+5_int64*nd*n+n
    allocate(words(count));words(:7)=[STANDARD_MAGIC,0_int64,int(nd,int64),int(n,int64),0_int64,0_int64,0_int64]
    words(8:7+nd)=int(state%icp_bottom_domain,int64);p=8+nd
    call reals(reshape(state%sorptivity,[nd*n]));call reals(reshape(state%theta_sorption_ref,[nd*n]))
    call reals(reshape(state%absorption_time,[nd*n]));call reals(reshape(state%volume_domain_cp,[nd*n]))
    call reals(reshape(state%water_domain_cp,[nd*n]));call reals(state%dynamic_volume_cp)
    ok=p==count+1
    if(any(iand(words(8+nd:),int(z'7FF0000000000000',int64))==int(z'7FF0000000000000',int64)))ok=.false.
    if(ok)ok=standard_values_valid(state)
    if(.not.ok)deallocate(words)
  contains
    subroutine reals(v)
      real(real64),intent(in)::v(:)
      words(p:p+size(v)-1)=transfer(v,[0_int64],size(v));p=p+size(v)
    end subroutine
  end subroutine

  subroutine decode_macropore_standard_words(words,state,ok)
    integer(int64),intent(in)::words(:)
    type(macropore_continuation_state_t),intent(inout)::state
    logical,intent(out)::ok
    type(macropore_continuation_state_t)::local
    integer(int64)::nd64,n64,count
    integer::nd,n,p,k
    ok=.false.
    if(size(words)<7.or.size(words,kind=int64)>MAX_WORDS)return
    if(words(1)/=STANDARD_MAGIC.or.words(2)/=0.or.any(words(5:7)/=0))return
    nd64=words(3);n64=words(4)
    if(min(nd64,n64)<1.or.max(nd64,n64)>MAX_RECORDS)return
    if(nd64*n64>MAX_RECORDS)return
    count=7+nd64+5*nd64*n64+n64
    if(size(words,kind=int64)/=count)return
    nd=int(nd64);n=int(n64)
    if(any(words(8:7+nd)<0).or.any(words(8:7+nd)>n))return
    ! Validate all real bits before transfer, including signalling NaNs.
    do k=8+nd,size(words)
      if(iand(words(k),int(z'7FF0000000000000',int64))==int(z'7FF0000000000000',int64))return
    enddo
    call local%initialize(nd,n,ok);ok=.false.
    if(.not.allocated(local%icp_bottom_domain))return
    local%icp_bottom_domain=int(words(8:7+nd));p=8+nd
    local%sorptivity=matrix();local%theta_sorption_ref=matrix();local%absorption_time=matrix()
    local%volume_domain_cp=matrix();local%water_domain_cp=matrix()
    local%dynamic_volume_cp=transfer(words(p:p+n-1),[0d0],n);p=p+n
    if(p/=count+1.or..not.local%ready())return
    if(.not.standard_values_valid(local))return
    state=local;ok=.true.
  contains
    function matrix() result(v)
      real(real64)::v(nd,n)
      v=reshape(transfer(words(p:p+nd*n-1),[0d0],nd*n),[nd,n]);p=p+nd*n
    end function
  end subroutine

end module
