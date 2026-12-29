"""Add opaque observations to the admitted small real-B1 callback driver."""
from pathlib import Path
import hashlib
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
def block(text):return '#ifdef PRIVATE105\n'+text+'#endif\n'
def render():
 original=(R/'tests/nomacro_energy14/driver.f90').read_bytes().replace(b'\r\n',b'\n').decode();s=original;insertions=[];common=[]
 def before(needle,text):
  nonlocal s
  assert s.count(needle)==1,needle;raw=block(text);assert raw not in s;s=s.replace(needle,raw+needle,1);insertions.append(raw)
 def after(needle,text):
  nonlocal s
  assert s.count(needle)==1,needle;raw=block(text);assert raw not in s;s=s.replace(needle,needle+raw,1);insertions.append(raw)
 before(' implicit none\n',' use iso_c_binding,only:c_int8_t\n use mod_soiltemperature,only:get_b1_private105,put_b1_private105\n')
 after(' implicit none\n',' integer(c_int8_t),allocatable,target::private_initial(:),private_direct(:),private_before(:),private_after(:),private_retry(:),private_bad(:)\n integer::private_status\n')
 declaration=' integer::warm105\n';s=s.replace(' implicit none\n',' implicit none\n'+declaration,1);common.append(declaration)
 warm=" ! Explicit four accepted warm callbacks before any refusal observation.\n do warm105=1,4\n  call energy14_try_temperature(task+(-9_c_int),status)\n  if(status/=E14_OK)error stop 'private105 warm accepted prefix refused'\n  t1900=t1900+dt\n enddo\n"
 needle=' save_tsoil=tsoil;save_heacon=heacon;save_heacap=heacap\n';assert s.count(needle)==1;s=s.replace(needle,warm+needle,1);common.append(warm)
 before(' save_tsoil=tsoil;save_heacon=heacon;save_heacap=heacap\n'," call get_b1_private105(private_initial,private_status)\n if(private_status/=0)error stop 'private105 initial capture refused'\n call write_private105('PRIVATE105_INITIAL.bin',private_initial)\n")
 after(" control=physical_bytes();call write_bytes('DIRECT_CONTROL_STATE.bin',control)\n"," call get_b1_private105(private_direct,private_status)\n if(private_status/=0)error stop 'private105 direct capture refused'\n call write_private105('PRIVATE105_DIRECT.bin',private_direct)\n")
 before(" call write_bytes('REFUSAL_PHYSICAL_BEFORE.bin',before)\n"," ! Test preparation only: establish the same original private starting state.\n call put_b1_private105(private_initial,private_status)\n if(private_status/=0)error stop 'private105 test preparation restore refused'\n call get_b1_private105(private_before,private_status)\n if(private_status/=0.or.any(private_before/=private_initial))error stop 'private105 preparation differs'\n call write_private105('PRIVATE105_BEFORE.bin',private_before)\n")
 after(" rejected=physical_bytes();call write_bytes('UNWRAPPED_ORIGINAL_MUTATED.bin',rejected)\n"," call get_b1_private105(private_after,private_status)\n if(private_status/=0)error stop 'private105 original mutation capture refused'\n call write_private105('PRIVATE105_UNWRAPPED_MUTATED.bin',private_after)\n")
 before(" if(physical_bytes()/=before)error stop 'test restoration differs from original initial state'\n"," call put_b1_private105(private_before,private_status)\n if(private_status/=0)error stop 'private105 pretrial test restoration refused'\n call get_b1_private105(private_after,private_status)\n if(private_status/=0.or.any(private_after/=private_before))error stop 'private105 pretrial state differs'\n")
 after(" call write_bytes('REFUSAL_INPUT_AFTER.bin',input_bytes())\n"," ! From this point to valid retry, no external private/global restore.\n call get_b1_private105(private_after,private_status)\n if(private_status/=0)error stop 'private105 refusal observation failed'\n call write_private105('PRIVATE105_AFTER_REFUSAL.bin',private_after)\n")
 after(" call write_bytes('RETRY_STATE.bin',physical_bytes())\n"," call get_b1_private105(private_retry,private_status)\n if(private_status/=0)error stop 'private105 retry observation failed'\n call write_private105('PRIVATE105_RETRY.bin',private_retry)\n if(any(private_retry/=private_direct))error stop 'private105 direct retry persistent image differs'\n ! Observe integrity/header rejection after the physical retry, without mutations.\n private_bad=private_retry;private_bad(size(private_bad))=ieor(private_bad(size(private_bad)),1_c_int8_t)\n call put_b1_private105(private_bad,private_status)\n if(private_status/=3)error stop 'private105 corrupt payload accepted'\n private_bad=private_retry;private_bad(1)=ieor(private_bad(1),1_c_int8_t)\n call put_b1_private105(private_bad,private_status)\n if(private_status/=2)error stop 'private105 foreign header accepted'\n call get_b1_private105(private_bad,private_status)\n if(private_status/=0.or.any(private_bad/=private_retry))error stop 'private105 invalid import mutated state'\n")
 after('contains\n'," subroutine write_private105(path,data)\n  character(len=*),intent(in)::path\n  integer(c_int8_t),intent(in)::data(:)\n  integer::unit\n  open(newunit=unit,file=path,status='new',access='stream',form='unformatted',action='write')\n  write(unit)data;close(unit)\n end subroutine\n")
 restored=s
 for raw in reversed(insertions):assert restored.count(raw)==1;restored=restored.replace(raw,'',1)
 for raw in reversed(common):assert restored.count(raw)==1;restored=restored.replace(raw,'',1)
 assert restored==original
 return s.encode(),dict(original_fixture='tests/nomacro_energy14/driver.f90',original_LF_sha256=H(original.encode()),observation_driver_sha256=H(s.encode()),conditional_probe_insertions=insertions,common_warm_prefix_insertions=common,accepted_prefix_callbacks=4,test_preparation_restores_private_only_before_real_refusal=True,no_external_restore_between_managed_refusal_and_valid_retry=True,old_public_fixture_statements_literal=True,hydrological_model_periods_executed=0)
