"""Explicit numerical acceptance inside the original water owner, not heat physics."""
import hashlib,re
from pathlib import Path

ORIGINAL='original'
STRICT='energy-cell-stock-v1'
POLICIES=(ORIGINAL,STRICT)
H=lambda body:hashlib.sha256(body).hexdigest()

def require(case,policy):
 if policy not in POLICIES:raise ValueError('Unknown energy water-acceptance policy')
 if policy==ORIGINAL:return
 from experimental_project import switches
 s=switches((Path(case)/'swap.swp').read_text(encoding='cp1252'))
 if any(s.get(k,0)!=0 for k in ['SWMACRO','SWTILL','SWDRA','SWKIMPL']):
  raise ValueError('energy-cell-stock-v1 requires nonmacro, no tillage/drainage and original explicit conductivity')
 if s.get('SWBOTB')!=6:raise ValueError('energy-cell-stock-v1 currently requires original closed bottom6')

def render(raw):
 """Insert additional acceptance; inverse must recover the entire exact parent."""
 source=raw.decode('cp1252');newline='\r\n' if '\r\n' in source else '\n'
 s=source.replace('\r\n','\n')
 if 'ENERGY_CELL_STOCK_V1' in s:raise ValueError('Water acceptance policy already selected')
 matches=list(re.finditer(r'(?im)^subroutine headcalc[^\n]*\n',s))
 if len(matches)!=1:raise ValueError('Unknown original HeadCalc entry')
 added='   use, intrinsic :: ieee_arithmetic, only: energy_water_finite => ieee_is_finite\n'
 entry=matches[0].end();s=s[:entry]+added+s[entry:]
 anchor='      if (dabs(sum1) > CritDevBalTot) flnonconv = .TRUE.'
 guard='''      ! ENERGY_CELL_STOCK_V1 additional numerical acceptance, kg/m2.
      ! F remains private cm/day; stocks and physical ports are never fitted.
      if (swmacro /= 0 .or. swbotb /= 6 .or. NN /= 34) error stop 10201
      if (.not.energy_water_finite(dt).or.dt<=0d0) error stop 10202
      if (.not.all(energy_water_finite(F(1:NN)))) error stop 10203
      if (10d0*dt*maxval(abs(F(1:NN))) > 1d-13) flnonconv=.true.
      if (10d0*dt*abs(sum(F(1:NN))) > 1d-13) flnonconv=.true.
'''
 failure='   if (.NOT.fldtmin) then'
 fatal='   if (fldtmin) error stop 10204 ! Unconverged energy water trial is never accepted\n'
 if s.count(anchor)!=1 or s.count(failure)!=1:raise ValueError('Unknown parent water acceptance/failure branch')
 s=s.replace(anchor,anchor+'\n'+guard,1).replace(failure,fatal+failure,1)
 inverse=s.replace(fatal,'',1).replace(anchor+'\n'+guard,anchor,1).replace(added,'',1)
 if inverse!=source.replace('\r\n','\n'):raise ValueError('Water acceptance inverse changed parent equations')
 return s.replace('\n',newline).encode('cp1252')

def metadata(parent,generated):
 return dict(policy=STRICT,source_sha256=H(Path(__file__).read_bytes()),parent_headcalc_sha256=H(parent),generated_headcalc_sha256=H(generated),cell_and_column_Newton_limit_kg_m2=1e-13,physical_equations_changed=False,stock_or_port_adjustment=False,domain='34 cells; SWMACRO0 SWTILL0 SWDRA0 SWKIMPL0 SWBOTB6',minimum_step_nonconvergence='fatal_refusal_not_acceptance')
