"""Explicit growing Newton error allowance; original acceptance stays1e-10.

A constant accumulated target can exhaust its entire allowance before a later
trial; shrinking that trial cannot repair already accepted roundoff. This
policy gives the additional iteration target a1e-12 initial allowance and
1e-12/day slope, preserving all original physical and strict acceptance guards.
"""
from pathlib import Path
import hashlib,json
import coefficient55_water_polish as base
POLICY='coefficient-affine-water-1e-12-rollback-retry55-v3'
EXTRA='         if (abs(budget_total+budget_step)>1d-12*(1d0+t1900-budget_start+dt)) flnonconv=.true.'

def require_project(project):
 if project.water_polish_policy!=POLICY:return None
 from dataclasses import replace
 selected=base.require_project(replace(project,water_polish_policy=base.POLICY))
 if selected['selectors']['SWHEA']!=0:raise ValueError('Affine coefficient55 first scope requires explicitly selected constant temperature')
 return selected

def metadata(project):
 if require_project(project) is None:return None
 return dict(policy=POLICY,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),composed_retry_provider_sha256=hashlib.sha256(Path(base.__file__).read_bytes()).hexdigest(),initial_additional_Newton_allowance_cm='1e-12',additional_Newton_allowance_rate_cm_per_day='1e-12',original_day_and_every_prefix_acceptance_cm='1e-10',additional_end_of_one_day_target_cm='2e-12',thirty_five_day_target_sum_bound_cm='7e-11',physical_equations_changed=False,stock_or_flux_adjustment=False,automatic_fallback=False,complete_parent_authority=base.PARENT_AUTHORITY)

def source(parent):
 text=base.source(parent)
 if text.count(base.EXTRA)!=1:raise ValueError('Foreign coefficient55 constant Newton target')
 return text.replace(base.EXTRA,EXTRA,1)

def head_parent(text,project):
 if require_project(project) is None:return text
 parent=base.retained_parent()
 if text.replace('\r\n','\n')!=source(parent):raise ValueError('Foreign complete affine coefficient55 HeadCalc provider')
 return parent

def validate_sources(bundle,reference,project):
 if require_project(project) is None:return
 head_parent((Path(bundle)/'headcalc.f90').read_text(encoding='cp1252'),project)
 if (Path(bundle)/'timecontrol.f90').read_text(encoding='cp1252')!=base.time_source((Path(reference)/'build/swap-selected/timecontrol.f90').read_bytes()):raise ValueError('Foreign complete affine coefficient55 retry timecontrol')

def apply_build(output,donor_build,project,patched):
 record=metadata(project)
 if record is None:return patched
 output=Path(output);path=output/'headcalc.f90';parent=path.read_text(encoding='cp1252');path.write_text(source(parent),encoding='cp1252')
 path=output/'timecontrol.f90'
 if path.exists():raise ValueError('Unexpected prior affine coefficient55 timecontrol composition')
 path.write_text(base.time_source((Path(donor_build)/'swap-selected/timecontrol.f90').read_bytes()),encoding='cp1252')
 if 'timecontrol' not in patched:patched.append('timecontrol')
 (output/'COEFFICIENT55_AFFINE_WATER_POLISH_BUILD_V3.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
 return patched
