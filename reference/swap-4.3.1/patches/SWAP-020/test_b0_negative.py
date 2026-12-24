#!/usr/bin/env python3
"""Deterministic negative control of B0/B1.12 uninitialized lookup accesses.

Poison fresh allocatable arrays with a finite, nonphysical marker BEFORE table
initialization. The original source is unchanged otherwise. This demonstrates
read-before-write irrespective of allocator contents; not a claim about the
natural value of uninitialized memory. Verify supplied B0 archive when present.
"""
import argparse, importlib.util, shutil, subprocess, tempfile
from pathlib import Path
from test_cutoff import STUBS

HERE=Path(__file__).resolve().parent

def helper():
    s=importlib.util.spec_from_file_location('swap020_apply',HERE/'apply_and_verify.py')
    m=importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

DRIVER="""end module
program verify
  use isolated
  use, intrinsic :: ieee_arithmetic
  implicit none
  real(8) :: m,k
  integer :: layer
  do layer=1,2
    call get_MFLP_K(1)
    call get_MFLP_K(2,-19990.d0,layer,m,k)
    if (EXPECT_LEGACY) then
      if (m>=0.d0 .or. k>=0.d0) stop 1
      call get_MFLP_K(2,-10.d0**4.3d0,layer,m,k)
      if (k>=0.d0) stop 2
    else
      if (.not.ieee_is_finite(m) .or. .not.ieee_is_finite(k)) stop 3
      if (m<=0.d0 .or. k<=0.d0) stop 4
      call get_MFLP_K(2,-10.d0**4.3d0,layer,m,k)
      if (m<=0.d0 .or. k<=0.d0) stop 5
      call get_MFLP_K(2,-20000.d0,layer,m,k)
      if (m/=0.d0 .or. k<=0.d0) stop 6
    end if
  end do
  print *, 'PASS deterministic poisoned-table test'
end program
"""

def run(source, legacy, opt):
    s=source.decode().replace('\r\n','\n')
    start=s.index('subroutine get_MFLP_K (')
    end=s.index('end subroutine get_MFLP_K',start)+len('end subroutine get_MFLP_K')
    routine=s[start:end]
    needle='      if (allocated(M_table)) deallocate(M_table); allocate(M_table(Mcount, numlay))'
    assert routine.count(needle)==1
    routine=routine.replace(needle,needle+'\n      K_table=-1.d99\n      M_table=-1.d99')
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        f=tmp/'probe.f90'
        f.write_text(STUBS+routine+'\n'+DRIVER.replace('EXPECT_LEGACY','.true.' if legacy else '.false.'))
        compiler=shutil.which('gfortran')
        if not compiler: raise RuntimeError('gfortran missing')
        subprocess.run([compiler,opt,'-ffree-line-length-none','-fcheck=all','-ffpe-trap=invalid,zero,overflow',str(f),'-o',str(tmp/'verify')],cwd=tmp,check=True)
        subprocess.run([str(tmp/'verify')],cwd=tmp,check=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--b0-archive',type=Path)
    p.add_argument('--candidate',type=Path,required=True)
    a=p.parse_args()
    h=helper()
    original=h.verify_b0(a.b0_archive) if a.b0_archive else (HERE.parent.parent/'b1_11_frost_source/SWAP/RWU_micro.f90').read_bytes()
    h.require(h.sha(original)==h.B0_TARGET,'original target identity')
    corrected=a.candidate.read_bytes()
    h.require(h.sha(corrected)==h.POSTIMAGE,'candidate target identity')
    for opt in ('-O0','-O2'):
        print('legacy',opt,flush=True)
        run(original,True,opt)
        print('corrected',opt,flush=True)
        run(corrected,False,opt)
    print('PASS: original poisoned reads reproduced and eliminated in SWAP-020, O0 and O2')

if __name__=='__main__':
    main()
