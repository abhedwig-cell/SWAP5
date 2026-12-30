"""Extend CURRENT clear-air numerical seeding to cold operational material.

Apply after air_branch_retry_patch, before Shared probes. Physical candidates,
phase operators, admission and the existing warm search are unchanged.
"""
from pathlib import Path
import argparse


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(('cold CLEAR anchor', old[:100], text.count(old)))
    return text.replace(old, new, 1)


def patch_shared(path):
    path = Path(path)
    if path.is_symlink() or path.is_junction() or path.stat().st_nlink != 1:
        raise ValueError('ordinary owned source copy required')
    if any((p / '.git').exists() for p in path.resolve().parents):
        raise ValueError('Git native source must not be patched')
    text = path.read_text()
    text = once(text, '  logical::clear_seed_ready\n', '''  logical::clear_seed_ready
  real(real64)::cold_seed_h,cold_seed_vh
  integer::cold_seed_status
''')
    text = once(text,
        '       if(enable_clear_retry.and.clear_seed_ready.and.all(base%temperature>0))then\n',
        '       if(enable_clear_retry.and.clear_seed_ready)then\n')
    text = once(text, '''        call select_operational_ground_mode(clear_request%operational_ground_context,1)
        if(allocated(clear_request%operational_wet_context)) &
         call select_operational_wet_mode(clear_request%operational_wet_context,1)
        branch_seed=x;branch_seed(1:4)=base%temperature
''', '''        if(all(base%temperature>0))then
         ! Keep the previous warm search literally: pure-temperature maps.
         call select_operational_ground_mode(clear_request%operational_ground_context,1)
         if(allocated(clear_request%operational_wet_context)) &
          call select_operational_wet_mode(clear_request%operational_wet_context,1)
         branch_seed=x;branch_seed(1:4)=base%temperature
        else
         ! Numerical coordinates ONLY. The enthalpy chart can represent
         ! mixed T=0 material, which the pure-temperature chart cannot.
         branch_seed=x;branch_seed(4)=base%temperature(4)
         if(r%lai==0)branch_seed(1:2)=base%temperature(4)
         if(.not.allocated(r%air_phase_parameters))return
         call select_operational_ground_mode(clear_request%operational_ground_context,2)
         call observe_b2_condensate_enthalpy(r%air_phase_parameters,base%temperature(3), &
          base%operational_ground%target_ice_fraction,cold_seed_h,cold_seed_vh,cold_seed_status)
         if(cold_seed_status/=0)return
         branch_seed(3)=cold_seed_h/B2_LIQUID_CP
         if(allocated(clear_request%operational_wet_context))then
          call select_operational_wet_mode(clear_request%operational_wet_context,2)
          call observe_b2_condensate_enthalpy(r%air_phase_parameters,base%temperature(1), &
           base%operational_wet%target_ice_fraction,cold_seed_h,cold_seed_vh,cold_seed_status)
          if(cold_seed_status/=0)return
          branch_seed(1)=cold_seed_h/B2_LIQUID_CP
         endif
         clear_request%operational_material_coordinate_hint=.true.
         write(6,*)'OPERATIONAL_COLD_CLEAR_NUMERICAL_SEED',branch_seed(1:4)
        endif
''')
    path.write_text(text, newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('owned_shared_copy', type=Path)
    patch_shared(parser.parse_args().owned_shared_copy)
