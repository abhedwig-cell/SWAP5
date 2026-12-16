"""Derive an explicit-candidate kernel from its single original physical owner.

Existing default templates/renderers remain literal. This opt-in adapter accepts
only the exact owned original nonmacro span, preserving arithmetic and selectors.
"""
import hashlib
import json
from pathlib import Path

APP = Path(__file__).resolve().parent
H = lambda b: hashlib.sha256(b).hexdigest()


def span(text):
    begin = '    if (swmacro==0 .and. &\n'
    assert text.count(begin) == 1, 'Unknown original nonmacro receipt guard'
    start = text.index(begin)
    body = text.index('      delta_matrix=sum(', start)
    end = text.index('      return\n    end if', body)
    predicate = text[start:body].strip().removeprefix('if (').removesuffix(') then').strip()
    return predicate, text[body:end]


def render_candidate_kernel(effective_source, output):
    effective_source, output = Path(effective_source), Path(output)
    raw = effective_source.read_bytes()
    original = raw.decode('cp1252').replace('\r\n', '\n')
    template = (APP / 'hybrid_step_budget.f90').read_bytes()
    predicate, body = span(original)
    assert (predicate, body) == span(template.decode('cp1252').replace('\r\n', '\n')), \
        'An independently modified original receipt needs its own explicit input contract'
    replacements = {'theta(1:numnod)': 'theta', 'thetm1(1:numnod)': 'thetm1',
                    'dz(1:numnod)': 'dz', 'if (swsnow==1)': 'if (snow_active)'}
    transformed = body
    for old, new in replacements.items():
        assert transformed.count(old) == 1, ('Unknown physical receipt span', old)
        transformed = transformed.replace(old, new, 1)
    assert 'numnod' not in transformed and 'swsnow' not in transformed
    source = '''module original_trial_receipt_kernel
  implicit none
  private
  public :: candidate_nonmacro_water_residual, nonmacro_receipt_supported
contains
  pure logical function nonmacro_receipt_supported(swmacro,swbotb,swsnow) result(available)
    integer,intent(in) :: swmacro,swbotb,swsnow
    available = ''' + predicate + '''
  end function nonmacro_receipt_supported

  pure real(8) function candidate_nonmacro_water_residual(theta,thetm1,dz,pond,pondm1,qbot,epd,reva, &
       runots,dt,nraidt,nird,runon,qssdisum,qrosum,qdrtot,melt,snow_active) result(residual)
    real(8),intent(in) :: theta(:),thetm1(:),dz(:),pond,pondm1,qbot,epd,reva,runots,dt
    real(8),intent(in) :: nraidt,nird,runon,qssdisum,qrosum,qdrtot,melt
    logical,intent(in) :: snow_active
    real(8) :: delta_matrix,external
''' + transformed + '''  end function candidate_nonmacro_water_residual
end module original_trial_receipt_kernel
'''
    assert not output.exists()
    output.write_text(source, encoding='utf-8')
    record = dict(physical_owner=str(APP / 'hybrid_step_budget.f90'),
        physical_owner_sha256=H(template), effective_original_source=str(effective_source.resolve()),
        effective_original_source_sha256=H(raw), original_normalized_span_sha256=H(body.encode()),
        original_normalized_predicate_sha256=H(predicate.encode()), guarded_substitutions=replacements,
        generated_source=str(output.resolve()), generated_source_sha256=H(output.read_bytes()),
        generator_sha256=H(Path(__file__).read_bytes()), arithmetic_order_and_selector_predicate_preserved=True,
        existing_default_template_changed=False, independent_maintained_physical_formula_added=False)
    output.with_suffix('.json').write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
    return record
