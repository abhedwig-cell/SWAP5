"""Explicit candidate: finite Newton trials, original equations and budgets."""
from tests.nomacro_science71.git_bytes import H

def render(raw):
 nl=b'\r\n' if b'\r\n' in raw else b'\n'
 def lines(s):return s.encode().replace(b'\n',nl)
 assert b'1150 continue' not in raw and b'nonfinite_trial115' not in raw
 edits=[]
 def add(anchor,new):
  a,b=lines(anchor),lines(new);assert raw.count(a)==1,anchor;edits.append((a,b))
 add('subroutine headcalc \n','subroutine headcalc \n   use, intrinsic :: ieee_arithmetic,only:ieee_is_finite\n')
 add('   logical                          :: flboth, flok\n','   logical                          :: flboth, flok\n   logical :: nonfinite_trial115\n')
 add('   iBackTr        = 0\n','   iBackTr        = 0\n   nonfinite_trial115=.false.\n')
 add('   sumold = 0.5d0 * dot_product(F(1:NN), F(1:NN))\n',
     '   if(swmacro==0.and.any(.not.ieee_is_finite(F(1:NN))))then\n      nonfinite_trial115=.true.;goto 1150\n   endif\n   sumold = 0.5d0 * dot_product(F(1:NN), F(1:NN))\n')
 add('      call tridag(NN, dFdhU, dFdhM, dFdhL, F, difh, ierror)\n',
     '      if(swmacro==0)then\n         if(any(.not.ieee_is_finite(h(1:NN))).or.any(.not.ieee_is_finite(theta(1:NN))).or. &\n            any(.not.ieee_is_finite(dFdhU(1:NN))).or.any(.not.ieee_is_finite(dFdhM(1:NN))).or. &\n            any(.not.ieee_is_finite(dFdhL(1:NN))).or.any(.not.ieee_is_finite(F(1:NN))))then\n            nonfinite_trial115=.true.;goto 1150\n         endif\n      endif\n      call tridag(NN, dFdhU, dFdhM, dFdhL, F, difh, ierror)\n')
 add('!        update gradient in h\n',
     '         if(swmacro==0)then\n            if(any(.not.ieee_is_finite(h(1:NN))).or.any(.not.ieee_is_finite(theta(1:NN))))then\n               factor=factor/3.0d0\n               cycle\n            endif\n         endif\n!        update gradient in h\n')
 add('         call vector_F(2, hgrad)\n',
     '         call vector_F(2, hgrad)\n         if(swmacro==0.and.any(.not.ieee_is_finite(F(1:NN))))then\n            factor=factor/3.0d0\n            cycle\n         endif\n')
 add('      end do\n 1    continue\n',
     '      end do\n      if(swmacro==0)then\n         if(any(.not.ieee_is_finite(h(1:NN))).or.any(.not.ieee_is_finite(theta(1:NN))).or. &\n            any(.not.ieee_is_finite(F(1:NN))))then\n            nonfinite_trial115=.true.;goto 1150\n         endif\n      endif\n 1    continue\n')
 add('!  Convergence could not been reached\n',
     "1150 continue\n   if(nonfinite_trial115)write(*,'(a,2(es25.16e3,1x))')'SCIENCE115_NONFINITE_TRIAL_REJECTED ',t1900,dt\n!  Convergence could not been reached\n")
 add('   if (.NOT.fldtmin) then\n','   if (.NOT.fldtmin.or.nonfinite_trial115) then\n')
 add('      pond            = pondm1\n',
     "      pond            = pondm1\n      if(nonfinite_trial115.and.fldtmin)call swap_error('headcalc','Nonfinite trial at original DTMIN; original soil state restored')\n")
 body=raw
 for a,b in edits:assert body.count(a)==1;body=body.replace(a,b,1)
 inverse=body
 for a,b in reversed(edits):assert inverse.count(b)==1;inverse=inverse.replace(b,a,1)
 assert inverse==raw
 return body,dict(original_sha256=H(raw),generated_sha256=H(body),complete_inverse_exact=True,edits=[dict(before=a.decode('cp1252'),after=b.decode('cp1252')) for a,b in edits],scope='Explicit nonmacro finite numerical trial rejection candidate; original equations/parameters/acceptance limits/budgets/timestep limits untouched; original reset owner; minimum-step nonfinite fails closed after original reset',physical_equations_changed=False,original_B1_heat_source_changed=False,budgets_or_limits_changed=False,production_default_selected=False)
