"""Choose one explicit mean7 owner; preserve the admitted water60 owner."""
import mean7_table60_native as water
import mean7_constituents61_native as constituent


def owner(project):return constituent if constituent.enabled(project) else water
def enabled(project):return owner(project).enabled(project)
def magic(project):
 m=owner(project);return m.magic_for(project) if m is constituent else m.MAGIC
def metadata(project):return owner(project).metadata(project)
def apply_build(output,reference,project,patched):
 from mean7_crop63 import apply_build as crop_build
 patched=crop_build(output,reference,project,patched)
 m=owner(project);patched=m.apply_build(output,reference,project,patched)
 if m is constituent:
  from mean7_constituents61_chemical_state import apply_build as chemical_build
  patched=chemical_build(output,project,patched)
  from mean7_constituents61_age_state import apply_build as age_build
  patched=age_build(output,project,patched)
 from mean7_thermal62_native_guard import apply_build as thermal_build
 patched=thermal_build(output,project,patched)
 from mean7_crop63_native_guard import apply_build as crop_guard
 return crop_guard(output,project,patched)
def validate_candidate(raw,receipt,project):return owner(project).validate_candidate(raw,receipt,project)
def validate_bundle(bundle,reference,project,identity):
 m=owner(project);foreign='mean7_table60' if m is constituent else 'mean7_constituents61'
 if identity.get(foreign) is not None:raise ValueError('Multiple or foreign mean7 parameter owners')
 m.validate_bundle(bundle,reference,project,identity)
 if m is constituent:
  from mean7_constituents61_chemical_state import validate_sources
  validate_sources(bundle,project)
  from mean7_constituents61_age_state import validate_sources as validate_age_sources
  validate_age_sources(bundle,project)
 from mean7_thermal62_native_guard import validate_sources as validate_thermal_sources
 from mean7_crop63 import project_selection
 if project_selection(project) is not None:
  # Invert the outer crop layer before validating its exact thermal parent.
  # Reapplying the thermal day splice around an unremoved crop day splice
  # would otherwise reverse their order and reject the genuine postimage.
  from pathlib import Path
  from mean7_crop63_native_guard import parent as crop_parent
  from mean7_thermal62_native_guard import parent as thermal_parent
  thermal_parent(crop_parent((Path(bundle)/'swap.f90').read_text(encoding='cp1252')))
 else:validate_thermal_sources(bundle,project)
 from mean7_crop63 import validate_bundle as validate_crop
 validate_crop(bundle,reference,project,identity)
 from mean7_crop63_native_guard import validate_sources as validate_crop_guard
 validate_crop_guard(bundle,project)
