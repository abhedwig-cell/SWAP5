"""Checked atmospheric external-enthalpy delta from actual closed E29 owner."""
import re
from tests.nomacro_energy29.render import transform,H
def owner(body):
 return re.sub(br'(?<!\d)29',b'30',body)
def from28(body):
 return re.sub(br'(?<!\d)28',b'30',body)
def runtime(body):
 renamed=owner(body)
 result,proof=transform(renamed,[
 ('! Explicit manufactured signed-contact original-daily Snow / warm E08 soil application.',
  '! Explicit atmospheric phase enthalpy and signed-contact daily Snow / warm E08 soil application.',1),
 ("if(any([gsnow,snrai,peva,empreva,epond,pond,runon,nraidt,nird]/=0d0))error stop 'E30 first surface domain'",
  "if(any([pond,runon,nraidt,nird]/=0d0))error stop 'E30 unsupported direct surface store/input'\n  if(any(.not.ieee_is_finite([gsnow,snrai,peva,empreva,epond])))error stop 'E30 nonfinite atmospheric phase input'\n  if(any([gsnow,snrai,peva,empreva,epond]<0d0))error stop 'E30 negative atmospheric phase input'",1),
 ('! First application excludes rain, sublimation, other surface sources/stores.',
  '! Actual original Snow owns snowfall, rain and sublimation; no direct soil rain, irrigation or pond.',1),
 ('real(top_water,real64),real(elapsed,real64),caloric_candidate%external_heat_j_m2',
  'real(top_water,real64),real(elapsed,real64),caloric_candidate%external_heat_j_m2, &\n   phase%snowfall_cm,phase%rain_cm,phase%sublimation_cm',1),
 ('snow_heat=real(caloric%external_heat_j_m2,real128)/10000',
  '! Complete external snow energy. Actual phase operations and independently supplied\n  ! donor properties are inputs, never a stock or energy residual closure.\n  ! Internal liquid export is at zero C; contact remains internal to combined volume.\n  snow_heat=real(caloric%external_heat_j_m2,real128)/10000 &\n   +real(10d0*phase%snowfall_cm,real128)*(-333580.0_real128+ &\n     real(icecp,real128)*real(caloric%snow_donor_temperature_c,real128))/10000 &\n   +real(10d0*phase%rain_cm,real128)*4180.0_real128*real(caloric%rain_donor_temperature_c,real128)/10000 &\n   -real(10d0*phase%sublimation_cm,real128)*2501000.0_real128/10000',1)])
 proof.update(original_E29_runtime_sha256=H(body),complete_owner_namespace_rename='29 to 30 excluding numeric suffixes of other kinds such as real128',original_B1_source_changed=False)
 return result,proof
