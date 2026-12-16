"""Test-only composition onto the actual current strict source, never a BUILD."""
from tests.nomacro_science71.git_bytes import H
from tests.nomacro_science115.finite_source import render as finite
from tests.nomacro_science115.seed_source import render as seed


def render(strict, original):
    # Derive only the already inspected numerical insertions. The old SDK reset
    # and DTMIN failure belong to that prototype and MUST NOT replace the current
    # Snow reset, complete projected-water guards or eight-ULP clock owner.
    _, parent = finite(original)
    _, seeded = seed(original)
    nl = b'\r\n' if b'\r\n' in strict else b'\n'
    edits = []
    for row in parent['edits'][:-2] + seeded['seed_edits']:
        a = row['before'].replace('\r\n', '\n')
        b = row['after'].replace('\r\n', '\n')
        if a == 'subroutine headcalc \n':
            seam = '! ----------------------------------------------------------------------\n'
            a = seam + a.replace('headcalc ', 'headcalc')
            b = seam + b.replace('headcalc ', 'headcalc', 1)
        edits.append((a.encode('cp1252').replace(b'\n', nl),
                      b.encode('cp1252').replace(b'\n', nl)))
    reset = b'if (.NOT.fldtmin.or.(swmacro==0.and.swkimpl==0)) then'
    assert strict.count(reset) == 1
    assert strict.count(b'projected_water_residual()') == 2
    body = strict
    for a, b in edits:
        assert body.count(a) == 1, a
        body = body.replace(a, b, 1)
    inverse = body
    for a, b in reversed(edits):
        assert inverse.count(b) == 1
        inverse = inverse.replace(b, a, 1)
    assert inverse == strict
    assert body.count(reset) == 1
    assert body.count(b'projected_water_residual()') == 2
    return body, dict(strict_parent_sha256=H(strict), generated_sha256=H(body),
                     complete_inverse_exact=True, original_sdk_sha256=H(original),
                     edits=[dict(before=a.decode('cp1252'), after=b.decode('cp1252')) for a, b in edits],
                     current_reset_and_mass_guards_literal=True,
                     current_timecontrol_changed=False, physical_laws_changed=False,
                     production_default_selected=False,
                     scope='TEST_ONLY_CURRENT_STRICT_FINITE_AND_RESIDUAL_INITIAL_GUESS')
