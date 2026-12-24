#!/usr/bin/env python3
"""SWAP-020 qualification: archive + patch, isolated numerical test.
Run with --oracle-only for Python-only numerical checks; default also compiles
and executes the *extracted actual Fortran subroutine* with synthetic soil stubs.
No full SWAP simulation is implied.
"""
import argparse
import math
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent.parent / "b1_11_frost_source" / "SWAP" / "RWU_micro.f90"
WILT = -20000.0
END = 100 * math.log10(-WILT)
N = math.ceil(END)
P430 = -10**4.30


def k(h, layer):
    return layer / (1 + abs(h)/100)**2


def oracle():
    assert int(END) == 430 and N == 431
    assert P430 > WILT
    # The legacy allocation wrote M(1:430), K(1:429).
    assert int(100 * math.log10(19990)) + 1 == 431
    for layer in (1, 2):
        heads = [-10**(i/100) for i in range(1, N)] + [WILT]
        ks = [k(h, layer) for h in heads]
        ms = [0.] * N
        for i in range(N-2, -1, -1):
            ms[i] = ms[i+1] + (ks[i]+ks[i+1])*(heads[i]-heads[i+1])/2
        def lookup(h):
            if h < WILT:
                return 0., 0.
            x = 100 * math.log10(-h)
            j = min(int(x), N-1)
            w = (x-j)/(min(j+1, END)-j)
            return ((1-w)*ms[j-1]+w*ms[j], (1-w)*ks[j-1]+w*ks[j])
        assert lookup(WILT) == (0., k(WILT, layer))
        assert lookup(WILT-1) == (0., 0.)
        expected = (k(P430, layer)+k(WILT, layer))*(P430-WILT)/2
        assert math.isclose(lookup(P430)[0], expected, rel_tol=1e-12)
        last = 0.
        for n in range(10001):
            h = WILT + n*(19998.9/10000)
            m, kval = lookup(h)
            assert math.isfinite(m) and math.isfinite(kval) and kval > 0
            assert m >= last-1e-12
            last = m
    print("PASS Python oracle: 2 layers, 20,002 sample lookups, exact cutoff, M continuity and monotonicity")
    print("Legacy invalid access reproduced by index coverage (not a compiled legacy run).")


STUBS = """module MOD_grid
  implicit none
  integer :: numlay=2, layer(2)=[1,2], nod1lay(2)=[1,2]
end module
module MOD_MvG
  implicit none
contains
  real(8) function watcon(i,h)
    integer :: i
    real(8) :: h
    watcon=0.2d0
  end function
  real(8) function hconduc(i,h,w,t)
    integer :: i
    real(8) :: h,w,t
    hconduc=dble(i)/(1.d0+abs(h)/100.d0)**2
  end function
end module
module variables
  implicit none
  real(8) :: ksatfit(2)=[1.d0,2.d0]
end module
module isolated
  implicit none
  integer, parameter :: iMethod=2
  real(8), allocatable :: M_table(:,:),K_table(:,:)
contains
  subroutine swap_error(where, message)
    character(*) :: where,message
    print *,where,message
    stop 90
  end subroutine
"""
DRIVER = """end module
program verify
  use isolated
  use MOD_MvG
  use, intrinsic :: ieee_arithmetic
  implicit none
  real(8), parameter :: wilt=-20000.d0
  real(8) :: p430,h,m,k,prev,expect,base(2),onlym,water
  integer :: lay,n,rep
  water=0.2d0
  p430=-10.d0**4.3d0
  do rep=1,3
    call get_MFLP_K(1)
    do lay=1,2
      call get_MFLP_K(2,wilt,lay,m,k)
      if (abs(m)>1.d-15 .or. abs(k-hconduc(lay,wilt,water,10.d0))>1.d-15) stop 1
      call get_MFLP_K(2,wilt-1.d0,lay,m,k)
      if (m/=0.d0 .or. k/=0.d0) stop 2
      call get_MFLP_K(2,p430,lay,m,k)
      expect=0.5d0*(hconduc(lay,wilt,water,10.d0)+hconduc(lay,p430,water,10.d0))*(p430-wilt)
      if (abs(m-expect)>1.d-12 .or. abs(k-hconduc(lay,p430,water,10.d0))>1.d-12) stop 3
      call get_MFLP_K(2,p430,lay,onlym)
      if (abs(onlym-m)>1.d-15) stop 4
      prev=0.d0
      do n=0,10000
        h=wilt+dble(n)*19998.9d0/10000.d0
        call get_MFLP_K(2,h,lay,m,k)
        if (.not.ieee_is_finite(m) .or. .not.ieee_is_finite(k)) stop 5
        if (m<prev-1.d-12 .or. k<=0.d0) stop 6
        prev=m
      end do
      if (rep==1) base(lay)=m
      if (rep>1 .and. abs(m-base(lay))>1.d-12) stop 7
      ! Explicit wet branch and repeat after another allocation.
      call get_MFLP_K(2,0.d0,lay,m,k)
      if (.not.ieee_is_finite(m) .or. k/=dble(lay)) stop 8
    end do
    M_table=ieee_value(0.d0,ieee_quiet_nan)
    K_table=ieee_value(0.d0,ieee_quiet_nan)
  end do
  print *, 'PASS Fortran: extracted routine, 2 layers, 3 allocations, 60006 sample lookups'
end program
"""


def compile_test():
    compiler = shutil.which("gfortran")
    if not compiler:
        raise SystemExit("gfortran missing: compiled regression NOT RUN")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        f = tmp / "SWAP" / SOURCE.name
        f.parent.mkdir()
        shutil.copyfile(SOURCE, f)
        with (HERE / "fix.patch").open("rb") as patch:
            subprocess.run(["patch", "--binary", "-p1", "--fuzz=0"], cwd=tmp, stdin=patch, check=True)
        s = f.read_text()
        start = s.index("subroutine get_MFLP_K (")
        end = s.index("end subroutine get_MFLP_K", start) + len("end subroutine get_MFLP_K")
        (tmp / "test.f90").write_text(STUBS + s[start:end] + "\n" + DRIVER)
        subprocess.run([compiler, "-O0", "-g", "-ffree-line-length-none", "-fcheck=all",
                        "-ffpe-trap=invalid,zero,overflow", "-finit-real=snan",
                        "test.f90", "-o", "verify"], cwd=tmp, check=True)
        subprocess.run([str(tmp / "verify")], cwd=tmp, check=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--oracle-only", action="store_true")
    args = p.parse_args()
    oracle()
    if not args.oracle_only:
        compile_test()
