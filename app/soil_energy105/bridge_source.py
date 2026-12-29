"""Selected private-state bridge: failure-path restoration, unchanged equations."""
import difflib,hashlib,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2];BASE='3a0420f465d29ef5642459925303239aa8b5434c';PATH='app/soil_energy08/original_temperature.f90'
H=lambda b:hashlib.sha256(b).hexdigest()
def render():
 old=subprocess.check_output(['git','cat-file','blob',BASE+':'+PATH],cwd=R).replace(b'\r\n',b'\n');assert (R/PATH).read_bytes().replace(b'\r\n',b'\n')==old
 source=old.decode();start=source.index('subroutine energy14_try_temperature(task,trial_status)');end=source.index('\nend subroutine\n',start)+len('\nend subroutine\n');prefix=source[:start];suffix=source[end:];s=source[start:end]
 needle=' use iso_c_binding,only:c_int\n';assert s.count(needle)==1;s=s.replace(needle,needle+' use iso_c_binding,only:c_int8_t\n use mod_soiltemperature,only:get_b1_private105,put_b1_private105\n',1)
 needle=' integer(c_int),intent(out)::trial_status\n';assert s.count(needle)==1;s=s.replace(needle,needle+' integer(c_int8_t),allocatable,target::private_before105(:)\n integer::private_status105\n',1)
 needle=' thermal_trial:block\n';assert s.count(needle)==1;s=s.replace(needle," if(task==2)then\n  call get_b1_private105(private_before105,private_status105)\n  if(private_status105/=0)then\n   trial_status=E14_CACHE;return\n  endif\n endif\n"+needle,1)
 needle='  ipos_qtop=saved_qtop;ipos_tetop=saved_tetop_pos;ipos_tebot=saved_tebot_pos\n';assert s.count(needle)==1
 s=s.replace(needle,needle+"  call put_b1_private105(private_before105,private_status105)\n  if(private_status105/=0)error stop 'Selected B1 private rollback could not restore its original context'\n",1)
 body=(prefix+s+suffix).encode();a=old.decode().splitlines(keepends=True);b=body.decode().splitlines(keepends=True);edits=[]
 for tag,i,j,k,l in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_opcodes():
  if tag!='equal':edits.append(dict(old_start=i,old_end=j,new_start=k,new_end=l,old=''.join(a[i:j]),new=''.join(b[k:l])))
 restored=list(b)
 for e in reversed(edits):assert ''.join(restored[e['new_start']:e['new_end']])==e['new'];restored[e['new_start']:e['new_end']]=e['old'].splitlines(keepends=True)
 assert ''.join(restored).encode()==old
 return body,dict(baseline=BASE,parent_path=PATH,parent_LF_sha256=H(old),selected_bridge_sha256=H(body),complete_source_inverse=edits,original_source_path_modified=False,original_archive_modified=False,physical_equations_parameters_or_acceptance_limits_changed=False,private_capture_before_original_numeric_trial=True,private_restore_only_on_existing_managed_refusal=True,foreign_or_failed_private_restore_fails_closed=True,default_public_bridge_not_yet_replaced=True)
