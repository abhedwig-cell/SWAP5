"""Remove an exact depleted-endpoint material-chart gauge by native retry.

Owned operational Shared copies only, after probe/chord/phase hooks. No failed
receipt is admitted. A singular ZERO ground column triggers a FULL current
point observation; only exact zero condensed endpoint at T=0 may seed the
ordinary temperature chart. That chart cannot re-enter this retry.
"""
from pathlib import Path


def once(s,old,new):
    if s.count(old)!=1:raise ValueError(('endpoint chart anchor',old[:100],s.count(old)))
    return s.replace(old,new,1)


def patch_shared(path):
    path=Path(path)
    if path.is_symlink() or path.is_junction() or path.stat().st_nlink!=1:raise ValueError('owned ordinary copy required')
    if any((p/'.git').exists() for p in path.resolve().parents):raise ValueError('Git native source must not be patched')
    s=path.read_text()
    if 'operational_material_coordinate_hint=.false.' not in s:raise ValueError('material hint API required')
    s=once(s,'  integer::regime_reason\n','  integer::regime_reason\n  logical::ground_column_zero\n')
    s=once(s,'   a(:,6)=-base%residual\n','   ground_column_zero=all(a(:,3)==0)\n   a(:,6)=-base%residual\n')
    s=once(s,'     y%status=B2_ENERGY_SOLVE;call failed(3);return\n',
        '''     if(ground_column_zero)then
      call retry_depleted_ground_temperature_chart(r,x,dry_branch,air_branch,retry,diagnostics_unit)
      if(retry%produced)then
       y=retry;y%solver_attempt=13;return
      endif
     endif
     y%status=B2_ENERGY_SOLVE;call failed(3);return
''')
    helper=HELPER.replace('  ! OPTIONAL_CLEAR_JACOBIAN\n',
        '  request%operational_jacobian_available=.false.\n' if 'operational_previous_jacobian=.false.' in s else '')
    end=s.index('\nend module\n',s.index('module mod_b2_shared_surface_energy\n'))
    s=s[:end]+'\n'+helper+s[end:]
    path.write_text(s,newline='\n')


HELPER=''' subroutine retry_depleted_ground_temperature_chart(r,coordinate,dry_branch,air_branch,y,unit)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::coordinate(5)
  integer,intent(in)::dry_branch,air_branch
  type(b2_surface_result_t),intent(out)::y
  integer,optional,intent(in)::unit
  type(b2_surface_request_t)::request
  type(b2_surface_result_t)::point
  real(real64)::seed(5)
  y=b2_surface_result_t()
  if(.not.allocated(r%operational_ground_context))return
  if(operational_ground_mode(r%operational_ground_context)/=2)return
  if(allocated(r%operational_wet_context))then
   if(operational_wet_mode(r%operational_wet_context)==0)return
  endif
  request=r;request%operational_constitutive_probes=.false.
  request%operational_material_coordinate_hint=.true.
  ! Full native material/port observation only, never a produced-state repair.
  call trial_b2_shared_surface(request,point,initial_guess=coordinate, &
   dry_condensation_branch=dry_branch,air_condensation_branch=air_branch, &
   reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
   opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,operational_point_certificate=.true.)
  if(.not.point%operational_ground%available)return
  if(.not.point%operational_ground%phase%produced.or..not.point%operational_ground%phase%ledger%admissible)return
  if(point%temperature(3)/=0)return
  if(.not.allocated(point%operational_ground%phase%caloric%m1))return
  if(any(point%operational_ground%phase%caloric%m1/=0))return
  request=r;request%operational_material_coordinate_hint=.true.
  ! OPTIONAL_CLEAR_JACOBIAN
  call select_operational_ground_mode(request%operational_ground_context,1)
  seed=coordinate;seed(3)=point%temperature(3)
  call trial_b2_shared_surface(request,y,initial_guess=seed, &
   dry_condensation_branch=dry_branch,air_condensation_branch=air_branch, &
   reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
   opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,diagnostics_unit=unit)
  write(6,*)'OPERATIONAL_DEPLETED_GROUND_TEMPERATURE_RETRY',y%produced,y%status,y%solver_reason,y%temperature
 end subroutine
'''
