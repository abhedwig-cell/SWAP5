"""Exact caller-owned memo of the complete sampled transfer constructor.

Apply to owned frozen copies only, after sampled-segment generation. No root,
thermodynamic query, failure, or physical receipt is cached. The boundary owns
one automatic workspace; recursive solves borrow it only for that call lifetime.
Produced results retain a value copy for a later caller's exact-key lookup.
"""
from pathlib import Path


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(("geometry memo anchor", old[:100], s.count(old)))
    return s.replace(old, new, 1)


def patch_transfer(path):
    p = Path(path)
    s = p.read_text()
    s = once(s, " type,public::b2_transfer_result_t\n", """ ! One-entry explicit workspace. No SAVE/global or last-query root state.
 type,public::b2_transfer_geometry_memo_t
  private
  logical::ready=.false.
  type(b2_transfer_geometry_t)::geometry
  integer::hits=0,misses=0
 end type
 type,public::b2_transfer_result_t
""")
    s = once(s, "contains\n", " public::prepare_b2_transfer_geometry_memo,observe_b2_transfer_geometry_memo\n public::same_b2_transfer_geometry_words\ncontains\n")
    s = once(s, " pure logical function geometry_matches(p,g)result(ok)\n", MEMO + " pure logical function geometry_matches(p,g)result(ok)\n")
    p.write_text(s, newline="\n")


MEMO = """ subroutine prepare_b2_transfer_geometry_memo(p,memo,geometry,status,paired_quadrature)
  type(b2_transfer_parameters_t),intent(in)::p
  type(b2_transfer_geometry_memo_t),intent(inout)::memo
  type(b2_transfer_geometry_t),intent(out)::geometry
  integer,intent(out)::status
  logical,optional,intent(in)::paired_quadrature
  logical::paired,hit
  paired=.true.
  if(present(paired_quadrature))paired=paired_quadrature
  hit=.false.
  if(memo%ready)then
   hit=geometry_matches(p,memo%geometry)
   hit=hit.and.(paired.eqv.memo%geometry%paired_quadrature)
   ! Include anchor bits even when continuation is disabled: complete input key.
   hit=hit.and.(transfer(p%stability_root_anchor_inv_m,0_int64)== &
    transfer(memo%geometry%key%stability_root_anchor_inv_m,0_int64))
  endif
  if(hit)then
   geometry=memo%geometry;status=B2_TRANSFER_OK;memo%hits=memo%hits+1
   return
  endif
  memo%misses=memo%misses+1
  call prepare_b2_transfer_geometry(p,geometry,status,paired)
  if(status/=B2_TRANSFER_OK)return
  ! Intrinsic assignment is a full value copy of the opaque native descriptor.
  memo%geometry=geometry;memo%ready=.true.
 end subroutine
 pure subroutine observe_b2_transfer_geometry_memo(memo,hits,misses)
  type(b2_transfer_geometry_memo_t),intent(in)::memo
  integer,intent(out)::hits,misses
  hits=memo%hits;misses=memo%misses
 end subroutine
 pure logical function same_b2_transfer_geometry_words(a,b)result(same)
  type(b2_transfer_geometry_t),intent(in)::a,b
  real(real64)::x(8),y(8)
  same=.false.
  if(a%ready.neqv.b%ready)return
  if(.not.a%ready)return
  if(.not.geometry_matches(a%key,b))return
  if(a%paired_quadrature.neqv.b%paired_quadrature)return
  if(a%stability_segment_ready.neqv.b%stability_segment_ready)return
  if(transfer(a%key%stability_root_anchor_inv_m,0_int64)/= &
   transfer(b%key%stability_root_anchor_inv_m,0_int64))return
  x=[a%lc,a%bn,a%area_drag,a%z1,a%ground_log_numerator, &
   a%stability_segment_anchor,a%stability_segment_lower,a%stability_segment_upper]
  y=[b%lc,b%bn,b%area_drag,b%z1,b%ground_log_numerator, &
   b%stability_segment_anchor,b%stability_segment_lower,b%stability_segment_upper]
  same=all(transfer(x,[0_int64],8)==transfer(y,[0_int64],8))
 end function
"""


def patch_shared(path):
    p = Path(path)
    s = p.read_text()
    s = once(s, " type,public::b2_surface_request_t\n", """ type,public::b2_surface_request_t
  ! Borrowed only during the caller's automatic workspace lifetime.
  type(b2_transfer_geometry_memo_t),pointer::operational_geometry_memo=>null()
""")
    s = once(s, " type,public::b2_surface_result_t\n", """ type,public::b2_surface_result_t
  type(b2_transfer_geometry_memo_t)::operational_geometry_memo
""")
    old = "   call prepare_b2_transfer_geometry(r%transfer_parameters,transfer_geometry,transfer_geometry_status)\n"
    s = once(s, old, """   if(associated(r%operational_geometry_memo))then
    call prepare_b2_transfer_geometry_memo(r%transfer_parameters,r%operational_geometry_memo, &
     transfer_geometry,transfer_geometry_status)
   else
""" + old + "   endif\n")
    old = "    y=base;y%iterations=it;y%produced=.true.;y%solver_one_sided_columns=one_sided\n"
    s = once(s, old, old + """    if(associated(r%operational_geometry_memo))y%operational_geometry_memo=r%operational_geometry_memo
""")
    p.write_text(s, newline="\n")


def patch_boundary(path):
    p = Path(path)
    s = p.read_text()
    # The automatic target must outlive nested calls. Refuse an unfamiliar
    # binding, especially one that might retain CURRENT's borrowed pointer.
    for anchor in [
        " recursive subroutine evaluate_operational_boundary(r,y,available,previous_surface,proposal_context)\n"
        "  type(b2_surface_request_t),intent(in)::r\n",
        "  logical,optional,intent(in)::proposal_context\n",
        "   call evaluate_operational_boundary(r,y,available,previous_surface,proposal_context=.true.)\n",
    ]:
        s = once(s, anchor, anchor)
    s = once(s, " use mod_b2_shared_surface_energy\n", " use mod_b2_shared_surface_energy\n use mod_b2_atmospheric_transfer,only:b2_transfer_geometry_memo_t\n")
    s = once(s, "  type(b2_surface_request_t)::current\n", """  type(b2_surface_request_t)::current
  type(b2_transfer_geometry_memo_t),target::geometry_memo
""")
    s = once(s, "  call system_clock(start)\n", """  call system_clock(start)
  ! A copied numerical constructor workspace, never an old physical provider.
  ! All lookups/constructor misses remain inside the measured LOCAL interval.
  if(present(previous_surface))then
   if(previous_surface%produced)geometry_memo=previous_surface%operational_geometry_memo
  elseif(operational_surface_hint%produced)then
   geometry_memo=operational_surface_hint%operational_geometry_memo
  endif
  current%operational_geometry_memo=>geometry_memo
""")
    p.write_text(s, newline="\n")
