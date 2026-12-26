program check_scale_e1
  use iso_fortran_env, only: real64
  use ieee_arithmetic, only: ieee_is_finite
  use mod_b110_default_mvg_provider
  implicit none
  integer, parameter :: n = 10
  real(real64), parameter :: heads(n) = [ &
      -300.0_real64, &
      -150.0_real64, &
      -100.0_real64, &
      -75.0_real64, &
      -74.0_real64, &
      -73.75_real64, &
      -50.0_real64, &
      -25.0_real64, &
      -10.0_real64, &
      -1.0_real64 ]
  real(real64), parameter :: theta_expected(n,2) = reshape([ &
      0.12137594595562044_real64, &
      0.18282991502386245_real64, &
      0.22929563172665593_real64, &
      0.2651265604692016_real64, &
      0.2668157968658499_real64, &
      0.26724160776262107_real64, &
      0.31476014724130597_real64, &
      0.3794186981585571_real64, &
      0.41592139557019475_real64, &
      0.42727044246861645_real64 , &
      0.2114294789396403_real64, &
      0.27746231241278396_real64, &
      0.3178969917689748_real64, &
      0.34486422046375015_real64, &
      0.34605861658539777_real64, &
      0.34635867859551506_real64, &
      0.3775387641851403_real64, &
      0.414596918030393_real64, &
      0.4349312484462438_real64, &
      0.4425351873529816_real64 ], [n,2])
  real(real64), parameter :: k_expected(n,2) = reshape([ &
      0.002052007970779996_real64, &
      0.032090174212689955_real64, &
      0.1427841496030108_real64, &
      0.37618227381029096_real64, &
      0.3926687435715606_real64, &
      0.3969239664077396_real64, &
      1.2341919199960665_real64, &
      5.2965176741546784_real64, &
      14.211734214498799_real64, &
      27.585757281003737_real64 , &
      0.01823258144957369_real64, &
      0.12310957613257896_real64, &
      0.33380574137134644_real64, &
      0.6275787916861969_real64, &
      0.6452108619799778_real64, &
      0.6497171711661609_real64, &
      1.346925787457853_real64, &
      3.515232645836873_real64, &
      7.3967866580350545_real64, &
      14.775885987416457_real64 ], [n,2])
  real(real64), parameter :: material(7,2) = reshape([ &
      0.02_real64, &
      0.427494_real64, &
      31.225016_real64, &
      0.021659_real64, &
      0.98087_real64, &
      1.734737_real64, &
      0.0_real64, &
      0.02_real64, &
      0.44279_real64, &
      19.077237_real64, &
      0.014993_real64, &
      0.139209_real64, &
      1.50488_real64, &
      0.0_real64 &
      ],[7,2])
  real(real64), parameter :: ksatexm(2) = [312.25016_real64, 190.77237_real64]
  real(real64) :: cofgen(24,n), theta(n), k(n), capacity(n), dkdh(n), dt, dk
  type(b110_default_mvg_parameters_t), target :: parameters
  type(b110_default_mvg_provider_t) :: provider
  integer :: j, i
  do j=1,2
    cofgen = 0.0_real64
    do i=1,n
      cofgen(1:6,i) = material(1:6,j)
      cofgen(7,i) = 1.0_real64 - 1.0_real64/cofgen(6,i)
      cofgen(8,i) = cofgen(4,i)
      cofgen(9,i) = material(7,j)
      cofgen(10,i) = ksatexm(j)
      cofgen(11,i) = 0.999_real64
      cofgen(12,i) = 0.99_real64 * cofgen(3,i)
      cofgen(22,i) = -1.0e6_real64
      cofgen(23,i) = 1.0e-12_real64
    end do
    call initialize_b110_default_mvg_parameters(parameters,cofgen,enable_ksatexm_extension=.false.)
    call bind_b110_default_mvg_provider(provider,parameters,0.5_real64)
    call provider%evaluate(heads,theta,k,capacity,dkdh)
    if (any(.not. ieee_is_finite(theta)) .or. any(.not. ieee_is_finite(k))) error stop "nonfinite"
    dt = maxval(abs(theta-theta_expected(:,j)))
    dk = maxval(abs(k-k_expected(:,j)))
    if (dt>1.0e-13_real64.or.dk>1.0e-12_real64) error stop "point fixture mismatch"
    write(*,'(a,i0,2(1x,es24.16))') 'MAX ',j,dt,dk
    do i=1,n
      write(*,'(i0,3(1x,es24.16))') j,heads(i),theta(i),k(i)
    end do
  end do
end program
