"""Exact accepted55 retry plus the existing closed CDE clock receipt and epoch."""
from pathlib import Path
import hashlib
POLICY='external-closed-cde-monthly-clock-strict-water-retry59-v1'
H=lambda b:hashlib.sha256(b).hexdigest()


def selected(project):
 if getattr(project,'water_polish_policy',None)!=POLICY:return None
 from coefficient58_calendar import selection
 from external_coefficients55 import selection as inputs
 q=selection(project);v=inputs(project.input_directory)
 if q is None or q.get('calendar59') is not True or q['kind']!='closed_cde' or not project.solute or v['bottom']!=6 or v['selectors']['SWKIMPL']!=0:raise ValueError('Calendar59 CDE retry requires explicit closed monthly CDE clock')
 return q


def head_source(polished):
 from coefficient55_water_polish import retained_parent,source
 from analytical_cde_calendar import render_clock_parent,CLOCK6_PARENT_SHA
 base=retained_parent();parent=render_clock_parent(base,6)
 if H(parent.encode('cp1252'))!=CLOCK6_PARENT_SHA:raise ValueError('Changed whole accepted closed CDE clock HeadCalc parent')
 return render_clock_parent(source(base),6) if polished else parent


def time_parent(original):
 from age_output_clock import render_timecontrol
 text=render_timecontrol(original.decode('cp1252') if isinstance(original,bytes) else original)
 edits=[('   use MOD_timer','   use MOD_timer\n   use hybrid_cde_clock_events,only:close_cde_clock_event,CDE_CLOCK_EVENT_OK'),('      real(8) :: dtEventEOD, dtEventPrint, dtEventRain, dtEventSSDI, dtEventRunon','      real(8) :: dtEventEOD, dtEventPrint, dtEventRain, dtEventSSDI, dtEventRunon\n      real(8)::hybrid_cde_old_dt,hybrid_cde_old_limit\n      integer::hybrid_cde_event_status\n      logical::hybrid_cde_event_changed')]
 closure="""      hybrid_cde_old_dt=dt;hybrid_cde_old_limit=get_dtEvent
      call close_cde_clock_event(tcum,dt_irr_event,dtCrit,dt,get_dtEvent,hybrid_cde_event_changed,hybrid_cde_event_status)
      if(hybrid_cde_event_status/=CDE_CLOCK_EVENT_OK)error stop 'Invalid actual local CDE clock event'
      if(hybrid_cde_event_changed)write(*,'(a,7(1x,es25.17e3))')'CDE_CLOCK_EVENT_CLOSURE', &
       tcum,hybrid_cde_old_dt,hybrid_cde_old_limit,dt_irr_event,dtCrit,dt,get_dtEvent
"""
 edits.append(('   end function get_dtevent',closure+'   end function get_dtevent'))
 for before,after in edits:
  if text.count(before)!=1:raise ValueError('Foreign complete original CDE clock time preimage')
  text=text.replace(before,after,1)
 return text


def time_source(original):
 from implicit_conductivity_retry import time_source as retry
 text=retry(time_parent(original))
 if text.count('swmacro==0.and.swkimpl==1')!=1:raise ValueError('Foreign original retry time selector')
 return text.replace('swmacro==0.and.swkimpl==1','swmacro==0.and.swkimpl==0',1).replace('Named implicit policy','Named explicit coefficient55 policy').replace('Invalid implicit original trial clock','Invalid coefficient55 original trial clock').replace('Implicit original retry reached clock resolution','Coefficient55 original retry reached clock resolution')


def metadata(project):
 q=selected(project)
 if q is None:return None
 from coefficient55_water_polish import PARENT_AUTHORITY
 from analytical_cde_calendar import CLOCK6_PARENT_SHA
 return dict(policy=POLICY,calendar=q,source_sha256=H(Path(__file__).read_bytes()),actual_qualified55_parent_authority=PARENT_AUTHORITY,actual_accepted_CDE_clock_parent_LF_sha256=CLOCK6_PARENT_SHA,additional_Newton_target_cm='1e-12',daily_and_every_prefix_limits_cm='1e-10',old55_exact_retry_and_finite_edits_used=True,original_CDE_clock_and_zero_bottom_receipt_retained=True,new_physical_store=False,physical_equations_changed=False,tolerance_relaxed=False)


def head_parent(text,project):
 if selected(project) is None:return text
 if text.replace('\r\n','\n')!=head_source(True):raise ValueError('Foreign complete strict original external CDE monthly clock HeadCalc')
 from coefficient55_water_polish import retained_parent
 return retained_parent()


def apply_build(output,reference,project,patched):
 if selected(project) is None:return patched
 output=Path(output);raw=(Path(reference)/'swap-selected/timecontrol.f90').read_bytes()
 head=output/'headcalc.f90';clock=output/'timecontrol.f90'
 if head.read_text(encoding='cp1252')!=head_source(False) or clock.read_text(encoding='cp1252')!=time_parent(raw):raise ValueError('Actual CDE monthly clock differs from independently derived complete original parent')
 head.write_text(head_source(True),encoding='cp1252');clock.write_text(time_source(raw),encoding='cp1252');return patched


def validate_sources(bundle,reference,project):
 if selected(project) is None:return
 head_parent((Path(bundle)/'headcalc.f90').read_text(encoding='cp1252'),project)
 raw=(Path(reference)/'build/swap-selected/timecontrol.f90').read_bytes()
 if (Path(bundle)/'timecontrol.f90').read_text(encoding='cp1252')!=time_source(raw):raise ValueError('Foreign complete external CDE monthly clock retry TimeControl')
