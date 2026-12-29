"""Explicit zero-capacity redistribution correction; retain reference38 exactly.

When every affected node is saturated, reconsolidation can reduce total pore
volume. Original iRedist2 has zero remaining capacity and skips transferring
the expelled water. Its measured finite-volume excess belongs in existing pond.
No nonzero-capacity branch, density law or hydraulic parameter law is changed.
"""
import hashlib
import original_tillage_texture_reference as previous

ORIGINAL_SHA=previous.ORIGINAL_SHA
REFERENCE_SHA='be602460e1f008522cf7d430c646d84f1fe0fdaa949dcde029e89da9b6303828'
POLICY='tillage-saturated-redistribution-reference48-v1'

def patches():
    old=(b'            sumAvail1 = sumAvail1 + (wcs - wc(i))*dz(i)\r\n'
         b'         end do\r\n'
         b'         do i = 1, MaxNumSoilCP\r\n')
    new=(b'            sumAvail1 = sumAvail1 + (wcs - wc(i))*dz(i)\r\n'
         b'         end do\r\n'
         b'         ! Explicit reference48: no soil capacity remains at saturation.\r\n'
         b'         ! sumDWC is already the finite-volume expelled water (cm).\r\n'
         b'         if (sumAvail1 == 0.0d0) then\r\n'
         b'            if (sumDWC < 0.0d0) &\r\n'
         b"               call swap_error('Adapt_WC_H', 'Negative saturated excess')\r\n"
         b'            pond = pond + sumDWC\r\n'
         b'         end if\r\n'
         b'         do i = 1, MaxNumSoilCP\r\n')
    return [(old,new)]

def apply(base):
    result=base
    for old,new in patches():
        assert result.count(old)==1 and new not in result
        result=result.replace(old,new,1)
    inverse=result
    for old,new in reversed(patches()):inverse=inverse.replace(new,old,1)
    assert inverse==base
    return result

def reference(original):
    result=apply(previous.reference(original))
    assert hashlib.sha256(result).hexdigest()==REFERENCE_SHA
    return result

def source(original):
    reference(original)
    base=previous.source(original);result=apply(base)
    assert result.count(previous.REFERENCE_SHA.encode())==6
    result=result.replace(previous.REFERENCE_SHA.encode(),REFERENCE_SHA.encode())
    magics=[(b'SW5TXI01',b'SW5TSI48'),(b'SW5TXP01',b'SW5TSP48'),(b'S5TXJ001',b'S5TSJ048')]
    for old,new in magics:
        assert result.count(old)==2 and new not in result;result=result.replace(old,new)
    inverse=result.replace(REFERENCE_SHA.encode(),previous.REFERENCE_SHA.encode())
    for old,new in magics:inverse=inverse.replace(new,old)
    for old,new in reversed(patches()):inverse=inverse.replace(new,old,1)
    assert inverse==base
    return result
