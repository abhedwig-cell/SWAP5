"""Actual public application, fixed-origin books and own full-native cold/retry."""
import argparse,copy,datetime,json,pathlib,subprocess,sys,time,traceback,zipfile
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from app.soil_energy08 import original_project as public
from app.soil_energy08.transactions import EnergyColumn
from app.soil_energy08.protocol import frames
from tests.nomacro_energy08.audit import audit,ref

def native(path):
 with zipfile.ZipFile(path) as z:return {k:z.read(k) for k in public.host.CHECKPOINT_FILES}

def prescribed(case,t):
 knots=[]
 for line in (case/'zero95.tgs').read_text(encoding='cp1252').splitlines():
  fields=line.split()
  if len(fields)!=2:continue
  try:date=datetime.date.fromisoformat(fields[0]);value=F(fields[1])
  except ValueError:continue
  knots.append((F((date-datetime.date(1899,12,31)).days),value))
 assert len(knots)==3 and knots==sorted(knots) and knots[0][1]==knots[1][1]==1 and knots[2][1]==-1
 if t<=knots[0][0]:return knots[0][1]
 if t>=knots[-1][0]:return knots[-1][1]
 for (a,x),(b,y) in zip(knots,knots[1:]):
  if a<=t<=b:return x+(t-a)*(y-x)/(b-a)
 raise AssertionError('Unknown prescribed heat interval')

def physical(path,case):
 energy=audit(path);rows=list(frames(path));origin=rows[0][2];external=F(0);maxcell=maxprefix=maxclosed=F(0);heat_signs=set();maxheat=F(0)
 for t,dt,c,r in rows:
  n=len(c['dz']);assert n==34 and c['water_cp']==4.18 and c['gas_cp']==.001212 and c['reference']==0
  assert not any(c[k] for k in ['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active'])
  assert not any(c['gas_face']+c['water_in']+c['water_out']+c['contact']) and c['heat_into'][1]==0
  assert c['gas_source_t']==[8.]*n,'Explicit gas reservoir identity changed'
  residual=[]
  for i in range(n):
   change=F(c['dz'][i])*(F(c['water1'][i])-F(c['water0'][i]));port=F(c['water_face'][i])-F(c['water_face'][i+1])+F(c['water_in'][i])-F(c['water_out'][i])
   residual.append(10*(change-port))
   assert abs(F(c['gas_in'][i])-max(-change,F(0)))<=F(1,10**13) and abs(F(c['gas_out'][i])-max(change,F(0)))<=F(1,10**13),'Declared local displacement changed'
  assert max(map(abs,residual))<=F(1,10**12),'Public cell water budget'
  external+=10*(F(c['water_face'][0])-F(c['water_face'][-1])+sum(map(F,c['water_in']))-sum(map(F,c['water_out'])))
  prefix=10*sum(F(dz)*(F(w)-F(w0)) for dz,w,w0 in zip(c['dz'],c['water1'],origin['water0']))-external
  assert abs(prefix)<=F(1,10**12),'Public fixed-original-origin water budget'
  # Independent prescribed closed boundary: never treat reconstructed q(1)
  # as a balancing external source for the known zero atmospheric/bottom flux.
  closed=10*sum(F(dz)*(F(w)-F(w0)) for dz,w,w0 in zip(c['dz'],c['water1'],origin['water0']))
  assert abs(closed)<=F(1,10**12),'Actual prescribed closed-boundary water budget'
  maxclosed=max(maxclosed,abs(closed))
  wanted=prescribed(case,F(t))*F(dt)*F(216,25);difference=abs(F(c['heat_into'][0])-wanted)
  assert difference<=F(1,10**9),'Actual prescribed original heat/timing/sign/units differ'
  heat_signs.add((c['heat_into'][0]>0)-(c['heat_into'][0]<0));maxheat=max(maxheat,difference);maxcell=max(maxcell,max(map(abs,residual)));maxprefix=max(maxprefix,abs(prefix))
 return dict(status='PUBLIC_LOCAL_DISPLACEMENT_PHYSICAL_BOOKS_PASS',energy=energy,frames=len(rows),maximum_cell_mass_kg_m2=float(maxcell),maximum_fixed_original_origin_mass_kg_m2=float(maxprefix),maximum_independent_prescribed_closed_boundary_mass_kg_m2=float(maxclosed),maximum_prescribed_heat_difference_J_cm2=float(maxheat),actual_heat_signs=sorted(heat_signs),explicit_local_gas_reservoir=True,HeadCalc_private_F_not_observed_by_this_reader=True,whole_SWAP_energy_qualified=False)

def qualification(bundle,case,forcing,out):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');assert out.is_dir() and not any(out.iterdir())
 binding=public.identity(bundle,case,forcing);assert binding['build']['water_acceptance']['policy']=='energy-cell-stock-v1'
 built=json.loads((bundle/'BUILD.json').read_bytes())
 r=dict(status='BEFORE_PUBLIC102_APPLICATION',actual_execution_source=actor,actual_compile_source=built['actual_source'],binding=binding,events=[],child_processes=[],logical_public_model_calls=0,actual_model_child_processes=0,compiler_executions=0,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,universal_private_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 def save():(out/'RESULT102.json').write_text(json.dumps(r,indent=2)+'\n')
 def passed(name,result):r['events'].append(dict(name=name,result=result));save();print(name,'PASS',flush=True)
 original_popen=subprocess.Popen
 def observed_popen(*args,**kwargs):
  cmd=args[0] if args else kwargs['args'];cmd=list(map(str,cmd)) if not isinstance(cmd,str) else [cmd];name=pathlib.Path(cmd[0]).stem.lower();row=dict(argv=cmd,cwd=str(kwargs.get('cwd',pathlib.Path.cwd())),status='BEFORE_CHILD');r['child_processes'].append(row)
  if name in ['energy08-donor','day_kernel']:r['attempted_model_child_processes']=r.get('attempted_model_child_processes',0)+1
  save()
  try:p=original_popen(*args,**kwargs)
  except Exception as e:row.update(status='LAUNCH_FAILURE_NO_PROCESS',exception=type(e).__name__);save();raise
  if name in ['energy08-donor','day_kernel']:r['actual_model_child_processes']+=1
  if name in ['gfortran','gcc','ar']:r['compiler_executions']+=1
  row.update(pid=p.pid,status='STARTED');save();return p
 def execute(folder,days,**kwargs):
  r['logical_public_model_calls']+=1;save();public.run(bundle,case,forcing,folder,days,**kwargs)
 save();subprocess.Popen=observed_popen
 try:
  execute(out/'full',2);passed('complete_two_day_public_energy',physical(out/'full/original/energy08-trace.txt',case))
  assert set(r['events'][-1]['result']['actual_heat_signs'])>={-1,1}
  origin=out/'full/accepted-column-1-day-1.zip';before=H(origin.read_bytes())
  execute(out/'cold',2,restart=origin,restart_day=1)
  full=list(frames(out/'full/original/energy08-trace.txt'));cold=list(frames(out/'cold/original/energy08-trace.txt'));start=full[0][0]
  hot=[x for x in full if x[0]<start+1-1e-8];tail=[x for x in full if x[0]>=start+1-1e-8]
  assert tail==cold and native(out/'full/accepted-column-1-day-2.zip')==native(out/'cold/accepted-column-1-day-2.zip') and H(origin.read_bytes())==before
  lines=(out/'full/original/energy08-trace.txt').read_text().splitlines(keepends=True);cut=next(i for i,l in enumerate(lines) if l.startswith('ENERGY08_STEP') and float(l.split()[1])>=start+1-1e-8)
  combined=out/'HOT_COLD_FIXED_ORIGINAL_TRACE.txt';combined.write_text(''.join(lines[:cut])+(out/'cold/original/energy08-trace.txt').read_text())
  passed('whole_native_and_every_cold_request_result_exact_fixed_hot_origin',physical(combined,case))
  column=EnergyColumn(bundle,case,forcing,out/'transaction',origin=origin,day=1)
  r['logical_public_model_calls']+=1;save();proposal=column.prepare();payload=native(column.pending[1]);trace=list(frames(column.pending[1].parent/'original/energy08-trace.txt'));assert column.day==1 and H(origin.read_bytes())==before
  column.discard(proposal)
  try:column.accept(proposal)
  except ValueError:pass
  else:raise AssertionError('Consumed proposal accepted')
  r['logical_public_model_calls']+=1;save();retry=column.prepare();assert native(column.pending[1])==payload and list(frames(column.pending[1].parent/'original/energy08-trace.txt'))==trace
  accepted=column.accept(retry);assert native(accepted)==native(out/'full/accepted-column-1-day-2.zip') and column.day==2 and H(origin.read_bytes())==before
  passed('accepted_origin_discard_direct_retry_and_durable_accept_exact',True)
  altered=out/'forcing-control.dat';altered.write_bytes(forcing.read_bytes());control=EnergyColumn(bundle,case,altered,out/'forcing-control',origin=origin,day=1);altered.write_bytes(altered.read_bytes()+b'\n');count=len(r['child_processes'])
  try:control.prepare()
  except (ValueError,AssertionError):pass
  else:raise AssertionError('Changed forcing accepted')
  assert control.attempt==0 and len(r['child_processes'])==count and H(origin.read_bytes())==before
  passed('changed_forcing_refused_before_any_child',True)
  assert r['compiler_executions']==0 and git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain')
  r.update(status='PUBLIC102_APPLICATION_ENERGY_NATIVE_AND_OUTER_TRANSACTION_PASS_INTERNAL_CALLBACK_PENDING',logical_execution_days=5,distinct_calendar_days=2,internal_callback_rollback_qualified=False);save()
 except BaseException as e:r.update(status='PUBLIC102_ORIGINAL_APPLICATION_REFUSAL_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(out/'ORIGINAL_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
 finally:subprocess.Popen=original_popen
 print(json.dumps({k:r[k] for k in ['status','logical_public_model_calls','actual_model_child_processes','compiler_executions']}));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=pathlib.Path,required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();qualification(a.bundle.resolve(),a.case.resolve(),a.forcing.resolve(),a.output.resolve())
