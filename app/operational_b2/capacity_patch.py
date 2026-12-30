"""One original Darcy-capacity owner for BoundTop and a read-only query.

No copied conductivity law or HeadCalc invocation. Original arithmetic block
is mechanically moved verbatim; unchanged BoundTop calls the same owner.
"""
import hashlib
from pathlib import Path


def patch_capacity(source):
    expected = "cbca2fc36b334d6952001b76d19118edd8b431d29f5b994d1541bbe5915fc2cb"
    if hashlib.sha256(source.encode()).hexdigest() != expected:
        raise ValueError("Unknown original BoundTop source; refuse mechanical patch")
    a = source.index("! --- Calculate hydraulic conductivity corresponding with hAtm")
    b = source.index("! --- determine ponding and reduced soil evaporation rate", a)
    body = source[a:b]
    result = source[:a] + "      call original_evaporation_capacity_terms(k1Atm,Emax)\n\n" + source[b:]
    old = "      real(8), save        :: hatm\n"
    assert result.count(old) == 1
    result = result.replace(old, "", 1)
    result = result.replace("   implicit none\n", "   implicit none\n"
        "   real(8),save,private :: hatm\n"
        "   logical,save,private :: original_capacity_ready=.false.\n", 1)
    result = result.replace("public :: boundtop", "public :: observe_original_evaporation_capacity\npublic :: boundtop", 1)
    anchor = "        indeks(1) = indeks_tp\n         return\n"
    assert result.count(anchor) == 1
    result = result.replace(anchor, "        indeks(1) = indeks_tp\n"
        "        original_capacity_ready=.true.\n         return\n", 1)
    helper = """
subroutine original_evaporation_capacity_terms(k1Atm,Emax)
 use MOD_grid,only:dz,disnod
 use MOD_MvG,only:hconode_vsmall
 use MOD_swap_base,only:swmacro
 use MOD_frost,only:rfcp
 use MOD_swap_mp,only:frarmtrx
 use variables,only:k,swkmean,h
 implicit none
 real(8),intent(out)::k1Atm,Emax
 real(8)::ksurf,hcomean
""" + body + """
end subroutine

subroutine observe_original_evaporation_capacity(capacity_cm_day,status)
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 implicit none
 real(8),intent(out)::capacity_cm_day
 integer,intent(out)::status
 real(8)::kface,emax
 capacity_cm_day=0;status=1
 if(.not.original_capacity_ready)return
 call original_evaporation_capacity_terms(kface,emax)
 if(.not.ieee_is_finite(kface).or..not.ieee_is_finite(emax))return
 if(kface<0)return
 ! Same nonnegative evaporation envelope used by the original BoundTop.
 ! Signed dew remains outside this nonnegative upward-demand bound.
 capacity_cm_day=max(0d0,emax);status=0
end subroutine

"""
    result = result.replace("contains\n", "contains\n" + helper, 1)
    return result


def generate(original, destination):
    source = Path(original).read_text()
    patched = patch_capacity(source)
    Path(destination).write_text(patched, newline="\n")
    return {"original_normalized_sha256": hashlib.sha256(source.encode()).hexdigest(),
            "generated_sha256": hashlib.sha256(patched.encode()).hexdigest()}
