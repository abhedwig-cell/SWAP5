"""Reachable accepted-prefix private-state audit, not an original-project period."""
import hashlib
from tests.nomacro_energy24.render_rollback import render as old_render
from app.soil_energy24.render_original import transform
H=lambda b:hashlib.sha256(b).hexdigest()
def render():
 source,parent=old_render();pairs=[
 ('use iso_c_binding,only:c_int','use iso_c_binding,only:c_int,c_ptr,c_size_t,c_loc,c_char',1),
 (' integer::save_qtop,save_tetop_pos,save_tebot_pos',' integer::save_qtop,save_tetop_pos,save_tebot_pos\n integer(c_size_t)::private_size\n character(kind=c_char),allocatable,target::private_first(:),private_now(:)',1),
 ('\n interface\n', '''
 interface
  function cache_size(n)bind(C,name='b1_cache_size')result(bytes)
   import c_size_t
   integer(c_size_t),value::n
   integer(c_size_t)::bytes
  end function
  subroutine cache_read(n,p,bytes)bind(C,name='b1_cache_read')
   import c_size_t,c_ptr
   integer(c_size_t),value::n,bytes
   type(c_ptr),value::p
  end subroutine
  subroutine cache_write(n,p,bytes)bind(C,name='b1_cache_write')
   import c_size_t,c_ptr
   integer(c_size_t),value::n,bytes
   type(c_ptr),value::p
  end subroutine
  subroutine cache_poison(n,kind)bind(C,name='b1_cache_poison')
   import c_size_t,c_int
   integer(c_size_t),value::n
   integer(c_int),value::kind
  end subroutine
''',1),
 ("  if(status/=E14_OK)error stop 'checked setup refused'", """  if(status/=E14_OK)error stop 'checked setup refused'
 ! A real preceding accepted step creates the private cache that actually
 ! exists before the next attempted step. No synthetic stale state is assumed.
 call witness();task=2
 call energy24_try_temperature(task,status)
 if(status/=E14_OK)error stop 'previous accepted prefix refused'
 if(trim(mode)/='baseline')then
  private_size=cache_size(int(size(tsoil),c_size_t))
  allocate(private_first(private_size),private_now(private_size))
  open(newunit=u,file='PRIVATE_LAYOUT.txt',status='new')
  write(u,*)size(tsoil),private_size,numnod;close(u)
  call cache_read(int(size(tsoil),c_size_t),c_loc(private_first),private_size)
  call private_file('PREVIOUS_ACCEPTED_PRIVATE.bin')
 endif
 t1900=t1900+dt;thetm1=theta
 do i=1,numnod
  theta(i)=thetm1(i)+dt*(-q(i)+q(i+1)-qrot(i))/dz(i)
 enddo
 save_theta=theta
""",1),
 ("  call energy24_try_temperature(task,status)\n  if(status/=E14_OK)error stop 'checked valid direct control refused'", """  if(trim(mode)=='finite-poison')call cache_poison(int(size(tsoil),c_size_t),1_c_int)
  if(trim(mode)=='nan-poison')call cache_poison(int(size(tsoil),c_size_t),2_c_int)
  if(trim(mode)/='baseline')call private_file('WORKSPACE_BEFORE_VALID_NEXT.bin')
  call energy24_try_temperature(task,status)
  if(status/=E14_OK)error stop 'checked valid direct control refused'
  if(trim(mode)/='baseline')call private_file('DIRECT_ACCEPTED_PRIVATE.bin')""",1),
 (" call pending_file('CANOPY_REFUSAL_BEFORE.bin')", " call restore_private()\n call private_file('PRIVATE_REFUSAL_BEFORE.bin')\n call pending_file('CANOPY_REFUSAL_BEFORE.bin')",1),
 (" call restore()\n if(physical_bytes()/=before)"," call restore()\n call restore_private()\n if(physical_bytes()/=before)",1),
 (" call pending_file('CANOPY_REFUSAL_AFTER.bin')"," call pending_file('CANOPY_REFUSAL_AFTER.bin')\n call private_file('PRIVATE_REFUSAL_AFTER.bin')",1),
 (" call heat_file('RETRY_CANOPY_HEAT.bin',.false.)"," call heat_file('RETRY_CANOPY_HEAT.bin',.false.)\n call private_file('RETRY_ACCEPTED_PRIVATE.bin')",1),
 ("  if(.not.exists)then\n   open(newunit=unit,file='energy24-inventory.txt',status='new')", "  if(.not.exists)then\n   open(newunit=unit,file='energy24-inventory.txt',status='new')\n  else\n   open(newunit=unit,file='energy24-inventory.txt',status='old',position='append')\n  endif\n  block",1),
 ('   close(unit)\n  endif\n end subroutine\n subroutine pending_file','   close(unit)\n  end block\n end subroutine\n subroutine pending_file',1),
 ('contains\n', '''contains
 subroutine private_file(name)
  character(*),intent(in)::name
  integer::unit
  if(trim(mode)=='baseline')return
  call cache_read(int(size(tsoil),c_size_t),c_loc(private_now),private_size)
  open(newunit=unit,file=name,status='new',access='stream',form='unformatted')
  write(unit)private_now;close(unit)
 end subroutine
 subroutine restore_private()
  if(trim(mode)=='baseline')return
  call cache_write(int(size(tsoil),c_size_t),c_loc(private_first),private_size)
 end subroutine
''',1)]
 body,identity=transform(source,pairs,'New reachable two-step private-workspace observer and poison controls; original B1 and admitted energy bodies remain unmodified');identity['parent_fixture']=parent
 return body,identity
if __name__=='__main__':print(render()[1]['generated_sha256'])
