"""Explicit conservative iRedist=1 reference; active tillage stays unadmitted.

Retain the matching35 reference and replace only the simple redistribution
branch. Existing pond water is retained. Saturation excess is measured in cm,
filled into available soil capacity from the bottom upward and then added to
pond. Heads are recomputed after all final water contents have been assigned.
The original module and both earlier native namespaces remain separate.
"""
import hashlib
import original_tillage_matching_reference as matching

ORIGINAL_SHA = matching.ORIGINAL_SHA
REFERENCE_SHA = '6b0a303eecf1581b7a8c5e9aa68e338949966f314a75bf7dcb796acecd1bda91'


def block(raw):
    start = raw.index(b'   subroutine Adapt_WC_H (TEST)\r\n')
    lo = raw.index(b'   case (1)\r\n', start)
    hi = raw.index(b'   case (2)\r\n', lo)
    return raw[lo:hi]


def replacement():
    return ('\r\n'.join([
        '   case (1)',
        '      ! Explicit finite-volume simple-redistribution reference.',
        '      ! Preserve existing pond; all surplus/capacity is water depth (cm).',
        '      wc(1:MaxNumSoilCP) = theta(1:MaxNumSoilCP)',
        '      summ = 0.0d0',
        '      do i = 1, MaxNumSoilCP',
        '         wcs = ParamVG(2,layer(i))',
        '         if (wc(i) > wcs) then',
        '            summ = summ + (wc(i) - wcs)*dz(i)',
        '            wc(i) = wcs',
        '         end if',
        '      end do',
        '      do i = MaxNumSoilCP, 1, -1',
        '         if (summ <= 0.0d0) exit',
        '         wcs = ParamVG(2,layer(i))',
        '         dif = max(0.0d0, wcs - wc(i))*dz(i)',
        '         dwc = min(summ, dif)',
        '         wc(i) = wc(i) + dwc/dz(i)',
        '         summ = summ - dwc',
        '      end do',
        '      theta(1:MaxNumSoilCP) = wc(1:MaxNumSoilCP)',
        '      do i = 1, MaxNumSoilCP',
        '         h(i) = prhead(i, disnod(i), theta(i), CofGen, h)',
        '      end do',
        '      pond = pond + summ',
        '',
    ])+'\r\n').encode('cp1252')


def reference(original):
    base = matching.reference(original)
    old = block(base); new = replacement()
    assert base.count(old) == 1 and new not in base
    result = base.replace(old, new, 1)
    assert result.replace(new, old, 1) == base
    assert hashlib.sha256(result).hexdigest() == REFERENCE_SHA
    return result


def source(original):
    reference(original)
    base = matching.source(original)
    old = block(base); new = replacement()
    result = base.replace(old, new, 1)
    assert result.count(matching.REFERENCE_SHA.encode()) == 4
    result = result.replace(matching.REFERENCE_SHA.encode(), REFERENCE_SHA.encode())
    for old_magic, new_magic in [(b'SW5TMI01', b'SW5TWI01'), (b'SW5TMP01', b'SW5TWP01')]:
        assert result.count(old_magic) == 2 and new_magic not in result
        result = result.replace(old_magic, new_magic)
    inverse = result.replace(REFERENCE_SHA.encode(), matching.REFERENCE_SHA.encode())
    inverse = inverse.replace(b'SW5TWI01', b'SW5TMI01').replace(b'SW5TWP01', b'SW5TMP01')
    assert inverse.replace(new, old, 1) == base
    return result
