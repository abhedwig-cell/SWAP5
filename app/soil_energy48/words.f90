! Canonical bounded word I/O in memory only. No physical model, files or SAVE state.
module mod_owner_words48
 use iso_fortran_env,only:int64,real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 integer,parameter::MAX_WORDS48=100000
 type word_reader48_t
  integer(int64),allocatable::body(:)
  integer::pos=1
  logical::ok=.true.
 end type
contains
 subroutine start48(r,words)
  type(word_reader48_t),intent(out)::r
  integer(int64),intent(in)::words(:)
  r=word_reader48_t()
  if(size(words)>MAX_WORDS48)then
   r%ok=.false.;allocate(r%body(0));return
  endif
  r%body=words
 end subroutine
 logical function need48(r,n)result(ok)
  type(word_reader48_t),intent(inout)::r
  integer,intent(in)::n
  ok=.false.;if(.not.r%ok)return
  if(.not.allocated(r%body))then
   r%ok=.false.;return
  endif
  if(n<0.or.r%pos<1.or.r%pos>size(r%body)+1)then
   r%ok=.false.;return
  endif
  if(n>size(r%body)-r%pos+1)then
   r%ok=.false.;return
  endif
  ok=.true.
 end function
 subroutine put_i48(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  integer,intent(in)::x
  v=[v,int(x,int64)]
 end subroutine
 subroutine put_l48(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  logical,intent(in)::x
  v=[v,merge(1_int64,0_int64,x)]
 end subroutine
 subroutine put_d48(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  real(real64),intent(in)::x
  v=[v,transfer(x,0_int64)]
 end subroutine
 subroutine put_q48(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  real(real128),intent(in)::x
  v=[v,transfer(x,[0_int64],2)]
 end subroutine
 subroutine put_s48(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  character(128),intent(in)::x
  v=[v,transfer(x,[0_int64],16)]
 end subroutine
 integer(int64) function word48(r)result(v)
  type(word_reader48_t),intent(inout)::r
  v=0;if(.not.need48(r,1))return
  v=r%body(r%pos);r%pos=r%pos+1
 end function
 integer function get_i48(r)result(v)
  type(word_reader48_t),intent(inout)::r
  integer(int64)::w
  v=0;w=word48(r);if(.not.r%ok)return
  if(w>int(huge(v),int64).or.w< -int(huge(v),int64))then
   r%ok=.false.;return
  endif
  v=int(w)
 end function
 logical function get_l48(r)result(v)
  type(word_reader48_t),intent(inout)::r
  integer(int64)::w
  v=.false.;w=word48(r);if(.not.r%ok)return
  if(w/=0.and.w/=1)then
   r%ok=.false.;return
  endif
  v=w==1
 end function
 real(real64) function get_d48(r)result(v)
  type(word_reader48_t),intent(inout)::r
  integer(int64)::w
  v=0;w=word48(r);if(.not.r%ok)return
  v=transfer(w,0d0);if(.not.ieee_is_finite(v))r%ok=.false.
 end function
 real(real128) function get_q48(r)result(v)
  type(word_reader48_t),intent(inout)::r
  v=0;if(.not.need48(r,2))return
  v=transfer(r%body(r%pos:r%pos+1),0._real128);r%pos=r%pos+2
  if(.not.ieee_is_finite(v))r%ok=.false.
 end function
 function get_s48(r)result(v)
  type(word_reader48_t),intent(inout)::r
  character(128)::v
  v='';if(.not.need48(r,16))return
  v=transfer(r%body(r%pos:r%pos+15),v);r%pos=r%pos+16
 end function
 subroutine put_blob48(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  integer(int64),intent(in)::x(:)
  call put_i48(v,size(x));v=[v,x]
 end subroutine
 subroutine get_blob48(r,x)
  type(word_reader48_t),intent(inout)::r
  integer(int64),allocatable,intent(out)::x(:)
  integer::n
  n=get_i48(r);if(.not.r%ok)return
  if(n<0.or.n>MAX_WORDS48)then
   r%ok=.false.;return
  endif
  if(.not.need48(r,n))return
  x=r%body(r%pos:r%pos+n-1);r%pos=r%pos+n
 end subroutine
 ! BEGIN_GENERATED_ARRAY_ROUTINES
 subroutine put_d148(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  real(real64),allocatable,intent(in)::x(:)
  call put_l48(v,allocated(x))
  if(allocated(x))v=[v,int(size(x),int64),transfer(x,[0_int64],size(x))]
 end subroutine
 subroutine get_d148(r,x,expected)
  type(word_reader48_t),intent(inout)::r
  real(real64),allocatable,intent(out)::x(:)
  integer,intent(in)::expected(1)
  integer::shape_(1),i,n
  real(real64),allocatable::flat(:)
  logical::exists
  exists=get_l48(r);if(.not.r%ok.or..not.exists)return
  do i=1,1
   shape_(i)=get_i48(r)
  enddo
  if(.not.r%ok)return
  if(any(shape_/=expected).or.any(shape_<1).or.any(shape_>1001))then
   r%ok=.false.;return
  endif
  n=product(shape_);if(.not.need48(r,n))return
  allocate(flat(n))
  do i=1,n
   flat(i)=get_d48(r)
  enddo
  if(.not.r%ok)return
  allocate(x(shape_(1)))
  x=flat
 end subroutine
 subroutine put_d248(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  real(real64),allocatable,intent(in)::x(:,:)
  call put_l48(v,allocated(x))
  if(allocated(x))v=[v,int(shape(x),int64),transfer(reshape(x,[size(x)]),[0_int64],size(x))]
 end subroutine
 subroutine get_d248(r,x,expected)
  type(word_reader48_t),intent(inout)::r
  real(real64),allocatable,intent(out)::x(:,:)
  integer,intent(in)::expected(2)
  integer::shape_(2),i,n
  real(real64),allocatable::flat(:)
  logical::exists
  exists=get_l48(r);if(.not.r%ok.or..not.exists)return
  do i=1,2
   shape_(i)=get_i48(r)
  enddo
  if(.not.r%ok)return
  if(any(shape_/=expected).or.any(shape_<1).or.any(shape_>1001))then
   r%ok=.false.;return
  endif
  n=product(shape_);if(.not.need48(r,n))return
  allocate(flat(n))
  do i=1,n
   flat(i)=get_d48(r)
  enddo
  if(.not.r%ok)return
  allocate(x(shape_(1),shape_(2)))
  x=reshape(flat,shape_)
 end subroutine
 subroutine put_d348(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  real(real64),allocatable,intent(in)::x(:,:,:)
  call put_l48(v,allocated(x))
  if(allocated(x))v=[v,int(shape(x),int64),transfer(reshape(x,[size(x)]),[0_int64],size(x))]
 end subroutine
 subroutine get_d348(r,x,expected)
  type(word_reader48_t),intent(inout)::r
  real(real64),allocatable,intent(out)::x(:,:,:)
  integer,intent(in)::expected(3)
  integer::shape_(3),i,n
  real(real64),allocatable::flat(:)
  logical::exists
  exists=get_l48(r);if(.not.r%ok.or..not.exists)return
  do i=1,3
   shape_(i)=get_i48(r)
  enddo
  if(.not.r%ok)return
  if(any(shape_/=expected).or.any(shape_<1).or.any(shape_>1001))then
   r%ok=.false.;return
  endif
  n=product(shape_);if(.not.need48(r,n))return
  allocate(flat(n))
  do i=1,n
   flat(i)=get_d48(r)
  enddo
  if(.not.r%ok)return
  allocate(x(shape_(1),shape_(2),shape_(3)))
  x=reshape(flat,shape_)
 end subroutine
 subroutine put_l148(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  logical,allocatable,intent(in)::x(:)
  call put_l48(v,allocated(x))
  if(allocated(x))v=[v,int(size(x),int64),merge(1_int64,0_int64,x)]
 end subroutine
 subroutine get_l148(r,x,expected)
  type(word_reader48_t),intent(inout)::r
  logical,allocatable,intent(out)::x(:)
  integer,intent(in)::expected(1)
  integer::shape_(1),i,n
  logical,allocatable::flat(:)
  logical::exists
  exists=get_l48(r);if(.not.r%ok.or..not.exists)return
  do i=1,1
   shape_(i)=get_i48(r)
  enddo
  if(.not.r%ok)return
  if(any(shape_/=expected).or.any(shape_<1).or.any(shape_>1001))then
   r%ok=.false.;return
  endif
  n=product(shape_);if(.not.need48(r,n))return
  allocate(flat(n))
  do i=1,n
   flat(i)=get_l48(r)
  enddo
  if(.not.r%ok)return
  allocate(x(shape_(1)))
  x=flat
 end subroutine
 subroutine put_l248(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  logical,allocatable,intent(in)::x(:,:)
  call put_l48(v,allocated(x))
  if(allocated(x))v=[v,int(shape(x),int64),merge(1_int64,0_int64,reshape(x,[size(x)]))]
 end subroutine
 subroutine get_l248(r,x,expected)
  type(word_reader48_t),intent(inout)::r
  logical,allocatable,intent(out)::x(:,:)
  integer,intent(in)::expected(2)
  integer::shape_(2),i,n
  logical,allocatable::flat(:)
  logical::exists
  exists=get_l48(r);if(.not.r%ok.or..not.exists)return
  do i=1,2
   shape_(i)=get_i48(r)
  enddo
  if(.not.r%ok)return
  if(any(shape_/=expected).or.any(shape_<1).or.any(shape_>1001))then
   r%ok=.false.;return
  endif
  n=product(shape_);if(.not.need48(r,n))return
  allocate(flat(n))
  do i=1,n
   flat(i)=get_l48(r)
  enddo
  if(.not.r%ok)return
  allocate(x(shape_(1),shape_(2)))
  x=reshape(flat,shape_)
 end subroutine
 subroutine put_i148(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  integer,allocatable,intent(in)::x(:)
  call put_l48(v,allocated(x))
  if(allocated(x))v=[v,int(size(x),int64),int(x,int64)]
 end subroutine
 subroutine get_i148(r,x,expected)
  type(word_reader48_t),intent(inout)::r
  integer,allocatable,intent(out)::x(:)
  integer,intent(in)::expected(1)
  integer::shape_(1),i,n
  integer,allocatable::flat(:)
  logical::exists
  exists=get_l48(r);if(.not.r%ok.or..not.exists)return
  do i=1,1
   shape_(i)=get_i48(r)
  enddo
  if(.not.r%ok)return
  if(any(shape_/=expected).or.any(shape_<1).or.any(shape_>1001))then
   r%ok=.false.;return
  endif
  n=product(shape_);if(.not.need48(r,n))return
  allocate(flat(n))
  do i=1,n
   flat(i)=get_i48(r)
  enddo
  if(.not.r%ok)return
  allocate(x(shape_(1)))
  x=flat
 end subroutine
end module
