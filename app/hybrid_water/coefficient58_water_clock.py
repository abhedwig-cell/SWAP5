"""Exact composition of accepted55 retry and existing original AGE clock."""
from pathlib import Path
import hashlib
POLICY='external-closed-age-clock-strict-water-retry58-v1'
H=lambda b:hashlib.sha256(b).hexdigest()
CLOCK_SOURCE='e3ec4954002fdb4e2e33f6315ccd156981a76cdf'
CLOCK_SOURCE_FILE_SHA256='dddb98fa57bbf1eb205388fb70cb8d687ac024bba19aceae189d78e4bc397acd'
HEAD_EDITS=[('   use hybrid_step_budget, only: projected_water_residual', '   use MOD_integral,only:hybrid_output_trial_residual\n   use hybrid_step_budget, only: projected_water_residual', 1), ('         if (abs(budget_total+budget_step)>1d-10*(t1900-budget_start+dt)) flnonconv=.true.', '         if (abs(budget_total+budget_step)>1d-10*(t1900-budget_start+dt)) flnonconv=.true.\n         if(abs(hybrid_output_trial_residual())>1d-10)flnonconv=.true.', 1)]
HEAD_OWNER_SOURCE_FILE_SHA256='da0e828b2b8db15706a190b57e3fc3946428e967ab395fd2b64bd4f27195c20a'
TIME_EDITS=[('   use MOD_timer', '   use MOD_timer\n   use hybrid_age_output_state,only:original_output_start_clock', 1), ('\n   select case (task)', '   real(8)::hybrid_age_print_epoch\n! Original initialization precedes native calendar restoration. Its local print\n! counter must not cap the persisted DT against the later global output epoch.\n   hybrid_age_print_epoch=tstart\n   if(task/=1)hybrid_age_print_epoch=original_output_start_clock\n\n   select case (task)', 1), ('t1900 - tstart + dtCrit', 't1900 - hybrid_age_print_epoch + dtCrit', 1), ('(tstart - t1900)', '(hybrid_age_print_epoch - t1900)', 2)]

def selected(project):
 if getattr(project,'water_polish_policy',None)!=POLICY:return None
 from coefficient58_calendar import selection
 from external_coefficients55 import selection as inputs
 q=selection(project);v=inputs(project.input_directory)
 if q is None or q['kind']!='age' or not q['clock'] or v['bottom']!=6 or v['selectors']['SWKIMPL']!=0:raise ValueError('Calendar58 clock retry requires explicit closed external AGE clock')
 return q

def transform(text,edits):
 for before,after,count in edits:
  if text.count(before)!=count:raise ValueError('Foreign complete calendar58 clock preimage')
  text=text.replace(before,after)
 return text

def parents():
 from coefficient55_water_polish import retained_parent
 base=retained_parent();return base,transform(base,HEAD_EDITS)

def head_source():
 from coefficient55_water_polish import source
 base,_=parents();return transform(source(base),HEAD_EDITS)

def time_source(original):
 from coefficient55_water_polish import time_source
 return transform(time_source(original),TIME_EDITS)

def metadata(project):
 q=selected(project)
 if q is None:return None
 from coefficient55_water_polish import metadata,PARENT_AUTHORITY,source
 base,parent=parents()
 return dict(policy=POLICY,calendar=q,source_sha256=H(Path(__file__).read_bytes()),actual_qualified55_parent_authority=PARENT_AUTHORITY,actual_original_AGE_clock_source=CLOCK_SOURCE,actual_original_AGE_clock_source_file_sha256=CLOCK_SOURCE_FILE_SHA256,actual_original_head_clock_owner_source_file_sha256=HEAD_OWNER_SOURCE_FILE_SHA256,actual_head_clock_owner='original_output.py',complete_original_clock_head_LF_sha256=H(parent.encode('cp1252')),additional_Newton_target_cm='1e-12',daily_and_every_prefix_limits_cm='1e-10',old55_exact_retry_and_finite_edits_used=True,original_clock_edits_unchanged=True,physical_equations_changed=False,new_physical_store=False,tolerance_relaxed=False)

def head_parent(text,project):
 if selected(project) is None:return text
 if text.replace('\r\n','\n')!=head_source():raise ValueError('Foreign complete strict original external AGE clock HeadCalc')
 # Read-only inverse of exactly declared clock and retry additions.
 return parents()[0]

def apply_build(output,reference,project,patched):
 if selected(project) is None:return patched
 from age_output_clock import render_timecontrol
 raw=(Path(reference)/'swap-selected/timecontrol.f90').read_bytes();head=Path(output)/'headcalc.f90';clock=Path(output)/'timecontrol.f90'
 if head.read_text(encoding='cp1252')!=parents()[1] or clock.read_text(encoding='cp1252')!=render_timecontrol(raw.decode('cp1252')):raise ValueError('Actual external AGE clock differs from independently derived original parent')
 head.write_text(head_source(),encoding='cp1252');clock.write_text(time_source(raw),encoding='cp1252');return patched

def validate_sources(bundle,reference,project):
 if selected(project) is None:return
 head_parent((Path(bundle)/'headcalc.f90').read_text(encoding='cp1252'),project)
 raw=(Path(reference)/'build/swap-selected/timecontrol.f90').read_bytes()
 if (Path(bundle)/'timecontrol.f90').read_text(encoding='cp1252')!=time_source(raw):raise ValueError('Foreign complete external AGE clock retry TimeControl')
