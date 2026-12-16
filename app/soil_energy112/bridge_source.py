"""Explicit liquid-export bridge; original E26 defaults remain literal."""
import hashlib
from app.soil_energy26.render_runtime import adapter
from app.soil_energy24.render_original import transform
H=lambda b:hashlib.sha256(b).hexdigest()

def render():
 original,parent=adapter();start=original.index(b'subroutine energy24_try_temperature(task,trial_status)');end=original.index(b'\nend subroutine\n',start)+len(b'\nend subroutine\n');trial=original[start:end]
 pairs=[
 (' use iso_c_binding,only:c_int\n',' use iso_c_binding,only:c_int\n use iso_c_binding,only:c_int8_t\n use mod_soiltemperature,only:get_b1_private105,put_b1_private105\n',1),
 (' integer(c_int),intent(out)::trial_status\n',' integer(c_int),intent(out)::trial_status\n integer(c_int8_t),allocatable,target::private_before112(:)\n integer::private_status112\n',1),
 (' thermal_trial:block\n'," if(task==2)then\n  call get_b1_private105(private_before112,private_status112)\n  if(private_status112/=0)then\n   trial_status=E14_CACHE;return\n  endif\n endif\n thermal_trial:block\n",1),
 ('  ipos_qtop=saved_qtop;ipos_tetop=saved_tetop_pos;ipos_tebot=saved_tebot_pos\n',"  ipos_qtop=saved_qtop;ipos_tetop=saved_tetop_pos;ipos_tebot=saved_tebot_pos\n  call put_b1_private105(private_before112,private_status112)\n  if(private_status112/=0)error stop 'Selected liquid-export B1 private rollback failed closed'\n",1)]
 selected,inverse=transform(trial,pairs,'Selected numeric B1 opaque capture and existing managed-refusal restore only; E26 heat/export owner, water policy, physics and original native schema literal')
 body=original[:start]+selected+original[end:]
 inverse.update(parent_adapter=parent,parent_adapter_sha256=H(original),original_E26_default_modified=False,original_archive_or_provider_modified=False,physical_equations_parameters_or_acceptance_limits_changed=False,private_capture_before_original_numeric_trial=True,private_restore_only_on_existing_managed_refusal=True,foreign_or_failed_restore_fails_closed=True)
 return body,inverse
