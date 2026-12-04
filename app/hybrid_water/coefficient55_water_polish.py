"""Explicit additional original Newton target for strict closed coefficient receipts."""
from pathlib import Path
import hashlib,json
POLICY='coefficient-strict-water-1e-12-polish55-v1'
ANCHOR='         if (abs(budget_total+budget_step)>1d-10*(t1900-budget_start+dt)) flnonconv=.true.'
EXTRA='         if (abs(budget_total+budget_step)>1d-12) flnonconv=.true.'
# Independently read from the actual admitted AGE archive, not a candidate's
# mutable donor_generated inventory. This is whole-body inheritance only.
PARENT_LF_SHA256='e8693175f3c0497d83fa9a59868250d4c0b76ca4e8a88de8d825ae5c25f6255f'
PARENT_AUTHORITY=dict(commit='1fe792db48772b4598e13a98a4fd9d12f5446a96',archive='integration/f-ci/nomacro-complete01/AGE_CALENDAR_WINDOWS_O0_RAW.zip',archive_sha256='e0d8bca3ff3e1c098d9dbbc71c055640fb4b4629f98d86210d4a93dd771a4593',member='age-calendar-datearray-p3-plain-O0/build/headcalc.f90',member_raw_sha256='fa7d96c944d14dfa08d76d3b9939e7d01f4ae3077ba1542b084760bbfe17176b')

def require_project(project):
 if project.water_polish_policy!=POLICY:return None
 from external_coefficients55 import enabled,selection
 if not enabled(project):raise ValueError('Coefficient polishing requires explicit external coefficient inputs')
 selected=selection(project.input_directory)
 if selected['bottom']!=6 or selected['selectors']['SWKIMPL']!=0:raise ValueError('Coefficient polishing is bounded to explicit closed original water receipts')
 return selected

def metadata(project):
 q=require_project(project)
 if q is None:return None
 return dict(policy=POLICY,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),original_day_and_prefix_water_limits_cm='1e-10',additional_original_Newton_target_cm='1e-12',original_strict_guard_retained=True,physical_equations_changed=False,reported_stocks_or_fluxes_adjusted=False,automatic_fallback=False,original_time_policy_unchanged=True,complete_parent_lf_sha256=PARENT_LF_SHA256,parent_authority=PARENT_AUTHORITY)

def source(text):
 if text.count(ANCHOR)!=1 or EXTRA in text:raise ValueError('Foreign original coefficient strict-water Newton guard')
 if hashlib.sha256(text.replace('\r\n','\n').encode('cp1252')).hexdigest()!=PARENT_LF_SHA256:raise ValueError('Foreign complete original explicit coefficient HeadCalc parent')
 updated=text.replace(ANCHOR,ANCHOR+'\n'+EXTRA,1)
 assert updated.replace(ANCHOR+'\n'+EXTRA,ANCHOR,1)==text
 return updated

def head_parent(text,project):
 if require_project(project) is None:return text
 actual=ANCHOR+'\n'+EXTRA
 if text.count(actual)!=1:raise ValueError('Foreign explicit coefficient Newton target')
 parent=text.replace(actual,ANCHOR,1)
 if hashlib.sha256(parent.replace('\r\n','\n').encode('cp1252')).hexdigest()!=PARENT_LF_SHA256:raise ValueError('Foreign complete explicit coefficient HeadCalc provider')
 return parent

def apply_build(output,project,patched):
 record=metadata(project)
 if record is None:return patched
 path=Path(output)/'headcalc.f90';before=path.read_text(encoding='cp1252');after=source(before);path.write_text(after,encoding='cp1252')
 (Path(output)/'COEFFICIENT55_WATER_POLISH_BUILD_V1.json').write_text(json.dumps(dict(record,before_lf_sha256=hashlib.sha256(before.encode('cp1252')).hexdigest(),after_lf_sha256=hashlib.sha256(after.encode('cp1252')).hexdigest()),indent=2)+'\n',encoding='utf8')
 return patched
