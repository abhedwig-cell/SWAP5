"""Bounded warm dry2/SAT -> dry1/SAT -> dry1/CLEAR numerical search.

Apply AFTER dry_branch_retry_patch and air_branch_retry_patch on owned copies.
Only the already eligible opposite-dry child can enable the existing warm
CLEAR retry. The child has dry=1, so it cannot re-enter opposite-dry search;
the CLEAR grandchild disables CLEAR and saturated retries. Every candidate
still needs the complete current native residual/sign/phase certificates.
No refused object's physical state or flux is admitted.
"""
from pathlib import Path

OLD = '''          dry_condensation_branch=1,air_condensation_branch=air_branch, &
          reduced_search_enabled=.false.,clear_regime_retry=.false.,dry_complementarity_retry=.false., &
          opposite_dry_branch_retry=.false.,saturated_regime_retry=.false.,diagnostics_unit=diagnostics_unit)'''
NEW = OLD.replace('clear_regime_retry=.false.', 'clear_regime_retry=(air_branch==2)')


def patch_shared(path):
    path = Path(path)
    text = path.read_text()
    if 'OPERATIONAL_WARM_CLEAR_AIR_RESEED' not in text:
        raise ValueError('Existing operational AIR retry must precede composition')
    if text.count(OLD) != 1:
        raise ValueError(('composed dry/AIR anchor', text.count(OLD)))
    path.write_text(text.replace(OLD, NEW, 1), newline='\n')
