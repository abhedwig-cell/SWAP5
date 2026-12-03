program science03_reference_disc_probe
  use,intrinsic::iso_fortran_env,only:real128
  use mod_macropore_reference_disc
  implicit none
  type(reference_disc_t)::a,b,v
  complex(real128)::za,zb,truth
  real(real128)::ac,ar,bc,br,p,angle,maximum
  integer::i,j,k
  do i=1,5
    ac=2;ar=.1_real128;bc=.7_real128;br=.03_real128;p=.7873493975544719_real128
    select case(i)
    case(2)
      ac=.0001_real128;ar=.000099_real128;bc=-.5_real128;br=.1_real128
    case(3)
      ac=1e-200_real128;ar=1e-202_real128;bc=.5_real128;br=.1_real128
    case(4)
      ac=1e200_real128;ar=1e198_real128;bc=.5_real128;br=.1_real128
    case(5)
      ac=1;ar=.999_real128;bc=3;br=.5_real128;p=.5_real128
    end select
    a=reference_disc(ac,ar);b=reference_disc(bc,br)
    write(*,'(A,I4,5ES47.35E4)')'DISC_INPUT ',i,ac,ar,bc,br,p
    do k=1,5
      select case(k)
      case(1)
        v=a+b
      case(2)
        v=a-b
      case(3)
        v=a*b
      case(4)
        v=a/b
      case(5)
        v=reference_disc_power(a,p)
      end select
      if(.not.v%valid)error stop 1
      maximum=0
      do j=0,7
        angle=acos(-1._real128)*j/4
        za=ac+ar*exp(cmplx(0._real128,angle,kind=real128))
        zb=bc+br*exp(cmplx(0._real128,angle+.37_real128,kind=real128))
        select case(k)
        case(1)
          truth=za+zb
        case(2)
          truth=za-zb
        case(3)
          truth=za*zb
        case(4)
          truth=za/zb
        case(5)
          truth=za**p
        end select
        maximum=max(maximum,abs(truth-v%c))
      enddo
      if(maximum>v%r)error stop 2
      write(*,'(A,2I4,3ES47.35E4)')'DISC_RESULT ',i,k,v%c,v%r,maximum
    enddo
  enddo
  a=reference_disc(1._real128);b=reference_disc(1._real128,1._real128);v=a/b
  if(v%valid)error stop 3
  v=reference_disc_power(b,.5_real128);if(v%valid)error stop 4
  a=reference_disc(2._real128**4000);v=a*a;if(v%valid)error stop 5
  a=reference_disc(0._real128);v=reference_disc_power(a,.5_real128)
  if(.not.v%valid.or.v%c/=0.or.v%r/=0)error stop 6
  write(*,*)'DISC_POLE_BRANCH_RANGE_AND_EXACT_ZERO_PASS'
end program
