! Experimental adapter component, not a complete FMR restart file. Every
! integer/real is one64-bit word; real payload bits are retained exactly.
! The enclosing file adapter must bind owner/configuration and integrity.
module mod_macropore_material_codec
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_macropore_continuation_state,only:macropore_continuation_state_t
  implicit none
  private
  integer(int64),parameter::MAGIC=int(z'53354D4857303031',int64)
  integer(int64),parameter::MAX_WORDS=4194304,MAX_RECORDS=20000
  integer(int64),parameter::STANDARD_MAGIC=int(z'53354D5357303031',int64)
  public::encode_macropore_material_words,decode_macropore_material_words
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
    if(.not.state%ready().or.allocated(state%material_history))return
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

  pure integer(int64) function word_count(schema,nd,n,np,nf,nc) result(count)
    integer(int64),intent(in)::schema,nd,n,np,nf,nc
    count=-1
    if(schema/=1.and.schema/=2.and.schema/=3)return
    if(min(nd,n)<=0.or.max(nd,n,np,nf,nc)>MAX_RECORDS.or.min(np,nf,nc)<0)return
    if(nd*n>MAX_RECORDS)return
    count=13+nd+5*n+5*nd*n+14*np+(7+6*nd)*nf+5*nc
    if(schema>=2)count=count+nc
    if(schema==3)count=count+2+nd+n+2*nd*nf
    if(count>MAX_WORDS)count=-1
  end function

  subroutine encode_macropore_material_words(state,words,ok)
    type(macropore_continuation_state_t),intent(in)::state
    integer(int64),allocatable,intent(out)::words(:)
    logical,intent(out)::ok
    integer(int64)::count,p
    integer::n,nd,np,nf,nc,i,io
    ok=.false.
    if(.not.state%ready().or..not.allocated(state%material_history))return
    n=state%num_nodes;nd=state%num_domains
    associate(h=>state%material_history)
      np=size(h%patches);nf=size(h%frames);nc=size(h%closed_epochs)
      count=word_count(int(h%schema,int64),int(nd,int64),int(n,int64),int(np,int64),int(nf,int64),int(nc,int64))
      if(count<0)return
      allocate(words(count),stat=io)
      if(io/=0)return
      p=1
      call ints([MAGIC,int(h%schema,int64),int(nd,int64),int(n,int64),int(np,int64),int(nf,int64),int(nc,int64)])
      call ints(int(state%icp_bottom_domain,int64))
      call reals(reshape(state%sorptivity,[nd*n]));call reals(reshape(state%theta_sorption_ref,[nd*n]))
      call reals(reshape(state%absorption_time,[nd*n]));call reals(reshape(state%volume_domain_cp,[nd*n]))
      call reals(reshape(state%water_domain_cp,[nd*n]));call reals(state%dynamic_volume_cp)
      call ints([int(h%schema,int64),h%physics_identity,h%source_rule_identity,h%lineage_id,h%revision])
      call reals([h%accepted_day]);call ints(h%activation_epoch)
      call reals(h%common_reference);call reals(h%matrix_reference_volume_cm);call reals(h%activation_begin_day)
      if(h%schema==3)then
        call ints([h%contact_path_identity,int(h%contact_top_node,int64)])
        call ints(int(h%contact_bottom_domain,int64));call reals(h%contact_height_cm)
      endif
      do i=1,np
        associate(a=>h%patches(i))
          call ints([int(a%domain,int64),int(a%node,int64),int(a%disposition,int64), &
            a%material_id,a%activation_epoch,a%source_frame_id])
          call reals([a%wet_birth_day,a%activation_day,a%initial_sorptivity,a%birth_reference, &
            a%support_lower_cm,a%support_upper_cm,a%closed_day,a%closed_reference])
        end associate
      enddo
      do i=1,nf
        associate(f=>h%frames(i))
          call ints([int(f%node,int64),f%frame_id,f%activation_epoch])
          call reals([f%begin_day,f%end_day,f%theta_begin,f%theta_end])
          call reals(f%capacity_begin_cm);call reals(f%capacity_end_cm)
          call reals(f%wet_lower_begin_cm);call reals(f%wet_lower_end_cm)
          call reals(f%wet_upper_begin_cm);call reals(f%wet_upper_end_cm)
          if(h%schema==3)then
            call reals(f%water_begin_cm);call reals(f%water_end_cm)
          endif
        end associate
      enddo
      do i=1,nc
        associate(c=>h%closed_epochs(i))
          call ints([int(c%node,int64),c%epoch_id]);call reals([c%begin_day,c%end_day,c%reference])
          if(h%schema>=2)call ints([c%source_rule_identity])
        end associate
      enddo
      ok=p==count+1
      if(.not.ok)deallocate(words)
    end associate
  contains
    subroutine ints(values)
      integer(int64),intent(in)::values(:)
      words(p:p+size(values)-1)=values;p=p+size(values)
    end subroutine
    subroutine reals(values)
      real(real64),intent(in)::values(:)
      call ints(transfer(values,[0_int64],size(values)))
    end subroutine
  end subroutine

  subroutine decode_macropore_material_words(words,state,ok)
    integer(int64),intent(in)::words(:)
    type(macropore_continuation_state_t),intent(inout)::state
    logical,intent(out)::ok
    type(macropore_continuation_state_t)::local
    integer(int64)::p,count
    integer::n,nd,np,nf,nc,i,j,io
    logical::valid,initialized
    ok=.false.
    if(size(words,kind=int64)<7.or.size(words,kind=int64)>MAX_WORDS)return
    if(words(1)/=MAGIC)return
    count=word_count(words(2),words(3),words(4),words(5),words(6),words(7))
    if(count<0.or.count/=size(words,kind=int64))return
    nd=int(words(3));n=int(words(4));np=int(words(5));nf=int(words(6));nc=int(words(7))
    call local%initialize(nd,n,initialized)
    if(.not.initialized)return
    allocate(local%material_history)
    p=8;valid=.true.
    do i=1,nd
      local%icp_bottom_domain(i)=default_integer()
    enddo
    call matrix(local%sorptivity);call matrix(local%theta_sorption_ref);call matrix(local%absorption_time)
    call matrix(local%volume_domain_cp);call matrix(local%water_domain_cp);call vector(local%dynamic_volume_cp)
    associate(h=>local%material_history)
      h%num_domains=nd;h%num_nodes=n;h%schema=default_integer()
      if(int(h%schema,int64)/=words(2))return
      h%physics_identity=integer_word();h%source_rule_identity=integer_word()
      h%lineage_id=integer_word();h%revision=integer_word();h%accepted_day=real_word()
      allocate(h%activation_epoch(n),h%common_reference(n),h%matrix_reference_volume_cm(n), &
        h%activation_begin_day(n),h%patches(np),h%frames(nf),h%closed_epochs(nc),stat=io)
      if(io/=0)return
      do i=1,n
        h%activation_epoch(i)=integer_word()
      enddo
      call vector(h%common_reference);call vector(h%matrix_reference_volume_cm);call vector(h%activation_begin_day)
      if(h%schema==3)then
        h%contact_path_identity=integer_word();h%contact_top_node=default_integer()
        allocate(h%contact_bottom_domain(nd),h%contact_height_cm(n),stat=io)
        if(io/=0)return
        do i=1,nd
          h%contact_bottom_domain(i)=default_integer()
        enddo
        call vector(h%contact_height_cm)
      endif
      do i=1,np
        associate(a=>h%patches(i))
          a%domain=default_integer();a%node=default_integer();a%disposition=default_integer()
          a%material_id=integer_word();a%activation_epoch=integer_word();a%source_frame_id=integer_word()
          a%wet_birth_day=real_word();a%activation_day=real_word();a%initial_sorptivity=real_word()
          a%birth_reference=real_word();a%support_lower_cm=real_word();a%support_upper_cm=real_word()
          a%closed_day=real_word();a%closed_reference=real_word()
        end associate
      enddo
      do i=1,nf
        associate(f=>h%frames(i))
          f%node=default_integer();f%frame_id=integer_word();f%activation_epoch=integer_word()
          f%begin_day=real_word();f%end_day=real_word();f%theta_begin=real_word();f%theta_end=real_word()
          allocate(f%capacity_begin_cm(nd),f%capacity_end_cm(nd),f%wet_lower_begin_cm(nd),f%wet_lower_end_cm(nd), &
            f%wet_upper_begin_cm(nd),f%wet_upper_end_cm(nd),stat=io)
          if(io/=0)return
          call vector(f%capacity_begin_cm);call vector(f%capacity_end_cm)
          call vector(f%wet_lower_begin_cm);call vector(f%wet_lower_end_cm)
          call vector(f%wet_upper_begin_cm);call vector(f%wet_upper_end_cm)
          if(h%schema==3)then
            allocate(f%water_begin_cm(nd),f%water_end_cm(nd),stat=io)
            if(io/=0)return
            call vector(f%water_begin_cm);call vector(f%water_end_cm)
          endif
        end associate
      enddo
      do i=1,nc
        associate(c=>h%closed_epochs(i))
          c%node=default_integer();c%epoch_id=integer_word()
          c%begin_day=real_word();c%end_day=real_word();c%reference=real_word()
          if(h%schema>=2)c%source_rule_identity=integer_word()
        end associate
      enddo
    end associate
    if(.not.valid.or.p/=count+1)return
    if(.not.local%ready())return
    ! Publish once, after complete structural and physical validation. Failed
    ! decoding never clears or partially overwrites an existing accepted owner.
    state=local;ok=.true.
  contains
    function integer_word() result(value)
      integer(int64)::value
      value=0
      if(p>size(words,kind=int64))then
        valid=.false.;return
      endif
      value=words(p);p=p+1
    end function
    function default_integer() result(value)
      integer::value
      integer(int64)::word
      word=integer_word();value=0
      if(word>int(huge(0),int64).or.word<(-int(huge(0),int64)-1))then
        valid=.false.;return
      endif
      value=int(word)
    end function
    function real_word() result(value)
      real(real64)::value
      integer(int64)::word
      word=integer_word();value=0
      ! Reject both quiet and signalling NaNs and infinities by their bits,
      ! before any floating operation can trigger a process-level exception.
      if(iand(word,int(z'7FF0000000000000',int64))==int(z'7FF0000000000000',int64))then
        valid=.false.;return
      endif
      value=transfer(word,0d0)
    end function
    subroutine vector(values)
      real(real64),intent(out)::values(:)
      integer::k
      do k=1,size(values)
        values(k)=real_word()
      enddo
    end subroutine
    subroutine matrix(values)
      real(real64),intent(out)::values(:,:)
      integer::k,l
      do l=1,size(values,2)
        do k=1,size(values,1)
          values(k,l)=real_word()
        enddo
      enddo
    end subroutine
  end subroutine
end module
