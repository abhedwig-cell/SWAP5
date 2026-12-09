"""Actual cold/rollback custody; inherit unchanged physical records exactly."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,zipfile
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy47 import application as model
from tests.nomacro_energy47.read_application import native,EX,stock,cells,fixed,skin,fields,full
from tests.nomacro_energy45.reference import exterior_without_skin,optical
from tests.nomacro_energy47.source import check
from app.soil_energy08.protocol import frames,read_request,read_result
H=lambda b:hashlib.sha256(b).hexdigest()

def files(path):
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None;m=json.loads(z.read('checkpoint.json'))
  for n,sha in m['files'].items():assert H(z.read(n))==sha
  return {n:z.read(n) for n in z.namelist() if n!='checkpoint.json'}

def blocks(path):
 with path.open() as lines:
  head=None;body=[];serial=0
  for line in lines:
   if line.startswith('PARENT47 '):
    if head is not None:yield head,''.join(body)
    head=line.split();body=[];serial+=1;assert len(head)==9 and int(head[3])==serial
   else:assert head is not None;body.append(line)
  if head is not None:yield head,''.join(body)

def inherit_parent_suffix(primary,other,first,last):
 expected=(q for q in blocks(primary) if first<=int(q[0][1])<=last);observed=blocks(other);count=0;hot=[]
 for h,b in observed:
  if h[2]=='1':hot.append((h,b));continue
  eh,eb=next(expected);assert h[:3]+h[4:]==eh[:3]+eh[4:] and b==eb;count+=1
 assert next(expected,None) is None
 return dict(actual_physical_parent_records_exact=count,only_worker_observer_serial_differs=True,production_or_reference_math_reexecuted=0),hot

def audit_hot(blocks):
 assert len(blocks)==2;report=[]
 with localcontext() as ctx:
  ctx.prec=100
  for head,body in blocks:
   assert head[1:3]==['2','1'] and head[4:6]==['0','T'];x=EX(float(head[6]));rows=iter(body.splitlines());at=next(rows).split();a=list(map(float,at[1:]));assert a[0]==10000000.;fw=next(rows).split();assert fw[0]=='FORCING' and fw[9:]==['T']*4;w=dict(zip(['radiation','air_contact','air_temperature','soil_contact','rain','rain_temperature','evaporation','runoff'],map(float,fw[1:9])));c=read_request(rows);b=next(rows).split();assert b[0]=='BARE';ts,air,rain,vapor,runoff,mass,sk,total=map(EX,map(float,b[1:]));q=read_request(rows);r=read_result(rows,len(c['dz']));assert next(rows,None) is None and q==fixed(c,w,ts) and r['produced'];cell=cells(q,r['temperature']);fresh=skin(c,w,list(map(EX,r['temperature'])),ts);af=fields(dict(atmosphere=a,bare_water=[w['rain'],w['rain_temperature'],w['evaporation'],w['runoff'],w['soil_contact']]));opt=optical(af,x);assert abs(EX(w['radiation'])-(sum(opt[:2])-opt[2])/10000)<=D('1e-9')/16
   delta=stock(c,c['water1'],r['temperature'])-stock(c,c['water0'],c['temperature0']);outer=exterior_without_skin(c,r['temperature'])+EX(w['radiation'])+EX(w['air_contact'])*(EX(w['air_temperature'])-ts)+EX(c['water_cp'])*EX(w['rain'])*EX(w['rain_temperature'])-EX(w['evaporation'])*(D(2501)+EX(1.819)*ts)-EX(c['water_cp'])*EX(w['runoff'])*ts;assert abs(fresh)<=D('1e-9') and abs(delta-outer)<=D('1e-9') and ts>x
   report.append(dict(actual_trial_C=str(x),actual_returned_skin_C=str(ts),max_cell_J_cm2=str(cell),full_linear_parent_J_cm2=str(delta-outer)))
 assert [q['actual_trial_C'] for q in report]==['0','50'];return report

def qualify(bundle,case,forcing,primary,full_result,cold,probe,output,saved_pending=None):
 scope=check();output.mkdir(exist_ok=False);result=json.loads(full_result.read_bytes());assert result['status']=='INDEPENDENT_100_DIGIT_ACTUAL_WATER_ALL_CELLS_ALL_OBSERVED_PARENTS_TRUE_EXTERIOR_FULL_ORIGIN_AND_NATIVE_PASS';pe=json.loads((primary/'EXECUTION.json').read_bytes());ce=json.loads((cold/'EXECUTION.json').read_bytes());re=json.loads((probe/'EXECUTION.json').read_bytes());assert pe['accepted_days']==2 and ce['start_day']==1 and ce['accepted_days']==1 and re['probe_step']==2 and re['accepted_days']==1 and pe['binding_sha256']==ce['binding_sha256']==re['binding_sha256'];assert (primary/'BINDING.json').read_bytes()==(cold/'BINDING.json').read_bytes()==(probe/'BINDING.json').read_bytes()
 assert files(cold/'accepted-column-1-day-2.zip')==files(primary/'accepted-column-1-day-2.zip');assert files(probe/'accepted-column-1-day-1.zip')==files(primary/'accepted-column-1-day-1.zip');cut=native(primary/'accepted-column-1-day-1.zip');data=list(frames(primary/'original/energy08-trace.txt'));day1=[r for r in data if r[0]<cut['clock']];day2=[r for r in data if r[0]>=cut['clock']];assert list(frames(cold/'original/energy08-trace.txt'))==day2 and list(frames(probe/'original/energy08-trace.txt'))==day1
 cold_parents,hot_cold=inherit_parent_suffix(primary/'original/energy47-parents.txt',cold/'original/energy47-parents.txt',cut['steps']+1,result['thermal_steps']);assert not hot_cold
 retry_parents,hot=inherit_parent_suffix(primary/'original/energy47-parents.txt',probe/'original/energy47-parents.txt',1,cut['steps']);hot_report=audit_hot(hot)
 before=(probe/'original/energy47-probe-before.bin').read_bytes();after=(probe/'original/energy47-probe-after.bin').read_bytes();assert before==after and len(before)>1000;assert (probe/'original/energy47-probe-result.txt').read_text().split()==['REAL_REFUSAL_AND_NO_RESTORE_RETRY_EXACT','2','4704','4504','2'];assert (probe/'original/energy47-steps.txt').read_bytes()==b''.join((primary/'original/energy47-steps.txt').read_bytes().splitlines(keepends=True)[:4*len(day1)])
 pending=output/'pending-native' if saved_pending is None else saved_pending;error=None
 if saved_pending is None:
  try:model.run(bundle,case,forcing,pending,2,primary/'accepted-column-1-day-1.zip',1,probe_pending_day=2)
  except Exception as e:error=dict(type=type(e).__name__,message=str(e))
 else:
  original=json.loads((pending/'EXECUTION.json').read_bytes());assert original['status']=='ACTUAL_NEW_WARM_BARE_APPLICATION_FAILURE_NO_QUALIFICATION'
  error=dict(type=original['error_type'],message=original['error'])
 assert error and json.loads((pending/'EXECUTION.json').read_bytes())['accepted_days']==0;assert not list(pending.glob('accepted-column-*.zip')) and not (pending/'original/macro.bin').exists() and not (pending/'original/energy08-trace.txt').exists();assert b'E47 native requires closed accepted day before opening writer' in (pending/'original/donor.stderr').read_bytes()
 record=dict(status='LOCAL_ACTUAL_WATER_TRUE_FULL_ENERGY_COMPLETE_NATIVE_COLD_AND_SAME_WORKER_REAL_REFUSAL_NO_RESTORE_RETRY_PASS',actual_reader_source=scope['actual_source'],actual_build_source=json.loads((bundle/'BUILD.json').read_bytes())['actual_source'],full_independent_result_sha256=H(full_result.read_bytes()),primary_days=2,primary_steps=result['thermal_steps'],max_cell_J_cm2=result['maximum_cell_J_cm2'],max_full_origin_prefix_J_cm2=result['maximum_full_origin_prefix_J_cm2'],all_observed_parent_full_physical_proof_inherited_by_exact_records=True,cold_parent_preservation=cold_parents,retry_parent_preservation=retry_parents,new_hot_parent_independent=hot_report,cold_complete_result_end_and_macro_bin_exact=True,all_published_accepted_pending_owner_cache_original_public_thermal_and_cursor_bytes_exact=True,snapshot_sha256=H(before),valid_retry_without_owned_restore_exact=True,pending_native_refused_before_opening_writer=dict(error=error,actual_thermal_steps=0),universal_private_water_crop_rollback_qualified=False,native_four_contexts_qualified=False,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',old_qualified_periods_repeated=0,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record));return record
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['bundle','case','forcing','primary','full-result','cold','probe','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();qualify(a.bundle,a.case,a.forcing,a.primary,a.full_result,a.cold,a.probe,a.output)
