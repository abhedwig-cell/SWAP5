"""Actual atmospheric phase/contact native continuity and real refusal controls."""
import argparse,contextlib,hashlib,io,json,os,pathlib,struct,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy30 import application as model
from tests.nomacro_energy30.read_application import read,native
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest()
def files(p):
 with zipfile.ZipFile(p) as z:return {n:z.read(n) for n in ('result.end','macro.bin')}
def qualify(bundle,case,forcing,pilot,primary,output,cold1=None,cold2=None):
 output.mkdir(exist_ok=False)
 with contextlib.redirect_stdout(io.StringIO()):full=read(primary,forcing,output/'FULL_INDEPENDENT.json')
 actual=list(frames(primary/'original/energy08-trace.txt'));water=list(frames(pilot/'original/energy08-trace.txt'));assert len(actual)==len(water)
 for x,y in zip(water,actual):
  assert x[:2]==y[:2] and x[2]['contact'][1]==y[2]['contact'][1]==0 and x[2]['contact_t'][0]==y[2]['contact_t'][0]==0
  assert {k:v for k,v in x[2].items() if k not in ('temperature0','contact','contact_t')}=={k:v for k,v in y[2].items() if k not in ('temperature0','contact','contact_t')}
 cold_reports={}
 for cut,existing in [(1,cold1),(2,cold2)]:
  cp=primary/f'accepted-column-1-day-{cut}.zip';folder=existing or output/('cold-after'+str(cut))
  if existing is None:model.run(bundle,case,forcing,folder,4,cp,cut)
  with contextlib.redirect_stdout(io.StringIO()):cold_reports[str(cut)]=read(folder,forcing,output/f'COLD_AFTER{cut}_INDEPENDENT.json')
  clock=native(cp)['clock'];assert list(frames(folder/'original/energy08-trace.txt'))==[r for r in actual if r[0]>=clock]
  for day in range(cut+1,5):assert files(cp.parent/f'accepted-column-1-day-{day}.zip')==files(folder/f'accepted-column-1-day-{day}.zip')
 assert native(primary/'accepted-column-1-day-2.zip')['liquid']==.2
 first=primary/'accepted-column-1-day-1.zip';third=primary/'accepted-column-1-day-3.zip';negatives={};retries={}
 for day,cp in [(2,first),(4,third)]:
  folder=output/f'late-day{day}';error=None
  try:model.run(bundle,case,forcing,folder,day,cp,day-1,probe_late_day=day)
  except Exception as e:error=dict(type=type(e).__name__,message=str(e))
  assert error and not list(folder.glob('accepted-column-*.zip'))
  owner=files(cp)['macro.bin'];owner=owner[owner.index(b'S5SE3001'):]
  assert (folder/'original/energy30-accepted-before.bin').read_bytes()==(folder/'original/energy30-accepted-after.bin').read_bytes()==owner
  stderr=(folder/'original/donor.stderr').read_bytes();assert b'E30 late Snow caloric refusal after actual thermal work' in stderr
  observed=list(frames(folder/'original/energy08-trace.txt'));clock=native(cp)['clock'];expected=[r for r in actual if clock<=r[0]<clock+1];assert observed==expected and observed
  negatives['late-day'+str(day)]=dict(**error,completed_thermal_steps=len(observed),accepted_owner_exact=True,stderr_sha256=H(stderr))
  retry=output/f'clean-retry-day{day}';model.run(bundle,case,forcing,retry,day,cp,day-1)
  assert files(retry/f'accepted-column-1-day-{day}.zip')==files(primary/f'accepted-column-1-day-{day}.zip')
  assert list(frames(retry/'original/energy08-trace.txt'))==expected
  with contextlib.redirect_stdout(io.StringIO()):retries[str(day)]=read(retry,forcing,output/f'RETRY_DAY{day}_INDEPENDENT.json')
 original=forcing.read_text()
 for label,old,new,last_good in [('wrong-heat','1 42000 -2 0 1 1 1 0','1 42001 -2 0 1 1 1 0',0),('unknown-snow-donor','1 42000 -2 0 1 1 1 0','1 42000 -2 0 1 0 1 0',0),('unknown-rain-donor','2 0 0 2 1 1 1 20','2 0 0 2 1 1 0 20',1),('unknown-sublimation-heat','4 2834580 0 0 1 1 1 0','4 2834580 0 0 0 1 1 0',3)]:
  assert original.count(old)==1;config=output/(label+'.dat');config.write_text(original.replace(old,new),encoding='ascii',newline='\n');folder=output/label;error=None
  try:model.run(bundle,case,config,folder,4)
  except Exception as e:error=dict(type=type(e).__name__,message=str(e))
  assert error;execution=json.loads((folder/'EXECUTION.json').read_bytes());assert execution['accepted_days']==last_good
  assert not (folder/f'accepted-column-1-day-{last_good+1}.zip').exists()
  observed=list(frames(folder/'original/energy08-trace.txt'));last_clock=native(primary/f'accepted-column-1-day-{last_good+1}.zip')['clock'];assert observed==[r for r in actual if r[0]<last_clock]
  stderr=(folder/'original/donor.stderr').read_bytes();assert b'E30 late Snow caloric refusal after actual thermal work' in stderr
  negatives[label]=dict(**error,last_accepted_day=last_good,completed_thermal_steps=len(observed),stderr_sha256=H(stderr))
 folder=output/'pending-native';error=None
 try:model.run(bundle,case,forcing,folder,2,first,1,probe_pending_day=2)
 except Exception as e:error=dict(type=type(e).__name__,message=str(e))
 assert error and not list(folder.glob('accepted-column-*.zip')) and not (folder/'original/macro.bin').exists() and not (folder/'original/energy08-trace.txt').exists()
 assert b'E30 native requires accepted closed day before opening writer' in (folder/'original/donor.stderr').read_bytes();negatives['pending-native']=dict(**error,public_native_opened=False,actual_thermal_steps=0)
 # Actual coherent native fields are decoded and seeded, rather than merely
 # presenting a bad outer ZIP manifest. Include nonzero retained liquid.
 identity=model.binding_for(bundle,case,forcing,output/'native-association-source-only');assert identity==json.loads((primary/'BINDING.json').read_bytes())
 binding=H(json.dumps(identity,sort_keys=True,separators=(',',':')).encode());cp=primary/'accepted-column-1-day-2.zip';origin=output/'native-origin';receipt=model.host.verify_checkpoint(cp,2,identity,origin);bad={}
 expected={'legacy-magic':'Foreign nonmacro checkpoint','foreign-binding':'E30 foreign native owner','physical-snapshot':'E30 imported physical soil mismatch','retained-liquid':'E30 imported physical clock/Snow mismatch','period-ledger':'E30 imported whole period ledger','trailing':'Trailing nonmacro checkpoint bytes'}
 for label,message in expected.items():
  folder=output/('native-'+label);project=model.inputs.load(case,original_output=True);model.host.prepare_column(case,folder,model.host.ColumnStart('original',2,origin,receipt),True,True,project)
  body=bytearray((folder/'macro-origin.bin').read_bytes());i=body.index(b'S5SE3001')
  if label=='legacy-magic':body[:8]=b'S5EW2901'
  elif label=='foreign-binding':body[i+8]=ord('0') if body[i+8]!=ord('0') else ord('1')
  elif label=='physical-snapshot':body[i+176+7]^=1
  elif label=='retained-liquid':struct.pack_into('<d',body,i+104,.1)
  elif label=='period-ledger':body[i+112+2*16+14]^=1
  else:body+=b'X'
  (folder/'macro-origin.bin').write_bytes(body)
  env=dict(os.environ,SWAP5_ENERGY08='1',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(forcing),SWAP5_ENERGY30_CONFIG=str(forcing),SWAP5_ENERGY30_BINDING=binding,SWAP5_ENERGY30_PROBE_LATE_DAY='',SWAP5_ENERGY30_PROBE_PENDING_DAY='')
  q=subprocess.run([str(model.host.executable(bundle,'energy30-donor')),'./swap.swp'],cwd=folder,env=env,input=b'0\n',capture_output=True,timeout=60)
  (folder/'donor.stdout').write_bytes(q.stdout);(folder/'donor.stderr').write_bytes(q.stderr)
  assert q.returncode!=0 and message.encode() in q.stderr and b'HYBRID_READY' not in q.stdout and not (folder/'energy08-trace.txt').exists(),(label,q.stderr)
  bad[label]=dict(expected_refusal=message,returncode=q.returncode,raw_native_sha256=H(body),actual_thermal_steps=0)
 result=dict(status='BOUNDED_ATMOSPHERIC_PHASE_RAIN_CONTACT_NATIVE_AND_REAL_REFUSAL_LOCAL_FEEDBACK_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_build_source=json.loads((bundle/'BUILD.json').read_bytes())['actual_source'],new_primary_days=4,primary_steps=len(actual),actual_pilot_joint_water_event_packets_identical=len(actual),cold_cut_steps={k:r['thermal_steps'] for k,r in cold_reports.items()},maximum_cell_J_cm2=full['maximum_cell_J_cm2'],maximum_full_period_J_cm2=full['maximum_full_period_J_cm2'],full_result_end_and_macro_bin_hot_cold_and_clean_retry_exact=True,nonzero_liquid_restored_and_sublimation_continued=True,owned_accepted_bytes_unchanged_on_actual_rain_contact_and_sublimation_late_refusals=True,negative_controls=negatives,native_decoder_controls=bad,universal_private_water_crop_rollback_qualified=False,portable_science_qualified=False,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',old_qualified_periods_repeated=0,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('bundle','case','forcing','pilot','primary','output'):p.add_argument('--'+k,type=pathlib.Path,required=True)
 for k in ('cold1','cold2'):p.add_argument('--'+k,type=pathlib.Path)
 a=p.parse_args();qualify(a.bundle,a.case,a.forcing,a.pilot,a.primary,a.output,a.cold1,a.cold2)
