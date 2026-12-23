"""Actual native cold/empty restore and post-soil compound refusal, same binary."""
import argparse,contextlib,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy37 import application as model
from tests.nomacro_energy37.read_application import read,native
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest()
def files(path):
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  return {n:z.read(n) for n in z.namelist() if n!='checkpoint.json'}
def empty_heat_probe(bundle,case,forcing,primary,output):
 from tests.nomacro_energy33.reference import Record,qualify as phase_qualify
 output.mkdir(exist_ok=False);checkpoint=primary/'accepted-column-1-day-2.zip';assert native(checkpoint)['phase']==[0.,0.,0.]
 folder=output/'refusal';error=None
 try:model.run(bundle,case,forcing,folder,3,checkpoint,2,probe_empty_heat_day=3)
 except Exception as e:error=dict(type=type(e).__name__,message=str(e))
 assert error and json.loads((folder/'EXECUTION.json').read_bytes())['accepted_days']==0
 assert not list(folder.glob('accepted-column-*.zip')) and not (folder/'original/macro.bin').exists() and not (folder/'original/energy08-trace.txt').exists()
 a=(folder/'original/energy37-empty-accepted-before.bin').read_bytes();b=(folder/'original/energy37-empty-accepted-after.bin').read_bytes();assert a==b
 packet=Record((folder/'original/energy37-phase-3.bin').read_bytes()).result();assert packet['status']!=0 and not packet['candidate_available']
 values=list(map(float,(folder/'original/energy37-phase-input-3.txt').read_text().split()));assert values==[2100.,-50.,50.,0.,0.,0.,0.,0.,0.,0.,1.,0.,.1]
 inp=dict(cp=2100.,tmin=-50.,tmax=50.,known=1,owner=1,liquid=0.,ice=0.,t=0.,tk=0,snow=0.,rain=0.,snow_t=0.,rain_t=0.,heat=1.,subl=0.,retention=.1,fk=1,fo=1,sk=1,rk=1)
 independent=phase_qualify(dict(name='actual-empty-dry-unreceivable-TEST-heat',status=packet['status'],input=inp),packet)
 retry=output/'retry';model.run(bundle,case,forcing,retry,4,checkpoint,2)
 for day in (3,4):assert files(retry/f'accepted-column-1-day-{day}.zip')==files(primary/f'accepted-column-1-day-{day}.zip')
 actual=list(frames(primary/'original/energy08-trace.txt'));clock=native(checkpoint)['clock'];assert list(frames(retry/'original/energy08-trace.txt'))==[r for r in actual if r[0]>=clock]
 with contextlib.redirect_stdout(io.StringIO()):read(retry,forcing,output/'RETRY_INDEPENDENT.json')
 result=dict(status='ACTUAL_EMPTY_DRY_HEAT_CANDIDATE_REFUSED_ACCEPTED_BYTES_EXACT_CLEAN_RETRY_EXACT',actual_parent_status=packet['status'],independent_parent=independent,accepted_bytes_sha256=H(a),new_public_native_opened=False,actual_thermal_steps=0,immutable_config_bytes_unchanged=True,explicit_TEST_candidate_not_physical_heat_change=True)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');return result

def qualify(bundle,case,forcing,primary,output):
 output.mkdir(exist_ok=False)
 with contextlib.redirect_stdout(io.StringIO()):full=read(primary,forcing,output/'FULL_INDEPENDENT.json')
 actual=list(frames(primary/'original/energy08-trace.txt'));cold={};retries={};negatives={}
 assert native(primary/'accepted-column-1-day-1.zip')['phase_temperature_available']
 assert native(primary/'accepted-column-1-day-1.zip')['phase'][0]>0
 assert not native(primary/'accepted-column-1-day-2.zip')['phase_temperature_available']
 assert not native(primary/'accepted-column-1-day-3.zip')['phase_temperature_available']
 for cut in [1,2,3]:
  checkpoint=primary/f'accepted-column-1-day-{cut}.zip';folder=output/f'cold-{cut}'
  model.run(bundle,case,forcing,folder,4,checkpoint,cut)
  clock=native(checkpoint)['clock'];expected=[r for r in actual if r[0]>=clock]
  assert list(frames(folder/'original/energy08-trace.txt'))==expected
  for day in range(cut+1,5):assert files(folder/f'accepted-column-1-day-{day}.zip')==files(primary/f'accepted-column-1-day-{day}.zip')
  with contextlib.redirect_stdout(io.StringIO()):cold[str(cut)]=read(folder,forcing,output/f'COLD_{cut}_INDEPENDENT.json')
 for day in [2,4]:
  checkpoint=primary/f'accepted-column-1-day-{day-1}.zip';folder=output/f'late-{day}';error=None
  try:model.run(bundle,case,forcing,folder,day,checkpoint,day-1,probe_late_day=day)
  except Exception as e:error=dict(type=type(e).__name__,message=str(e))
  assert error and json.loads((folder/'EXECUTION.json').read_bytes())['accepted_days']==0
  assert not list(folder.glob('accepted-column-*.zip')) and not (folder/'original/macro.bin').exists()
  before=(folder/'original/energy37-accepted-before.bin').read_bytes();after=(folder/'original/energy37-accepted-after.bin').read_bytes();assert before==after
  stderr=(folder/'original/donor.stderr').read_bytes();assert b'E37 late full daily/period energy refusal after actual thermal work' in stderr
  start=native(checkpoint)['clock'];end=start+1;expected=[r for r in actual if start<=r[0]<end];observed=list(frames(folder/'original/energy08-trace.txt'));assert observed==expected and observed
  negatives[str(day)]=dict(error=error,actual_completed_thermal_steps=len(observed),owned_accepted_bytes_unchanged=True,accepted_bytes_sha256=H(before),stderr_sha256=H(stderr),new_public_native_opened=False)
  retry=output/f'retry-{day}';model.run(bundle,case,forcing,retry,4,checkpoint,day-1)
  for j in range(day,5):assert files(retry/f'accepted-column-1-day-{j}.zip')==files(primary/f'accepted-column-1-day-{j}.zip')
  assert list(frames(retry/'original/energy08-trace.txt'))==[r for r in actual if r[0]>=start]
  with contextlib.redirect_stdout(io.StringIO()):retries[str(day)]=read(retry,forcing,output/f'RETRY_{day}_INDEPENDENT.json')
 folder=output/'pending-native';error=None
 try:model.run(bundle,case,forcing,folder,2,primary/'accepted-column-1-day-1.zip',1,probe_pending_day=2)
 except Exception as e:error=dict(type=type(e).__name__,message=str(e))
 assert error and not list(folder.glob('accepted-column-*.zip')) and not (folder/'original/macro.bin').exists() and not (folder/'original/energy08-trace.txt').exists()
 assert b'E37 native requires closed accepted day before opening writer' in (folder/'original/donor.stderr').read_bytes()
 empty=empty_heat_probe(bundle,case,forcing,primary,output/'empty-heat')
 r=dict(actual_empty_heat_refusal=empty,status='ACTUAL_OPEN_PHASE_WARM_SOIL_COLD_NATIVE_AND_POST_SOIL_COMPOUND_REFUSAL_LOCAL_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_build_source=json.loads((bundle/'BUILD.json').read_bytes())['actual_source'],new_primary_days=4,primary_steps=len(actual),cold_cut_steps={k:v['thermal_steps'] for k,v in cold.items()},maximum_cell_J_cm2=full['maximum_cell_J_cm2'],maximum_full_origin_prefix_J_cm2=full['maximum_full_origin_prefix_J_cm2'],complete_result_end_and_macro_bin_hot_cold_and_clean_worker_retry_exact=True,mixed_empty_and_refill_phase_availability_restored=True,actual_post_soil_owned_accepted_bytes_unchanged=True,actual_post_soil_refusals=negatives,pending_native_refusal=dict(error=error,new_public_native_opened=False,actual_thermal_steps=0),universal_private_water_crop_rollback_qualified=False,portable_science_qualified=False,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',old_qualified_periods_repeated=0,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));return r
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['bundle','case','forcing','primary','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();qualify(a.bundle,a.case,a.forcing,a.primary,a.output)
