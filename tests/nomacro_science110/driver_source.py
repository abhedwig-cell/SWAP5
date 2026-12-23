"""Current original instantaneous callback, accepted prefix and opaque observations."""
from tests.nomacro_energy22.rollback import driver
from app.soil_energy24.render_original import transform

def render(allocated_table=False,interception_law=1):
 original,parent=driver();pairs=[]
 def add(a,b):pairs.append((a,b,1))
 def block(s):return '#ifdef PRIVATE105\n'+s+'#endif\n'
 add(' implicit none\n',block(' use iso_c_binding,only:c_int8_t\n use mod_soiltemperature,only:get_b1_private105,put_b1_private105\n')+' implicit none\n'+block(' integer(c_int8_t),allocatable,target::private_initial(:),private_now(:),private_direct(:),private_bad(:)\n integer::private_status\n'))
 warm=" ! One reachable real accepted instantaneous callback precedes the trial.\n task=2\n call energy22_try_temperature(task,status)\n if(status/=E14_OK)error stop 'instantaneous warm prefix refused'\n t1900=t1900+dt;thetm1=theta\n do i=1,numnod\n  theta(i)=thetm1(i)+dt*(-q(i)+q(i+1)-qrot(i))/dz(i)\n enddo\n save_theta=theta\n"
 add(' save_tsoil=tsoil;save_heacon=heacon;save_heacap=heacap\n',warm+block(" call get_b1_private105(private_initial,private_status)\n if(private_status/=0)error stop 'private110 initial capture refused'\n")+' save_tsoil=tsoil;save_heacon=heacon;save_heacap=heacap\n')
 add(" control=physical_bytes();call write_bytes('DIRECT_CONTROL_STATE.bin',control)\n"," control=physical_bytes();call write_bytes('DIRECT_CONTROL_STATE.bin',control)\n"+block(" call get_b1_private105(private_direct,private_status)\n if(private_status/=0)error stop 'private110 direct capture refused'\n call private_file('PRIVATE_DIRECT.bin')\n"))
 add(" call write_bytes('REFUSAL_PHYSICAL_BEFORE.bin',before)",block(" ! Preparation only, before unwrapped witness and managed trial.\n call put_b1_private105(private_initial,private_status)\n if(private_status/=0)error stop 'private110 pretrial setup refused'\n call private_file('PRIVATE_BEFORE.bin')\n")+" call write_bytes('REFUSAL_PHYSICAL_BEFORE.bin',before)")
 add(" if(physical_bytes()/=before)error stop 'test restoration differs from original initial state'",block(" call put_b1_private105(private_initial,private_status)\n if(private_status/=0)error stop 'private110 pretrial restoration refused'\n")+" if(physical_bytes()/=before)error stop 'test restoration differs from original initial state'")
 add(" call write_bytes('REFUSAL_INPUT_AFTER.bin',input_bytes())"," call write_bytes('REFUSAL_INPUT_AFTER.bin',input_bytes())\n"+block(" ! No private/global restore between managed refusal and valid retry.\n call private_file('PRIVATE_AFTER_REFUSAL.bin')\n"))
 add(" call write_bytes('RETRY_STATE.bin',physical_bytes())"," call write_bytes('RETRY_STATE.bin',physical_bytes())\n"+block(" call private_file('PRIVATE_RETRY.bin')\n if(any(private_now/=private_direct))error stop 'private110 direct/retry differs'\n private_bad=private_now;private_bad(size(private_bad))=ieor(private_bad(size(private_bad)),1_c_int8_t)\n call put_b1_private105(private_bad,private_status)\n if(private_status/=3)error stop 'private110 corrupt payload accepted'\n private_bad=private_now;private_bad(1)=ieor(private_bad(1),1_c_int8_t)\n call put_b1_private105(private_bad,private_status)\n if(private_status/=2)error stop 'private110 foreign header accepted'\n call get_b1_private105(private_bad,private_status)\n if(private_status/=0.or.any(private_bad/=private_now))error stop 'private110 invalid import mutated state'\n"))
 add('contains\n','contains\n'+block(" subroutine private_file(name)\n  character(*),intent(in)::name\n  integer::unit\n  call get_b1_private105(private_now,private_status)\n  if(private_status/=0)error stop 'private110 observation failed'\n  open(newunit=unit,file=name,status='new',access='stream',form='unformatted')\n  write(unit)private_now;close(unit)\n end subroutine\n"))
 if allocated_table:
  add(' implicit none\n',' use mod_swap_base,only:swinco,fl_initialize,unit_swp,unit_err,swpfilnam\n implicit none\n')
  add(' task=11\n'," ! Manufactured restart-initialization branch: the original reader owns allocation.\n ! Original numeric task1 retains TSOILTB when SWINCO3, task11 does not read it.\n call get_command_argument(6,swpfilnam)\n if(len_trim(swpfilnam)==0)error stop 'missing original table case'\n swinco=3;fl_initialize=.false.;unit_swp=800;unit_err=100\n open(unit=unit_err,file='ORIGINAL_READER.err',status='new')\n task=1\n call energy22_try_temperature(task,status)\n if(status/=E14_OK)error stop 'original allocated table setup refused'\n task=11\n")
 assert interception_law in [1,2]
 if interception_law==2:pairs.append(('sw_inter=1','sw_inter=2',2))
 body,inverse=transform(original.encode(),pairs,'One accepted prefix and conditional opaque observations only; no external restore between managed refusal and valid retry')
 inverse['interception_law']=interception_law
 inverse['allocated_original_table_reader_selected']=allocated_table
 inverse['table_scope']='Manufactured SWINCO3 initialization via original numeric task1; task11 initializes DeVries only; original case/table bytes unmodified' if allocated_table else 'Original unallocated-table control'
 inverse.update(parent_fixture=parent,accepted_prefix_callbacks=1,no_external_restore_between_managed_refusal_and_retry=True,hydrological_model_periods_executed=0)
 return body,inverse
