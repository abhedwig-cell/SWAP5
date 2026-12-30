"""Optional previous-produced Jacobian NUMERICAL hint on an owned Shared copy.

Apply after immutable quasi_newton_patch, before transfer-cache/profile. A hint
never supplies a physical evaluator result, stock, provider or admission.
"""
from pathlib import Path
import argparse


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(('previous Jacobian anchor', old[:100], s.count(old)))
    return s.replace(old, new, 1)


def patch_shared(path):
    path = Path(path)
    if path.is_symlink() or path.is_junction() or path.stat().st_nlink != 1:
        raise ValueError('ordinary owned source copy required')
    if any((p / '.git').exists() for p in path.resolve().parents):
        raise ValueError('Git native source must not be patched')
    s = original = path.read_text()
    s = once(s, '  logical::operational_chord_newton=.false.\n', '''  logical::operational_chord_newton=.false.
  logical::operational_previous_jacobian=.false.
  logical::operational_jacobian_available=.false.
  real(real64)::operational_jacobian(5,5)=0
  integer::operational_jacobian_key(35)=0
''')
    s = once(s, '  logical::previous_seed_attempted=.false.,previous_seed_accepted=.false.\n', '''  logical::previous_seed_attempted=.false.,previous_seed_accepted=.false.
  ! Numerical hint only. Published exclusively after native produced admission.
  logical::operational_jacobian_available=.false.
  real(real64)::operational_jacobian(5,5)=0
  integer::operational_jacobian_key(35)=0
''')
    start = s.index(' subroutine trial_b2_shared_surface_from_previous(')
    end = s.index('\n end subroutine', start)
    block = s[start:end]
    block = once(block, '  real(real64)::seed(5)\n',
                 '  type(b2_surface_request_t)::hint_request\n  real(real64)::seed(5)\n')
    block = once(block, '  if(usable)then\n   call trial_b2_shared_surface(r,y,initial_guess=seed', '''  if(usable)then
   ! Clone CURRENT request; no previous physical context or flux is copied.
   hint_request=r;hint_request%operational_jacobian_available=.false.
   if(r%operational_previous_jacobian.and.previous_success%operational_jacobian_available)then
    if(all(ieee_is_finite(previous_success%operational_jacobian)))then
     hint_request%operational_jacobian=previous_success%operational_jacobian
     hint_request%operational_jacobian_key=previous_success%operational_jacobian_key
     hint_request%operational_jacobian_available=.true.
    endif
   endif
   call trial_b2_shared_surface(hint_request,y,initial_guess=seed''')
    s = s[:start] + block + s[end:]
    s = once(s, '  real(real64)::chord_jraw(5,5)\n', '''  real(real64)::chord_jraw(5,5),previous_jraw(5,5)
  integer::previous_jkey(35),previous_finalkey(35)
  logical::previous_pending,previous_jvalid,previous_finalvalid
''')
    s = once(s, '  chord_enabled=.false.;chord_jready=.false.;chord_have_base=.false.\n', '''  chord_enabled=.false.;chord_jready=.false.;chord_have_base=.false.
  previous_pending=.false.;previous_jvalid=.false.;previous_finalvalid=.false.
  previous_jraw=0;previous_jkey=0;previous_finalkey=0
''')
    s = once(s, '   .not.use_reference.and..not.use_frozen.and.topology==0.and..not.point_only\n', '''   .not.use_reference.and..not.use_frozen.and.topology==0.and..not.point_only
  previous_pending=chord_enabled.and.r%operational_previous_jacobian.and.r%operational_jacobian_available
''')
    s = once(s, '   chord_try=chord_enabled.and.chord_jready.and.chord_valid.and.all(chord_key==chord_jkey)\n', '''   ! The CURRENT native base and complete regime key have just been evaluated.
   ! Consume a previous-call hint once, even when it is invalid/mismatched.
   if(previous_pending)then
    previous_pending=.false.
    if(chord_valid.and.all(chord_key==r%operational_jacobian_key).and. &
     all(ieee_is_finite(r%operational_jacobian)))then
     ! OPERATIONAL_PREVIOUS_J_ACCEPT
     chord_jraw=r%operational_jacobian;chord_jkey=chord_key;chord_jready=.true.
     previous_jraw=chord_jraw;previous_jkey=chord_key;previous_jvalid=.true.
    else
     ! OPERATIONAL_PREVIOUS_J_REJECT
    endif
   endif
   chord_try=chord_enabled.and.chord_jready.and.chord_valid.and.all(chord_key==chord_jkey)
''')
    s = once(s, '     chord_jraw=a(:,1:5);chord_jkey=chord_key\n', '''     chord_jraw=a(:,1:5);chord_jkey=chord_key
     if(r%operational_previous_jacobian.and.all(ieee_is_finite(chord_jraw)))then
      previous_jraw=chord_jraw;previous_jkey=chord_key;previous_jvalid=.true.
     endif
''')
    s = once(s, '   if(base_probe%numerical_available.and.norm<1d-5)then\n', '''   previous_finalvalid=.false.;previous_finalkey=0
   if(chord_enabled.and.r%operational_previous_jacobian.and.norm<1d-5) &
    call operational_chord_key(r,base,base_probe,fixed,dry_branch,air_branch,topology,previous_finalkey,previous_finalvalid)
   if(base_probe%numerical_available.and.norm<1d-5)then
''')
    s = once(s, '    y=base;y%iterations=it;y%produced=.true.;y%solver_one_sided_columns=one_sided\n', '''    y=base;y%iterations=it;y%produced=.true.;y%solver_one_sided_columns=one_sided
    if(chord_enabled.and.r%operational_previous_jacobian.and.previous_jvalid.and.previous_finalvalid)then
     if(all(previous_finalkey==previous_jkey))then
      ! Only a numerical matrix/key, after ALL original native physical gates.
      y%operational_jacobian=previous_jraw;y%operational_jacobian_key=previous_jkey
      y%operational_jacobian_available=.true.
     endif
    endif
''')
    # Keep the fresh FULL replacement and agreement authority exactly intact.
    certificate = '''    call evaluate(r,x,full_phase_check,root_environment,topology,dry_branch,air_branch,transfer_geometry)
    if(.not.full_matches_numerical(r,full_phase_check,base,base_probe))then
     y=b2_surface_result_t();y%status=B2_ENERGY_SOLVE;call failed(31);return
    endif
    base=full_phase_check;base_probe=operational_surface_probe_t()
    norm=maxval(abs(base%residual))
'''
    if original.count(certificate) != 1 or s.count(certificate) != 1:
        raise ValueError('fresh FULL certificate changed/unknown')
    path.write_text(s, newline='\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('owned_shared_copy', type=Path)
    patch_shared(p.parse_args().owned_shared_copy)
