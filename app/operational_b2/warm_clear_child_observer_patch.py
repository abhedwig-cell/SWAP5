"""Output-only failed warm SAT-to-CLEAR child witness, frozen copies only."""
from pathlib import Path

ANCHOR = """        write(6,*)'OPERATIONAL_WARM_CLEAR_AIR_RESEED',candidate%produced,candidate%status, &
         candidate%solver_reason,candidate%temperature,candidate%condensate_air_mm
"""
OBSERVATION = """        ! WARM_CLEAR_RETURNED_CHILD_OBSERVER_BEGIN -- OUTPUT ONLY; no query.
        if(.not.candidate%produced)then
         write(6,*)'OPERATIONAL_WARM_CLEAR_RETURNED_CHILD_FAILURE status reason iterations attempt oneSided', &
          candidate%status,candidate%solver_reason,candidate%solver_iterations,candidate%solver_attempt, &
          candidate%solver_one_sided_columns
         write(6,*)'OPERATIONAL_WARM_CLEAR_RETURNED_CHILD_SEED dryBranch airBranch groundMode seconds', &
          dry_branch,1, &
          operational_ground_mode(clear_request%operational_ground_context),clear_request%seconds
         if(allocated(clear_request%operational_wet_context))then
          write(6,*)'OPERATIONAL_WARM_CLEAR_RETURNED_CHILD_WET_MODE', &
           operational_wet_mode(clear_request%operational_wet_context)
         else
          write(6,*)'OPERATIONAL_WARM_CLEAR_RETURNED_CHILD_WET_MODE',0
         endif
         write(6,*)'OPERATIONAL_WARM_CLEAR_RETURNED_CHILD_INPUT_X',branch_seed
         write(6,*)'OPERATIONAL_WARM_CLEAR_RETURNED_CHILD_LAST_X',candidate%solver_last_x
         write(6,*)'OPERATIONAL_WARM_CLEAR_RETURNED_CHILD_LAST_R',candidate%solver_last_residual
         write(6,*)'OPERATIONAL_WARM_CLEAR_RETURNED_CHILD_LAST_T',candidate%solver_last_temperature
         write(6,*)'OPERATIONAL_WARM_CLEAR_RETURNED_CHILD_LAST_STEP',candidate%solver_last_step
         write(6,*)'OPERATIONAL_WARM_CLEAR_RETURNED_CHILD_LAST_CANDIDATE',candidate%solver_last_candidate
         write(6,*)'OPERATIONAL_WARM_CLEAR_RETURNED_CHILD_FLAGS probes materialHint chord priorJ oneSided', &
          clear_request%operational_constitutive_probes,clear_request%operational_material_coordinate_hint, &
          clear_request%operational_chord_newton,clear_request%operational_previous_jacobian, &
          clear_request%operational_one_sided_fd
        endif
        ! WARM_CLEAR_RETURNED_CHILD_OBSERVER_END
"""


def patch_shared(path):
    p = Path(path).absolute()
    if p.is_symlink() or p.stat().st_nlink != 1:
        raise ValueError('independent frozen source required')
    for parent in p.parents:
        if (parent / '.git').exists() or parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)():
            raise ValueError('Git or linked target refused')
    raw = p.read_bytes()
    newline = b'\r\n' if b'\r\n' in raw else b'\n'
    text = raw.decode('utf-8').replace('\r\n', '\n')
    if text.count(ANCHOR) != 1 or 'WARM_CLEAR_RETURNED_CHILD_OBSERVER_BEGIN' in text:
        raise ValueError('unique unmodified warm CLEAR observer anchor required')
    text = text.replace(ANCHOR, ANCHOR + OBSERVATION, 1)
    p.write_bytes(text.replace('\n', newline.decode()).encode('utf-8'))
