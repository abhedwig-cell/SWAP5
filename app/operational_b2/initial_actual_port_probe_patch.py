"""Optional ONE fresh CURRENT point before an unproductive actual-port search.

Frozen copies only. A typed mismatch skips search, never admits physical output.
Apply after actual_vapor_binding/material-hint, before memo/profile.
"""
from pathlib import Path


def owned(path):
 p=Path(path)
 if p.is_symlink() or p.is_junction() or p.stat().st_nlink!=1:raise ValueError('ordinary owned source copy required')
 if any((a/'.git').exists() for a in p.resolve().parents):raise ValueError('Git native source must not be patched')
 return p


def once(s,a,b):
 if s.count(a)!=1:raise ValueError(('initial actual port anchor',a[:100],s.count(a)))
 return s.replace(a,b,1)


def patch_callback(path):
 p=owned(path);s=p.read_text()
 a=' type,public::operational_ground_receipt_t\n'
 s=once(s,a,a+'  logical::observed_vapor_mismatch=.false.\n')
 a='''   if(abs(es-context%observed_vapor_mm(1))>PE_MASS_LIMIT.or. &
    abs(ep-context%observed_vapor_mm(2))>PE_MASS_LIMIT)return
'''
 s=once(s,a,'''   if(abs(es-context%observed_vapor_mm(1))>PE_MASS_LIMIT.or. &
    abs(ep-context%observed_vapor_mm(2))>PE_MASS_LIMIT)then
    out%observed_vapor_mismatch=.true.;return
   endif
''')
 p.write_text(s,newline='\n')


def patch_shared(path):
 p=owned(path);s=p.read_text()
 s=once(s,' type,public::b2_surface_request_t\n',TYPE+' type,public::b2_surface_request_t\n  logical::operational_initial_actual_port_probe=.false.\n')
 s=once(s,' public::trial_b2_shared_surface_from_previous',
          ' public::inspect_operational_initial_actual_port\n public::trial_b2_shared_surface_from_previous')
 a=s.index(' subroutine trial_operational_material_from_previous(')
 b=s.index('\n end subroutine',a)
 block=s[a:b]
 first=block.index('  usable=previous%produced.and.previous%status==B2_ENERGY_OK\n')
 last=block.index('  if(.not.usable)then\n',first)
 packing=block[first:last]
 block=block[:first]+'  call prepare_initial_current_material_seed(r,previous,request,seed,dry_branch,air_branch,usable)\n'+block[last:]
 helper=''' subroutine prepare_initial_current_material_seed(r,previous,request,seed,dry_branch,air_branch,usable)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(in)::previous
  type(b2_surface_request_t),intent(out)::request
  real(real64),intent(out)::seed(5)
  integer,intent(out)::dry_branch,air_branch
  logical,intent(out)::usable
'''+packing+''' end subroutine
'''
 s=s[:a]+block+s[b:]
 e=s.index('\nend module\n',s.index('module mod_b2_shared_surface_energy\n'))
 s=s[:e]+'\n'+helper+INSPECT+s[e:]
 p.write_text(s,newline='\n')


def patch_ground(path):
 p=owned(path);s=p.read_text()
 a=s.index(' subroutine trial_operational_ground_one_newton(')
 b=s.index('\n end subroutine',a)
 part=s[a:b]
 part=once(part,'  type(b2_surface_request_t)::request,scalar_request\n',
           '  type(b2_surface_request_t)::request,scalar_request\n  type(operational_actual_port_inspection_t)::port_inspection\n')
 anchor='  if(present(previous_surface))then\n   ! Caller-owned numerical coordinates only. The public helper rebuilds all\n'
 part=once(part,anchor,'''  if(r%operational_initial_actual_port_probe.and.present(previous_surface))then
   call inspect_operational_initial_actual_port(request,previous_surface,port_inspection)
   if(port_inspection%mismatch)then
    ! NO physical result/phase/carry is selected. Boundary alone forms NEXT.
    info%status=B2_ENERGY_INPUT
    write(*,*)'OPERATIONAL_CURRENT_INITIAL_PORT_MISMATCH_NEXT', &
     port_inspection%requested_mm,port_inspection%observed_mm
    return
   endif
  endif
'''+anchor)
 s=s[:a]+part+s[b:];p.write_text(s,newline='\n')


def patch_boundary(path):
 p=owned(path);s=p.read_text()
 a='  current=r\n'
 s=once(s,a,a+'''  current%operational_initial_actual_port_probe=.false.
  if(actual_context.and.operational_actual_ports_ready.and.present(previous_surface))then
   if(operational_actual_ports%observed.and.operational_actual_ports%native_water_admitted.and. &
    operational_actual_ports%seconds==r%seconds)current%operational_initial_actual_port_probe=.true.
  endif
''')
 p.write_text(s,newline='\n')


TYPE=''' ! Work-policy observation only. No produced/phase/ledger/state members.
 type,public::operational_actual_port_inspection_t
  logical::attempted=.false.,mismatch=.false.
  real(real64)::requested_mm(2)=0,observed_mm(2)=0
 end type
'''
INSPECT=''' subroutine inspect_operational_initial_actual_port(r,previous,inspection)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(in)::previous
  type(operational_actual_port_inspection_t),intent(out)::inspection
  type(b2_surface_request_t)::current
  type(b2_surface_result_t)::point
  real(real64)::seed(5)
  integer::dry_branch,air_branch
  logical::usable
  inspection=operational_actual_port_inspection_t()
  if(.not.r%operational_initial_actual_port_probe.or..not.r%operational_actual_ground_ports)return
  if(.not.allocated(r%operational_observed_vapor_mm))return
  if(size(r%operational_observed_vapor_mm)/=2)return
  if(.not.allocated(r%operational_ground_context))return
  call prepare_initial_current_material_seed(r,previous,current,seed,dry_branch,air_branch,usable)
  if(.not.usable)return
  current%operational_constitutive_probes=.false.
  current%operational_initial_actual_port_probe=.false.
  current%operational_jacobian_available=.false.
  inspection%attempted=.true.
  ! One fresh FULL native attempt on CURRENT contexts. Its failure is not
  ! evidence of rootlessness, nor a physical candidate for publication.
  call trial_b2_shared_surface(current,point,initial_guess=seed, &
   dry_condensation_branch=dry_branch,air_condensation_branch=air_branch, &
   reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
   opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,operational_point_certificate=.true.)
  if(.not.point%operational_ground%observed_vapor_mismatch)return
  inspection%mismatch=.true.
  inspection%requested_mm=[point%operational_ground%requested_soil_vapor_mm, &
   point%operational_ground%requested_surface_liquid_vapor_mm]
  inspection%observed_mm=r%operational_observed_vapor_mm
 end subroutine
'''
