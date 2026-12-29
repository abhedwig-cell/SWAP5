"""Private pre-event tillage state; no active input or physical admission.

Original DoTillage(1) allocates working density arrays without defining them.
Only its input tables, selectors and zero matching slope are live before the
first event. The caller separately owns BDENS/MvG/water state and immutable
input identity. This seam never executes DoTillage or manufactures parameters.
"""
import hashlib
import re
import original_tillage_checkpoint as post

ORIGINAL_SHA = post.ORIGINAL_SHA
TYPE = 'hybrid_tillage_initial_state'
INTEGERS = post.INTEGERS
INTEGER_ARRAYS = post.INTEGER_ARRAYS.copy()
UNDEFINED = ('Rho_tillage', 'Rho_cons', 'K_R_cons', 'Rho_match', 'N_match', 'Slope_match')
WORKING = (*UNDEFINED, 'Rho_last')
REAL_ARRAYS = {k: v for k, v in post.REAL_ARRAYS.items() if k not in UNDEFINED}
MATCH_ARRAYS = {k: v for k, v in post.MATCH_ARRAYS.items() if k not in UNDEFINED}


def transform(text):
    """Derive a distinct codec from the immutable post-event structural seam."""
    pattern = re.compile(r'\b(?:s|staged)%(' + '|'.join(UNDEFINED) + r')\b', re.I)
    # Every affected line in the original generator is one field declaration,
    # guard, copy, allocation or stream operation. Do not remove control flow.
    lines = []
    for line in text.splitlines():
        if pattern.search(line) or any(re.search(r'::\s*' + name + r'\(:\)', line, re.I) for name in UNDEFINED):
            assert not re.search(r'\b(?:then|else|end if|do)\b', line, re.I), line
            continue
        lines.append(line)
    text = '\n'.join(lines) + '\n'
    text = text.replace(post.TYPE, TYPE).replace('_post_event', '_initial')
    text = text.replace('SW5TIL01', 'SW5TIP01')
    changes = {
        's%iTill < 2 .or. s%iTill > s%Ntill+1': 's%iTill /= 1',
        'staged%iTill < 2 .or. staged%iTill > staged%Ntill+1': 'staged%iTill /= 1',
        'iTill < 2 .or. iTill > Ntill+1': 'iTill /= 1',
    }
    for old, new in changes.items():
        assert text.count(old) == 1, old
        text = text.replace(old, new, 1)
    # Capture also verifies the one defined working array without copying any
    # undefined density/matching allocation. Original DoTillage(1) sets it zero.
    old = '      if (iTill /= 1) return'
    text = text.replace(old, old + '\n      if (.not.allocated(Slope_match)) return\n'
                        '      if (size(Slope_match) /= NumLay) return\n'
                        '      if (any(Slope_match /= 0d0)) return', 1)
    old = '      type(' + TYPE + ') :: staged\n      logical, intent(out) :: ok'
    assert text.count(old) == 1
    declarations = ''.join('      real(8), allocatable :: pending_' + name + '(:)\n' for name in WORKING)
    text = text.replace(old, '      type(' + TYPE + ') :: staged\n' + declarations +
                        '      integer :: io\n      logical, intent(out) :: ok', 1)
    old = '      staged = s ! Allocate all incoming storage before modifying module state.'
    assert text.count(old) == 1
    allocation = ''.join('      allocate(pending_' + name + '(NumLay),stat=io)\n'
                         '      if (io /= 0) return\n' for name in WORKING)
    text = text.replace(old, old + '\n' + allocation + '      pending_Slope_match = 0d0', 1)
    old = '      ok = .true.\n   end subroutine hybrid_tillage_restore_initial'
    assert text.count(old) == 1
    moves = ''.join('      call move_alloc(pending_' + name + ', ' + name + ')\n' for name in WORKING)
    text = text.replace(old, moves + old, 1)
    return text


def source(original):
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA:
        raise ValueError('Foreign original tillage source')
    text = original.decode('cp1252')
    decl = '   public :: DoTillage\r\n'; body = '   contains\r\n'
    assert text.count(decl) == text.count(body) == 1
    # Reuse the codec structure, while keeping the old post-event generator and
    # all original physical bodies byte-identical. The types/magic are distinct.
    declaration = post.declarations()
    declaration = '\n'.join(line for line in declaration.splitlines()
                            if not any(re.search(r'::\s*' + name + r'\(:\)', line, re.I) for name in UNDEFINED)) + '\n'
    declaration = declaration.replace(post.TYPE, TYPE).replace('_post_event', '_initial')
    declaration = declaration.replace('Explicit post-event checkpoint', 'Explicit pre-event checkpoint')
    routines = transform(post.routines())
    declaration = declaration.replace('\n', '\r\n'); routines = routines.replace('\n', '\r\n')
    result = text.replace(decl, decl + declaration, 1).replace(body, body + routines, 1)
    assert result.replace(decl + declaration, decl, 1).replace(body + routines, body, 1) == text
    return result.encode('cp1252')


def combined_source(original):
    """Compose distinct pre/post-event owners, preserving each stream format.

    No event or phase inference is added: the original iTill value selects
    which capture routine is valid. Switching phases requires its explicit
    validated restore; neither routine can consume the other's native stream.
    """
    initial = source(original)
    lo = initial.index(b'   ! Explicit pre-event checkpoint;')
    end = b'   public :: hybrid_tillage_write_initial, hybrid_tillage_read_initial\r\n'
    hi = initial.index(end) + len(end)
    declaration = initial[lo:hi]
    lo = initial.index(b'   logical function hybrid_tillage_valid')
    end = b'   end subroutine hybrid_tillage_read_initial\r\n\r\n'
    hi = initial.index(end) + len(end)
    routines = initial[lo:hi].replace(b'hybrid_tillage_valid', b'hybrid_tillage_initial_valid')
    base = post.source(original)
    decl = b'   public :: DoTillage\r\n'; body = b'   contains\r\n'
    assert base.count(decl) == base.count(body) == 1
    result = base.replace(decl, decl + declaration, 1).replace(body, body + routines, 1)
    assert result.replace(decl + declaration, decl, 1).replace(body + routines, body, 1) == base
    return result
