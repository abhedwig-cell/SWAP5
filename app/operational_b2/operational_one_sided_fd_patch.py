"""Opt-in FULL-native one-sided operational FD after an opposite-side refusal.

Owned frozen copies only. Never admits the refused side or a numerical packet.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError(('one-sided FD anchor',a[:100],s.count(a)))
 return s.replace(a,b,1)
def owned(path):
 p=Path(path)
 if p.is_symlink() or p.is_junction() or p.stat().st_nlink!=1:raise ValueError('ordinary frozen copy required')
 if any((a/'.git').exists() for a in p.resolve().parents):raise ValueError('Git native source cannot be patched')
 return p

def patch_shared(path):
 p=owned(path);s=p.read_text()
 s=once(s,' type,public::b2_surface_request_t\n',' type,public::b2_surface_request_t\n  logical::operational_one_sided_fd=.false.\n')
 a='    if(.not.plus_same.and..not.minus_same)then\n     y%status=B2_ENERGY_SOLVE;call failed(2);return\n'
 b="""    ! Both-valid centered arithmetic remains the original literal route.
    if(r%operational_one_sided_fd.and..not.use_reference.and.topology==0.and. &
     r%dew_model==1.and.dry_branch==1.and.air_branch==1.and..not.plus_same.and..not.minus_same)then
     if(plus%status==B2_ENERGY_OK.and.minus%status/=B2_ENERGY_OK)then
      plus_same=operational_full_fd_same_graph(r,base,base_probe,plus,plus_probe)
     elseif(minus%status==B2_ENERGY_OK.and.plus%status/=B2_ENERGY_OK)then
      minus_same=operational_full_fd_same_graph(r,base,base_probe,minus,minus_probe)
     endif
     if(plus_same.or.minus_same)write(6,*)'OPERATIONAL_FULL_ONE_SIDED_FD',it,j,plus_same,minus_same
    endif
"""+a
 s=once(s,a,b)
 at=s.index('\nend module\n',s.index('module mod_b2_shared_surface_energy\n'));s=s[:at]+'\n'+HELPER+s[at:]
 p.write_text(s,newline='\n')

def patch_boundary(path):
 p=owned(path);s=p.read_text();s=once(s,'  current=r\n','  current=r\n  current%operational_one_sided_fd=.true.\n');p.write_text(s,newline='\n')

HELPER=""" logical function operational_full_fd_same_graph(r,base,base_probe,side,side_probe)result(ok)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(in)::base,side
  type(operational_surface_probe_t),intent(in)::base_probe,side_probe
  ok=.false.
  if(.not.r%operational_one_sided_fd)return
  ! An internal FULL constitutive point is not a produced surface solution.
  ! Require both FULL native material receipts; numerical-only packets refuse.
  if(base_probe%numerical_available.or.side_probe%numerical_available)return
  if(base%status/=B2_ENERGY_OK.or.side%status/=B2_ENERGY_OK)return
  if(.not.allocated(r%operational_wet_context).or..not.allocated(r%operational_ground_context))return
  if(.not.base%operational_wet%available.or..not.side%operational_wet%available)return
  if(.not.base%operational_ground%available.or..not.side%operational_ground%available)return
  if(.not.base%operational_wet%canopy%phase%produced.or..not.side%operational_wet%canopy%phase%produced)return
  if(.not.base%operational_ground%phase%produced.or..not.side%operational_ground%phase%produced)return
  if(.not.base%operational_wet%canopy%phase%ledger%admissible.or. &
   .not.side%operational_wet%canopy%phase%ledger%admissible)return
  if(.not.base%operational_ground%phase%ledger%admissible.or..not.side%operational_ground%phase%ledger%admissible)return
  if(base%operational_wet%coordinate_mode/=side%operational_wet%coordinate_mode.or. &
   base%operational_wet%coordinate_mode/=operational_wet_mode(r%operational_wet_context))return
  if(base%operational_ground%coordinate_mode/=side%operational_ground%coordinate_mode.or. &
   base%operational_ground%coordinate_mode/=operational_ground_mode(r%operational_ground_context))return
  if(wet_solver_class(base,base_probe)/=wet_solver_class(side,side_probe))return
  if(ground_solver_class(base,base_probe)/=ground_solver_class(side,side_probe))return
  if(base%dry_phase_class/=side%dry_phase_class.or.base%air_phase_class/=side%air_phase_class)return
  if((base%dew_mm>0).neqv.(side%dew_mm>0))return
  if(base%operational_wet%empty_gauge.neqv.side%operational_wet%empty_gauge)return
  if(base%operational_ground%empty_gauge.neqv.side%operational_ground%empty_gauge)return
  if(base%operational_ground%bare_soil.neqv.side%operational_ground%bare_soil)return
  if(base%operational_ground%canonical_vapor_heat.neqv.side%operational_ground%canonical_vapor_heat)return
  if(any(.not.ieee_is_finite([base%mean_wet_fraction,side%mean_wet_fraction])))return
  if(min(base%mean_wet_fraction,side%mean_wet_fraction)<0.or.max(base%mean_wet_fraction,side%mean_wet_fraction)>1)return
  if((base%mean_wet_fraction==0).neqv.(side%mean_wet_fraction==0))return
  if((base%mean_wet_fraction==1).neqv.(side%mean_wet_fraction==1))return
  if((base%potential_transpiration_mm>0).neqv.(side%potential_transpiration_mm>0))return
  if((base%transpiration_mm>0).neqv.(side%transpiration_mm>0))return
  ok=.true.
 end function
"""
