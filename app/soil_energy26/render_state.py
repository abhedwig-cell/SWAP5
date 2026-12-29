"""Checked additive event-state fork; old public interfaces remain literal."""
import subprocess
from pathlib import Path
from app.soil_energy24.render_original import transform
ROOT=Path(__file__).resolve().parents[2];BASE='ea434fb4c107e5c4c4556e8847ca5a7feaa212d2'
DECLARATIONS='''
 integer,parameter,public::E26_EXPORT=2605,EXPORT26_LIQUID=1,EXPORT26_CAPACITY=1,EXPORT26_HARVEST=2
 type,public::canopy_export26_trial
  integer::kind=0,policy=0,generation=-1,heat_sequence=-1,epoch=-1
  real(real64)::time=0d0,stock0=0d0,stock_seen=0d0,loss=0d0,temperature=0d0,heat=0d0
  logical::delayed=.false.
 end type
 integer,save::export_policy26=0,export_generation26=0,export_epoch26=0
 logical,save::export_pending26=.false.
 type(canopy_export26_trial),save::staged_export26=canopy_export26_trial()
 public::configure_export26,bind_export_stock26,prepare_export26,commit_export26,stage_export26,finish_export26,snapshot_export26
 public::configure_export_model26,bind_native_export26,validate_export_stock26,peek_export26
'''
def render():
 old=subprocess.check_output(['git','cat-file','blob',BASE+':app/soil_energy24/canopy_state.f90'],cwd=ROOT);api=(Path(__file__).with_name('export_api.inc')).read_bytes().replace(b'\r\n',b'\n').decode();anchor=' public::configure_state24,observe_inventory24,inventory24,commit_inventory24,checkpoint_state24\n'
 pairs=[('use iso_fortran_env,only:real64','use iso_fortran_env,only:real64,real128',1),(anchor,anchor+DECLARATIONS,1),('  if(any(.not.ieee_is_finite(range))','  if(export_pending26)return\n  if(any(.not.ieee_is_finite(range))',1),('  if(pending)return','  if(export_pending26)return\n  if(pending)return',2),('  if(.not.pending.or..not.configured.or..not.initialized)return','  if(export_pending26)return\n  if(.not.pending.or..not.configured.or..not.initialized)return',2),('  bounds=range;configured=.true.;status=0','  if(.not.configured.or.any(bounds/=range))export_epoch26=export_epoch26+1\n  bounds=range;configured=.true.;status=0',1),('   accepted_temperature=candidate;initialized=.true.;stock_known=.false.;status=0','   accepted_temperature=candidate;initialized=.true.;stock_known=.false.;status=0\n   export_epoch26=export_epoch26+1',1),('end module\n',api+'\nend module\n',1)]
 body,identity=transform(old,pairs,'New explicit standing-canopy LIQUID_EXPORT event policy, separate immediate capacity and deferred observed harvest reset; old E24 API bodies and numeric statements preserved with pending-event guards')
 identity.update(base=BASE,original_path='app/soil_energy24/canopy_state.f90',new_public_types_only=['canopy_export26_trial'],old_public_interfaces_and_numerical_bodies_literal=True,full_application_or_event_energy_qualified=False)
 return body,identity
if __name__=='__main__':
 body,identity=render();Path(__file__).with_name('canopy_state.f90').write_bytes(body);print(identity['generated_sha256'])
