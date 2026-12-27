"""Render exact additional probes; unchanged baseline/candidate owner fixtures stay intact."""
import argparse
import hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
FIXTURE=ROOT/'integration/architecture-modularity01/macro_switch_supported.f90'
TEST=ROOT/'tests/arch_mod_next/test_swbotb2_owner.f90'
FIXTURE_SHA256='21ddfa27ce238138ede3fa23d6e636d43c8524ed62e27a835a6550b22656064e'

def replace_once(text,before,after):
    if text.count(before)!=1: raise ValueError(f'expected exactly one fixture seam: {before}')
    return text.replace(before,after,1)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--compatibility-test', type=Path, default=TEST,
                   help='Exact independent test source, for use against baseline owner API')
    a=p.parse_args(); out=a.output.resolve(); out.mkdir(parents=True,exist_ok=True)
    raw=FIXTURE.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=FIXTURE_SHA256: raise ValueError('original macro fixture drift')
    text=raw.decode()
    active=replace_once(text,"  call require(off_result_first%completed,'first actual off trial')", """  call require(off_result_first%completed,'first actual off trial')
  call require(abs(off_observation%bottom_flux-0.001_real64)<=1.0e-15_real64,'active SWBOTB2 delivered nonzero table rate')
  call require(abs(off_result_first%mass%total_in-0.001_real64*dt)<=1.0e-10_real64,'independent expected lower-boundary inflow')
  write(*,'(a,1x,z16.16,1x,z16.16)')'SWBOTB2_ACTIVE_BOTTOM',transfer(off_observation%bottom_flux,0_int64),transfer(off_result_first%mass%total_in,0_int64)""")
    active=replace_once(active,'    f%bottom_head=-100.0_real64',"""    f%bottom_head=-100.0_real64
    block
      integer :: control_status
      allocate(f%legacy_swbotb2_control)
      call f%legacy_swbotb2_control%initialize_table(0._real64,0._real64,[0._real64,1._real64], &
           [0.001_real64,0.001_real64],control_status)
      call require(control_status==0,'active SWBOTB2 control initialized')
    end block""")
    # The nonzero control is a diagnostic refusal in both existing hydrostatic
    # fixture trees; do not modify numerical gates to make this fixture pass.
    (out/'swbotb2_active_probe.f90').write_text(active)
    override=replace_once(active,'abs(off_observation%bottom_flux-0.001_real64)<=1.0e-15_real64','off_observation%bottom_flux==0._real64')
    override=replace_once(override,'active SWBOTB2 delivered nonzero table rate','active SWBOTB2 owner overrides contradictory scalar')
    override=replace_once(override,'abs(off_result_first%mass%total_in-0.001_real64*dt)<=1.0e-10_real64','abs(off_result_first%mass%total_in)<=1.0e-10_real64')
    override=replace_once(override,'independent expected lower-boundary inflow','independent expected zero lower-boundary inflow')
    override=replace_once(override,'    f%bottom_flux=0.0_real64','    f%bottom_flux=0.001_real64')
    override=replace_once(override,'[0.001_real64,0.001_real64],control_status)','[0._real64,0._real64],control_status)')
    (out/'swbotb2_override_probe.f90').write_text(override)
    compat=replace_once(a.compatibility_test.read_text(),'use mod_fmr_legacy_swbotb2_bottom_boundary_provider,','use mod_fmr_serialized_reference_backend,')
    (out/'swbotb2_compat_probe.f90').write_text(compat)

if __name__=='__main__':main()
