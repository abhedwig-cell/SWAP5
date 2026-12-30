"""Bounded one-step chord Newton on an OWNED already-probed Shared copy.

Apply root/wet/ground/retries/shared_probe first, this generator next, profile
last. No physical evaluator/owner/final certificate is replaced. Default OFF.
"""
from pathlib import Path
import argparse

def once(s,old,new):
    if s.count(old)!=1:raise ValueError(('chord anchor',old[:100],s.count(old)))
    return s.replace(old,new,1)

def patch_shared(path):
    path=Path(path)
    if path.is_symlink() or path.is_junction() or path.stat().st_nlink!=1:raise ValueError('ordinary owned source copy required')
    if any((p/'.git').exists() for p in path.resolve().parents):raise ValueError('Git native source must not be patched')
    s=path.read_text();original=s
    s=once(s,'  logical::operational_constitutive_probes=.false.\n',
        '  logical::operational_constitutive_probes=.false.\n  logical::operational_chord_newton=.false.\n')
    start=s.index(' recursive subroutine trial_b2_shared_surface(')
    end=s.index('\n end subroutine',start)+len('\n end subroutine');trial=s[start:end]
    trial=once(trial,'  integer::regime_reason\n',DECLARATIONS+'  integer::regime_reason\n')
    trial=once(trial,'  y=b2_surface_result_t()\n','  y=b2_surface_result_t()\n'+INITIALIZE)
    trial=once(trial,'  call project_fixed(x)\n  do it=1,60\n',
        '  call project_fixed(x)\n'+ENABLE+'  do it=1,60\n')
    call='   call evaluate_solver(r,x,base,base_probe,root_environment,topology,dry_branch,air_branch,transfer_geometry)\n'
    trial=once(trial,call,'''   if(chord_have_base)then
    ! OPERATIONAL_CHORD_BASE_REUSE
    base=candidate;base_probe=candidate_probe;chord_have_base=.false.
   else
'''+call+'''   endif
''')
    fd_start=trial.index('   do j=1,5\n    ! A prescribed phase temperature')
    fd_end=trial.index('   a(:,6)=-base%residual\n',fd_start)
    fd=trial[fd_start:fd_end]
    trial=trial[:fd_start]+BEFORE_FD+fd+AFTER_FD+trial[fd_end:]
    pivot='    if(abs(pivot)<1d-12)then\n'
    trial=once(trial,pivot,pivot+'''     if(chord_try)then
      ! OPERATIONAL_CHORD_REFRESH
      chord_try=.false.;chord_jready=.false.;cycle operational_chord_linear
     endif
''')
    trial=once(trial,'   scale=1\n   do back=1,20\n','   scale=1;chord_line_ok=.false.\n   do back=1,20\n')
    trial=once(trial,'      if(maxval(abs(candidate%residual))<norm)exit\n',
        '''      if(maxval(abs(candidate%residual))<norm)then
       chord_line_ok=.true.;exit
      endif
''')
    trial=once(trial,'    scale=scale/2\n   enddo\n   if(back>20)then\n',
        '''    ! A lagged matrix gets ONE alpha=1 merit probe, never 20 extra trials.
    if(chord_try)exit
    scale=scale/2
   enddo
   if(chord_try.and..not.chord_line_ok)then
    ! OPERATIONAL_CHORD_REFRESH
    chord_try=.false.;chord_jready=.false.;cycle operational_chord_linear
   endif
   if(back>20)then
''')
    trial=once(trial,'   x=xp\n  enddo\n',AFTER_LINE+'   x=xp\n  enddo\n')
    s=s[:start]+trial+s[end:]
    s=once(s,' logical function full_matches_numerical(',KEY_HELPER+' logical function full_matches_numerical(')
    # Full fresh certificate and its exact comparisons are scientific authority.
    certificate='''   if(base_probe%numerical_available.and.norm<1d-5)then
    call evaluate(r,x,full_phase_check,root_environment,topology,dry_branch,air_branch,transfer_geometry)
    if(.not.full_matches_numerical(r,full_phase_check,base,base_probe))then
     y=b2_surface_result_t();y%status=B2_ENERGY_SOLVE;call failed(31);return
    endif
    base=full_phase_check;base_probe=operational_surface_probe_t()
    norm=maxval(abs(base%residual))
   endif
'''
    if original.count(certificate)!=1 or s.count(certificate)!=1:raise ValueError('fresh FULL certificate changed/unknown')
    path.write_text(s,newline='\n')

DECLARATIONS='''  real(real64)::chord_jraw(5,5)
  integer::chord_key(35),chord_jkey(35),chord_nextkey(35)
  logical::chord_enabled,chord_jready,chord_have_base,chord_valid,chord_nextvalid,chord_try,chord_line_ok
'''
INITIALIZE='''  chord_enabled=.false.;chord_jready=.false.;chord_have_base=.false.
  chord_jraw=0;chord_key=0;chord_jkey=0;chord_nextkey=0
'''
ENABLE='''  chord_enabled=r%operational_chord_newton.and.r%operational_constitutive_probes.and. &
   allocated(r%operational_ground_context).and.allocated(r%operational_wet_context).and. &
   .not.use_reference.and..not.use_frozen.and.topology==0.and..not.point_only
'''
BEFORE_FD='''   chord_valid=.false.;chord_key=0
   if(chord_enabled)call operational_chord_key(r,base,base_probe,fixed,dry_branch,air_branch,topology,chord_key,chord_valid)
   chord_try=chord_enabled.and.chord_jready.and.chord_valid.and.all(chord_key==chord_jkey)
   operational_chord_linear: do
   if(chord_try)then
    ! OPERATIONAL_CHORD_J_REUSE
    a(:,1:5)=chord_jraw
   else
    ! OPERATIONAL_CHORD_FD_BUILD
'''
AFTER_FD='''    chord_jready=chord_enabled.and.chord_valid
    if(chord_jready)then
     chord_jraw=a(:,1:5);chord_jkey=chord_key
    endif
   endif
'''
AFTER_LINE='''   exit operational_chord_linear
   enddo operational_chord_linear
   if(chord_enabled)then
    chord_have_base=candidate_probe%numerical_available.and.candidate%status==B2_ENERGY_OK
    chord_nextvalid=.false.;chord_nextkey=0
    if(chord_have_base)call operational_chord_key(r,candidate,candidate_probe,fixed,dry_branch,air_branch,topology, &
     chord_nextkey,chord_nextvalid)
    ! Exactly ONE lagged step; regime crossing only forces a future fresh FD,
    ! it never refuses an original true-merit-decreasing candidate.
    chord_jready=chord_jready.and..not.chord_try.and.chord_nextvalid.and.all(chord_nextkey==chord_jkey)
   endif
'''
KEY_HELPER=''' subroutine operational_chord_key(r,view,probe,fixed,dry_branch,air_branch,topology,key,valid)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(in)::view
  type(operational_surface_probe_t),intent(in)::probe
  logical,intent(in)::fixed(5)
  integer,intent(in)::dry_branch,air_branch,topology
  integer,intent(out)::key(35)
  logical,intent(out)::valid
  real(real64)::v(13)
  key=0;valid=.false.
  if(.not.probe%numerical_available.or.view%status/=B2_ENERGY_OK)return
  if(.not.probe%wet%numerical_available.or..not.probe%ground%numerical_available)return
  v=[view%mean_wet_fraction,view%canopy_potential_vapor_mm,view%dry_potential_vapor_mm, &
   view%ground_potential_vapor_mm,view%condensate_air_mm,view%storage_end_mm, &
   view%potential_transpiration_mm,view%transpiration_mm,view%temperature,view%dew_mm]
  if(.not.all(ieee_is_finite(v)))return
  if(view%mean_wet_fraction<0.or.view%mean_wet_fraction>1)return
  key(1:3)=[dry_branch,air_branch,topology];key(4:8)=merge(1,0,fixed)
  key(9:14)=[wet_solver_class(view,probe),ground_solver_class(view,probe),view%dry_phase_class,view%air_phase_class, &
   merge(1,0,wet_solver_empty(view,probe)),merge(1,0,ground_solver_bare(view,probe))]
  key(15)=0
  if(view%mean_wet_fraction>0)key(15)=1
  if(view%mean_wet_fraction==1)key(15)=2
  key(16:19)=[chord_sign(view%canopy_potential_vapor_mm),chord_sign(view%dry_potential_vapor_mm), &
   chord_sign(view%ground_potential_vapor_mm),chord_sign(view%condensate_air_mm)]
  key(20)=merge(1,0,view%storage_end_mm>0)
  key(21)=merge(1,0,r%canopy_capacity_mm>0.and.view%storage_end_mm>=r%canopy_capacity_mm)
  key(22:24)=[merge(1,0,view%potential_transpiration_mm>0),merge(1,0,view%transpiration_mm>0), &
   merge(1,0,view%transpiration_mm<view%potential_transpiration_mm)]
  key(25)=merge(1,0,probe%ground%potential_vapor_mm>0.and.probe%ground%vapor_mm<probe%ground%potential_vapor_mm)
  key(26)=merge(1,0,probe%ground%phase%empty_endpoint)
  key(27:29)=[merge(1,0,probe%wet%canopy%liquid_throughfall>0),merge(1,0,probe%wet%canopy%ice_throughfall>0), &
   merge(1,0,probe%ground%drain_mm>0)]
  key(30:33)=[chord_sign(view%temperature(1)),chord_sign(view%temperature(2)), &
   chord_sign(view%temperature(3)),chord_sign(view%temperature(4))]
  key(34:35)=[merge(1,0,view%dew_mm>0),merge(1,0,probe%wet%canopy%allocation%overflow_mm>0)]
  valid=.true.
 end subroutine
 integer function chord_sign(value)result(k)
  real(real64),intent(in)::value
  k=0
  if(value>0)k=1
  if(value<0)k=-1
 end function
'''

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('owned_shared_copy',type=Path);a=p.parse_args();patch_shared(a.owned_shared_copy)
