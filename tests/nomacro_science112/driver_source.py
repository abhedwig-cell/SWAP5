"""Actual public E26 caller; full semantic owner observation and pending refusal."""
from tests.nomacro_science108.driver_source import render as old
from app.soil_energy24.render_original import transform

PENDING=''' subroutine pending_export_control()
  type(canopy_export26_trial)::trial
  integer::st,unit,rejected
  logical::active
  character(:),allocatable::physical_before
  call prepare_export26(t1900,EXPORT26_HARVEST,sicact,sicact,trial,st)
  if(st/=0.or.sicact<=0d0)error stop 'pending112 real positive stock preparation refused'
  call stage_export26(trial,st)
  if(st/=0)error stop 'pending112 harvest staging refused'
  call peek_export26(trial,active,st)
  if(st/=0.or..not.active)error stop 'pending112 real pending owner absent'
  physical_before=physical_bytes()
  call write_bytes('PENDING_PHYSICAL_BEFORE.bin',physical_before)
  open(newunit=unit,file='EXPORT_PENDING_BEFORE.bin',status='new',access='stream',form='unformatted')
  call snapshot_export26(unit);close(unit)
#ifdef PRIVATE105
  call private_file('PRIVATE_PENDING_BEFORE.bin')
#endif
  task=2;call energy24_try_temperature(task,rejected)
  if(rejected==E14_OK)error stop 'pending112 incomplete export accepted thermal trial'
  if(physical_bytes()/=physical_before)error stop 'pending112 refusal changed physical globals'
  call write_bytes('PENDING_PHYSICAL_AFTER.bin',physical_bytes())
  open(newunit=unit,file='EXPORT_PENDING_AFTER.bin',status='new',access='stream',form='unformatted')
  call snapshot_export26(unit);close(unit)
#ifdef PRIVATE105
  call private_file('PRIVATE_PENDING_AFTER.bin')
#endif
  call peek_export26(trial,active,st)
  if(st/=0.or..not.active)error stop 'pending112 refusal lost the pending original owner'
  open(newunit=unit,file='PENDING_REFUSAL112.txt',status='new')
  write(unit,*)rejected,active,trial%stock0,trial%loss,trial%temperature,trial%heat
  close(unit)
  ! No fabricated final zero/reset or valid retry while the original loss is pending.
 end subroutine
'''

def render():
 body,parent=old();pairs=[
 ('only:observe_inventory24,inventory24,checkpoint_state24','only:observe_inventory24,inventory24,checkpoint_state24,snapshot_export26,configure_export_model26,EXPORT26_LIQUID,canopy_export26_trial,prepare_export26,stage_export26,peek_export26,EXPORT26_HARVEST',1),
 (" call heat_file('INITIAL_CANOPY_HEAT.bin',.false.)", " call configure_export_model26([0d0,80d0],18d0,EXPORT26_LIQUID,status)\n if(status/=0)error stop 'Explicit liquid export configuration refused'\n call heat_file('INITIAL_CANOPY_HEAT.bin',.false.)\n if(trim(label)=='refuse-pending-export')then\n  call pending_export_control()\n  stop\n endif",1),
 ('  write(unit)a,b,t,inflow,vapor,seq;close(unit)','  write(unit)a,b,t,inflow,vapor,seq\n  call snapshot_export26(unit);close(unit)',1),
 ('contains\n','contains\n'+PENDING,1)]
 out,inverse=transform(body,pairs,'Original accepted N34 warm/post-B1 caller plus actual E26 phase configuration, observational204-byte export owner and actual post-B1 pending-event refusal; no external restore between managed post-B1 refusal and valid retry')
 inverse.update(parent_fixture=parent,manufactured_shape_nodes=34,not_an_original_field_period=True,complete_semantic_export_owner_observation_bytes=204,pending_control_has_original_B1_before_surface_validation=True,pending_control_no_fabricated_harvest_reset=True,cross_process_private_heap_equality_claimed=False)
 return out,inverse
