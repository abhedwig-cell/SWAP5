"""Checked real-B1 fixture extension: owned finite heat survives refusal exactly."""
from tests.nomacro_energy22.rollback import driver as previous_driver
from app.soil_energy24.render_original import transform
def render():
 original,parent=previous_driver();s=original;source=s.encode();pairs=[]
 for old,new in [('energy22','energy24'),('surface22','surface24')]:pairs.append((old,new,s.count(old)))
 pairs.extend([
 (' use plant_interface,only:icrop,croptype,sw_inter',' use plant_interface,only:icrop,croptype,sw_inter,sicact,siccap,crsflx_in,crsflx_out,siccaploss',1),
 (' implicit none',' use mod_canopy_state24,only:observe_inventory24,inventory24,checkpoint_state24\n implicit none',1),
 ('sw_inter=1;aintcdt=.0001d0;aintc=.0001d0','sw_inter=3;aintcdt=.0001d0;aintc=0d0',1),
 (' qrot(1:3)=[.01d0,.02d0,.01d0];qrosum=sum(qrot(1:3))\n initial_reva',' sicact=.002d0;siccap=.01d0;crsflx_in=aintcdt;crsflx_out=aintcdt;siccaploss=0d0\n qrot(1:3)=[.01d0,.02d0,.01d0];qrosum=sum(qrot(1:3))\n initial_reva',1),
 (' before=physical_bytes();inputs=input_bytes();task=2'," call heat_file('INITIAL_CANOPY_HEAT.bin',.false.)\n call witness()\n before=physical_bytes();inputs=input_bytes();task=2",1),
 (" control=physical_bytes();call write_bytes('DIRECT_CONTROL_STATE.bin',control)"," control=physical_bytes();call write_bytes('DIRECT_CONTROL_STATE.bin',control)\n call heat_file('DIRECT_CANOPY_HEAT.bin',.false.)",1),
 (" if(index(trim(label),'refuse-')/=1)stop\n call restore()"," if(index(trim(label),'refuse-')/=1)stop\n call restore()\n call heat_file('INITIAL_CANOPY_HEAT.bin',.true.)\n call witness()",1),
 ("case('refuse-interception-ownership');aintc=.01d0","case('refuse-interception-ownership');crsflx_out=.01d0",1),
 ("case('refuse-rutter');sw_inter=3","case('refuse-rutter');sw_inter=2",1),
 (' before=physical_bytes();inputs=input_bytes()\n call write_bytes'," call pending_file('CANOPY_REFUSAL_BEFORE.bin')\n before=physical_bytes();inputs=input_bytes()\n call write_bytes",1),
 (' call energy24_try_temperature(task,status)\n select case'," call energy24_try_temperature(task,status)\n call pending_file('CANOPY_REFUSAL_AFTER.bin')\n select case",1),
 ('status/=2201','status/=2401',1),('status/=2202','status/=2402',1),
 ('aintc=.0001d0;sw_inter=1','aintc=0d0;sw_inter=3;crsflx_out=aintcdt',1),
 ("call write_bytes('RETRY_STATE.bin',physical_bytes())","call write_bytes('RETRY_STATE.bin',physical_bytes())\n call heat_file('RETRY_CANOPY_HEAT.bin',.false.)",1),
 ('real_bytes([qrosum,aintcdt,aintc,','real_bytes([sicact,siccap,crsflx_in,crsflx_out,siccaploss,qrosum,aintcdt,aintc,',1),
 ('contains\n', '''contains
 subroutine heat_file(name,reading)
  character(*),intent(in)::name
  logical,intent(in)::reading
  integer::unit,st
  if(reading)then
   open(newunit=unit,file=name,status='old',access='stream',form='unformatted',action='read')
  else
   open(newunit=unit,file=name,status='new',access='stream',form='unformatted',action='write')
  endif
  call checkpoint_state24(unit,reading,st);close(unit)
  if(st/=0)error stop 'CANOPY_HEAT_NATIVE_FAILED'
 end subroutine
 subroutine witness()
  integer::st,unit
  logical::exists
  call observe_inventory24(t1900,dt,sicact,sicact,crsflx_in,crsflx_out,siccaploss,siccap,st)
  if(st/=0)error stop 'CONTROLLED_INVENTORY_WITNESS_FAILED'
  inquire(file='energy24-inventory.txt',exist=exists)
  if(.not.exists)then
   open(newunit=unit,file='energy24-inventory.txt',status='new')
   write(unit,'(a,8(1x,es26.17e3),1x,i0)')'INVENTORY24', &
    t1900,dt,sicact,sicact,crsflx_in,crsflx_out,siccaploss,siccap,0
   close(unit)
  endif
 end subroutine
 subroutine pending_file(name)
  character(*),intent(in)::name
  real(real64)::a,b,t,inflow,vapor
  integer::seq,st,unit
  call inventory24(t1900,dt,sicact,a,b,t,inflow,vapor,seq,st)
  if(st/=0)error stop 'PENDING_STATE_UNAVAILABLE'
  open(newunit=unit,file=name,status='new',access='stream',form='unformatted')
  write(unit)a,b,t,inflow,vapor,seq;close(unit)
 end subroutine
''',1)])
 body,identity=transform(source,pairs,'Manufactured real original B1 transaction with actual finite-heat bridge, observed neutral stock, complete thermal/input preservation, unchanged pending inventory and exact accepted heat retry; not an original Rutter model period');identity['parent_fixture']=parent
 return body,identity
if __name__=='__main__':
 print(render()[1]['generated_sha256'])
