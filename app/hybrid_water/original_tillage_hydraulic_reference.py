"""Explicit hydraulic cache/alias reference; active host admission stays closed.

Retain the original, matching35 and water36 references unchanged. This version
refreshes the original derived coefficients and the host hydraulic aliases after
the unchanged density equations. Only analytical, standard MvG without optional
table/power accelerations is supported here. Native namespaces are distinct.
"""
import hashlib
import original_tillage_water_reference as water
import original_tillage_coupled_checkpoint as coupled

ORIGINAL_SHA = water.ORIGINAL_SHA
REFERENCE_SHA = 'c8839775060a8f77caff3bf8351f3797c44f1dc000cc71e411106bd19d8b85ce'


def patches():
    old_header = b'   subroutine Change_MvGpars\r\n   implicit none\r\n'
    new_header = (b'   subroutine Change_MvGpars\r\n'
        b'   use MOD_MvG, only: calc_cofgen_extra, swsophy, iHWCKmodel, fl_use_tables, fl_use_kh_power\r\n'
        b'   use variables, only: thetar, thetas, thetsl, ksatfit\r\n'
        b'   implicit none\r\n')
    old_start = b'   real(8)              :: wcs_last, Epsilon\r\n   do i = 1 , MaxNumSoilHo\r\n'
    new_start = (b'   real(8)              :: wcs_last, Epsilon\r\n'
        b'   ! Bounded analytical reference: no stale lookup/power dependencies.\r\n'
        b'   if (swsophy /= 0 .or. fl_use_tables .or. fl_use_kh_power) &\r\n'
        b"      call swap_error('Change_MvGpars', 'Hydraulic reference requires analytical coefficients without table/power acceleration')\r\n"
        b'   if (any(iHWCKmodel(1:MaxNumSoilHo) /= 1)) &\r\n'
        b"      call swap_error('Change_MvGpars', 'Hydraulic reference requires standard Mualem van Genuchten')\r\n"
        b'   do i = 1 , MaxNumSoilHo\r\n')
    old_end = b'   !!!thetsl(1:numlay) = ParamVG(2,1:numlay)\r\n'
    new_end = (b'   ! Reuse the original constitutive coefficient derivation.\r\n'
        b'   call calc_cofgen_extra(MaxNumSoilCP)\r\n'
        b'   thetar(1:MaxNumSoilCP) = CofGen(1,1:MaxNumSoilCP)\r\n'
        b'   thetas(1:MaxNumSoilCP) = CofGen(2,1:MaxNumSoilCP)\r\n'
        b'   thetsl(1:MaxNumSoilHo) = ParamVG(2,1:MaxNumSoilHo)\r\n'
        b'   ksatfit(1:MaxNumSoilHo) = ParamVG(3,1:MaxNumSoilHo)\r\n')
    return [(old_header,new_header),(old_start,new_start),(old_end,new_end)]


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
    result=apply(water.reference(original))
    assert hashlib.sha256(result).hexdigest()==REFERENCE_SHA
    return result


def source(original):
    reference(original)
    base=coupled.source(original)
    result=apply(base)
    assert result.count(water.REFERENCE_SHA.encode())==6
    result=result.replace(water.REFERENCE_SHA.encode(),REFERENCE_SHA.encode())
    magics=[(b'SW5TWI01',b'SW5THI01'),(b'SW5TWP01',b'SW5THP01'),(b'S5TCJ001',b'S5THJ001')]
    for old,new in magics:
        assert result.count(old)==2 and new not in result
        result=result.replace(old,new)
    inverse=result.replace(REFERENCE_SHA.encode(),water.REFERENCE_SHA.encode())
    for old,new in magics:inverse=inverse.replace(new,old)
    for old,new in reversed(patches()):inverse=inverse.replace(new,old,1)
    assert inverse==base
    return result

# NEVER MERGE hydraulic tillage source ownership negative
