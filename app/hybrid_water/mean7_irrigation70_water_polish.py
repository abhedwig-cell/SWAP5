"""Explicit extra Newton target after a measured irrigation70 prefix failure.

No equation, reported stock/flux, retry clock, state schema or acceptance limit changes.
"""
from pathlib import Path
import hashlib,json
POLICY='mean7-fixed-irrigation-strict-water-1e-12-polish70-v1'
PARENT_LF_SHA256='e8693175f3c0497d83fa9a59868250d4c0b76ca4e8a88de8d825ae5c25f6255f'
ANCHOR='         if (abs(budget_total+budget_step)>1d-10*(t1900-budget_start+dt)) flnonconv=.true.'
EXTRA='         if (abs(budget_total+budget_step)>1d-12) flnonconv=.true.'
H=lambda b:hashlib.sha256(b).hexdigest()

def require_project(project):
 if project.water_polish_policy!=POLICY:return None
 from mean7_irrigation70 import project_selection
 q=project_selection(project)
 if q is None or project.time_step_policy!='original-adaptive-day-seed-v1' or project.soil_table_policy!='original-tspack-v1':raise ValueError('Irrigation70 polishing requires its explicit fixed-irrigation original mean7 domain')
 return q

def compatible_policy(project):
 return project.water_polish_policy=='strict-water-always-polish-v1' or require_project(project) is not None

def metadata(project):
 q=require_project(project)
 if q is None:return None
 return dict(policy=POLICY,source_sha256=H(Path(__file__).read_bytes()),whole_original_HeadCalc_parent_LF_sha256=PARENT_LF_SHA256,original_day_and_prefix_water_limits_cm='1e-10',additional_original_Newton_target_cm='1e-12',physical_equations_changed=False,reported_stocks_or_fluxes_adjusted=False,original_strict_guard_retained=True,new_state_or_time_policy=False,automatic_fallback=False)

def source(text):
 text=text.replace('\r\n','\n')
 if H(text.encode('cp1252'))!=PARENT_LF_SHA256 or text.count(ANCHOR)!=1 or EXTRA in text:raise ValueError('Foreign complete original irrigation70 strict-water HeadCalc parent')
 return text.replace(ANCHOR,ANCHOR+'\n'+EXTRA,1)

def parent(text):
 actual=text.replace('\r\n','\n')
 if actual.count(ANCHOR+'\n'+EXTRA)!=1:raise ValueError('Foreign explicit irrigation70 Newton target')
 original=actual.replace(ANCHOR+'\n'+EXTRA,ANCHOR,1)
 if source(original)!=actual:raise ValueError('Changed irrigation70 HeadCalc beyond the explicit extra Newton target')
 return original

def apply_build(output,project,patched):
 record=metadata(project)
 if record is None:return patched
 path=Path(output)/'headcalc.f90';before=path.read_text(encoding='cp1252');after=source(before);path.write_text(after,encoding='cp1252')
 (Path(output)/'MEAN7_IRRIGATION70_WATER_POLISH_BUILD_V1.json').write_text(json.dumps(dict(record,before_LF_sha256=H(before.encode('cp1252')),after_LF_sha256=H(after.encode('cp1252'))),indent=2)+'\n',encoding='utf8')
 if 'headcalc' not in patched:patched.append('headcalc')
 return patched

def validate_sources(bundle,project):
 if require_project(project) is not None:parent((Path(bundle)/'headcalc.f90').read_text(encoding='cp1252'))
