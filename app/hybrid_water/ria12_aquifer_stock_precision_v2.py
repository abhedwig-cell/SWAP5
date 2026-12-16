"""Explicit stock precision plus original final independent/kernel receipt guard.
The original strict receipts and1e-10 limit remain; no state or flux correction.
"""
from dataclasses import replace
from pathlib import Path
import hashlib
import ria12_aquifer_stock_precision as original
import aquifer_committed_water_reference as reference
POLICY='ria12-aquifer-stock-precision-and-committed-receipts-v2'

def require_project(project):
    if project.water_polish_policy!=POLICY:return None
    return original.require_project(replace(project,water_polish_policy=original.POLICY))

def apply_build(output,donor_build,project,patched):
    if require_project(project) is None:return patched
    patched=original.apply_build(output,donor_build,replace(project,water_polish_policy=original.POLICY),patched)
    output=Path(output);(output/(reference.MODULE+'.f90')).write_text(reference.source(),encoding='cp1252')
    path=output/'hybrid_ria12_aquifer_terminal_water.f90';text=path.read_text(encoding='cp1252')
    old='  public :: terminal_water_terms, terminal_water_residual';assert text.count(old)==1
    text=text.replace(old,old+', committed_terminal_water_residual')
    old='end module';assert text.count(old)==1
    extra="""  real(8) function committed_terminal_water_residual() result(value)
    use hybrid_aquifer_committed_water_reference,only:committed_water_receipts
    real(8)::terms(28),independent,kernel
    call terminal_water_terms(terms)
    call committed_water_receipts(terms,independent,kernel)
    value=max(abs(independent),abs(kernel))
  end function
"""
    text=text.replace(old,extra+old);path.write_text(text,encoding='cp1252')
    path=output/'headcalc.f90';text=path.read_text(encoding='cp1252')
    old='use hybrid_ria12_aquifer_terminal_water,only:terminal_water_residual';assert text.count(old)==1
    text=text.replace(old,old+',committed_terminal_water_residual\n   use variables,only:tcum')
    old='         if(abs(terminal_water_residual())>1d-10*(t1900-budget_start+dt))flnonconv=.true.';assert text.count(old)==1
    text=text.replace(old,old+"\n         if(tcum+dt>=1d0-1d-8)then\n            if(committed_terminal_water_residual()>1d-10)flnonconv=.true.\n         endif")
    path.write_text(text,encoding='cp1252')
    return [reference.MODULE,*patched]

def metadata(project):
    if require_project(project) is None:return None
    result=original.metadata(replace(project,water_polish_policy=original.POLICY))
    return dict(result,policy=POLICY,original_stock_precision_policy=original.POLICY,
      committed_receipt_controller_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
      committed_receipt_source_sha256=hashlib.sha256(reference.source().encode('cp1252')).hexdigest(),
      final_original_independent_and_kernel_receipts_checked_before_acceptance=True,
      final_original_bound_cm='1e-10',old_final_guard_or_threshold_relaxed=False,
      no_projected_to_final_field_identity_claim_outside_observed_failure=True,
      whole_host_qualified=False)
