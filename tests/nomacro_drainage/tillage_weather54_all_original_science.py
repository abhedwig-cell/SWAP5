"""Observe original-only component probes; never claim coupled original periods."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,math,sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage49_depths import depths
from active_tillage43 import table
from tillage_weather54_original_archive_science import audit as first_six
H=lambda raw:hashlib.sha256(raw).hexdigest()
SPECS=[
 ('TILLAGE54_WIDER34_INPUTS_68_ORIGINAL_COMPONENT_WITNESSES_RAW_V6','tillage54-wider34-original-v1',68,0),
 ('TILLAGE54_FOUR_ORIGINAL_INTERIOR_ACCEPTANCES_IMPORT_FAILURE_AND_CURRENT_CONTROLLER_CODE_RAW_V10','tillage54-interior-original-v1',4,0),
 ('TILLAGE54_FOUR_CURRENT_INLINE_INTERIOR_NATIVE_PUBLIC_CONTEXTS_AND_ORIGINAL_WITNESSES_RAW_V17','tillage54-inline-interior-original-v1',4,0),
 ('TILLAGE54_FOUR_INTERIOR_CURRENT_CONTEXTS_AND_ORIGINAL_OPTIONAL_WEATHER_DEFAULTS_RAW_V12','tillage54-effective-weather-original-v1',4,14)]

def density_laws(store,prefix,inventory):
 for name,digest in inventory.items():assert H(store.get(prefix+'/'+name))==digest
 body=store.get(prefix+'/swap.swp').decode('cp1252');events=table(body,'DATE_TILLAGE');mapping=depths(table(body,'ISUBLAY'),events)
 stdout=store.get(prefix+'/original.stdout');lines=[v.split() for v in stdout.decode().splitlines()]
 assert b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in stdout
 init=next(v for v in lines if v and v[0]=='DEPTH49_INITIALIZED')
 assert (int(init[1]),int(init[2]),float(init[4]))==(mapping['maximum_horizon'],mapping['maximum_compartment'],mapping['maximum_depth'])
 grid=[v for v in lines if v and v[0]=='DEPTH49_GRID'];assert len(grid)==len(mapping['cells'])
 for row,(_,bottom,horizon) in zip(grid,mapping['cells']):assert int(row[2])==horizon and float(row[3])==-bottom
 event=-1;checks=0
 for row in lines:
  if not row:continue
  if row[0]=='DEPTH49_EVENT':event=int(row[1])-1;assert event in range(len(events))
  elif row[0]=='DEPTH49_DENSITY':
   horizon=int(row[1]);before,after=float(row[2]),float(row[4]);assert math.isfinite(before) and math.isfinite(after)
   # Original Till never uses the printed target of an unaffected horizon.
   # Keep that diagnostic token literal, including uninitialized target output.
   if horizon<=mapping['event_horizons'][event]:
    target=float(row[3]);assert math.isfinite(target)
    expected=before-float(events[event]['I_TILLAGE'])*(before-target)
   else:expected=before
   assert abs(after-expected)<1e-12;checks+=1
 assert checks==35;return stdout,checks

def audit(data):
 proof=GitArchiveSource(R,data);initial=first_six(proof);accepted=[];refused=[];density=0
 with ExitStack() as original_stack:
  original=Archive(proof,'TILLAGE49_REAL_ORIGINAL_INTERIOR_DEPTH_COMPONENT_DISCOVERY_RAW_V1',original_stack)
  for stem,label,yes,no in SPECS:
   with ExitStack() as stack:
    store=Archive(proof,stem,stack);q=json.loads(store.get('evidence/'+label+'/RESULT.json'))
    assert q['original_dynamic_model_days']==q['compiler_executions']==0 and q['full_crop_RDSDOR_reader_exercised'] is False
    assert q['accepted_original_component_initializations']==yes and q['original_density_observations']==35*yes
    naccepted=nrefused=0
    for row in q['records']:
     opt,case=row['optimization'],row['mode'];prefix='evidence/'+label+'/'+opt+'-'+case
     assert not row['component_censored'] and row['actual_original_binary_producer']=='ff73aab35aaba5b43a6caad8d627e259248af1c9'
     producer='work/tillage49-original-depth-discovery-'+opt+'-v1/'
     assert H(original.get(producer+'depth49.exe'))==row['actual_original_binary_sha256']
     assert H(original.get(producer+'BUILD.json'))==row['actual_original_BUILD_sha256']
     for name,digest in row['input_inventory'].items():assert H(store.get(prefix+'/'+name))==digest
     stdout,stderr=store.get(prefix+'/original.stdout'),store.get(prefix+'/original.stderr')
     assert H(stdout)==row['stdout_sha256'] and H(stderr)==row['stderr_sha256']
     item=dict(optimization=opt,case=case,actual_original_binary_producer=row['actual_original_binary_producer'],actual_original_binary_sha256=row['actual_original_binary_sha256'],actual_original_BUILD_sha256=row['actual_original_BUILD_sha256'],stdout_sha256=H(stdout),stderr_sha256=H(stderr))
     if row['original_reader_accepted']:
      assert row['original_returncode']==0 and row['error'] is None
      observed,checks=density_laws(store,prefix,row['input_inventory']);assert observed==stdout and checks==row['original_density_observations']==35
      accepted.append(dict(**item,density_law_checks=checks));density+=checks;naccepted+=1
     else:
      assert label=='tillage54-effective-weather-original-v1' and case not in ['etref-missing-detail','hourly-missing-rain']
      assert b'DEPTH49_INITIALIZED' not in stdout and row['original_density_observations']==0
      refused.append(dict(**item,role='GENUINE_ORIGINAL_INPUT_REFUSAL_NOT_ACCEPTANCE_BY_RETURN_CODE'));nrefused+=1
    assert (naccepted,nrefused)==(yes,no)
 assert len(accepted)==80 and len(refused)==14 and density==2800
 return dict(status='EIGHTY_SIX_ORIGINAL_READSWAP_TILL_COMPONENT_ACCEPTANCES_3010_DENSITY_LAWS_AND_FOURTEEN_INPUT_REFUSALS_INDEPENDENT_ARCHIVED_PASS',data=data,initial_six=initial,additional_accepted=accepted,original_input_refusals=refused,accepted_original_component_initializations=86,original_density_observations=3010,full_crop_RDSDOR_reader_qualified=False,original_dynamic_model_days=0,compiler_executions=0,model_executions=0,excluded_tillage9_model_periods=0,canonical_admission=False)

if __name__=='__main__':
 q=audit(sys.argv[1]);Path(sys.argv[2]).write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'])
