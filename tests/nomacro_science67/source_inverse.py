"""Exact preservation of all original bytes outside the selected N1 assembly."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='a6d004f79569d1ad03f4cfca098b0cb319092ef2'
PATH='src/legacy/b1_10_port/headcalc.f90'
ADDITIONS=[
 '   logical :: single_typed_flux_volume67\n',
   '   ! One finite volume has both external ports and no interior face. Restrict\n   ! this assembly correction to the explicit fixed-conductivity flux route.\n   single_typed_flux_volume67 = .not. legacy_state_binding .and. NN == 1 .and. &\n        provider_constitutive_active .and. provider_top_active .and. &\n        swmacro == 0 .and. swbotb == 2 .and. SwKimpl == 0 .and. &\n        .not. consistent_provider_conductivity .and. .not. picard_conductivity_iteration\n\n',
 '   if (single_typed_flux_volume67) then\n      fsi_ws%residual(1) = fsi_ws%provider_water_content_increment(1) * matrix_fraction(1) * grid_dz(1) / dt + &\n           fsi_ws%sink(1) - fsi_ws%source(1) + root_sink_term(1)\n   else\n',
]
def inverse(body):
 text=body.decode()
 for fragment in ADDITIONS:
  assert text.count(fragment)==1; text=text.replace(fragment,'',1)
 anchor='        fsi_ws%sink(1) - fsi_ws%source(1) + root_sink_term(1) + state%kmean(2) * fsi_ws%head_gradient(2)\n'
 assert text.count(anchor+'   end if\n')==1;text=text.replace(anchor+'   end if\n',anchor,1)
 line='      fsi_ws%residual(NN) = fsi_ws%provider_water_content_increment(NN)*matrix_fraction(NN)*grid_dz(NN)/dt - state%kmean(NN) * fsi_ws%head_gradient(NN) + fsi_ws%sink(NN) - fsi_ws%source(NN) + root_sink_term(NN) \n'
 wrapped='      if (.not. single_typed_flux_volume67) then\n'+line+'      end if\n'
 assert text.count(wrapped)==1;text=text.replace(wrapped,line,1)
 return text.encode()
if __name__=='__main__':
 git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
 old=git('show',BASE+':'+PATH);new=git('show','HEAD:'+PATH)
 assert inverse(new)==old
 print(json.dumps(dict(status='EXACT_SOURCE_INVERSE_PASS',base=BASE,actual=git('rev-parse','HEAD').decode().strip(),old_sha256=hashlib.sha256(old).hexdigest(),all_nonselected_executed_rows_literal=True,default_B1_heat_source_changed=False)))
