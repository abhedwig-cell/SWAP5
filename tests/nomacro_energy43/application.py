"""Actual daily atmospheric phase application with explicit immutable association."""
import argparse,contextlib,hashlib,json,os,pathlib,re,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
from tests.nomacro_energy43.emit import emit
H=lambda b:hashlib.sha256(b).hexdigest()
def binding_for(bundle,case,forcing,association_work=None,provider=None):
 # Explicit raw-file/calendar binding: internal SWAP Rad may be unavailable.
 cfg=forcing.read_text().splitlines();assert cfg[0]=='ENERGY43_RADIATIVE_OPEN_PHASE_SOIL_V1'
 assert list(map(float,cfg[-2].split()))==[14000000.,25920000.,.8,.98,5.67e-8,432000.]
 text=(case/'swap.swp').read_text(encoding='cp1252')
 assert re.search(r'(?m)^\s*TSTART\s*=\s*2002-05-10',text) and re.search(r'(?m)^\s*TEND\s*=\s*2002-05-13',text)
 met=(case/'283.met').read_text(encoding='cp1252');assert 'Solar radiation (kJ m-2)' in met
 raw=[line.split(',') for line in met.splitlines()]
 rows=[r for r in raw if len(r)==12 and r[3]=='2002' and r[2]=='05' and r[1] in ['10','11','12']]
 assert len(rows)==3 and {r[1] for r in rows}=={'10','11','12'}
 assert all(float(r[4])*1000==14000000 and all(float(r[i])==0 for i in [5,6,9,11]) and float(r[10])==.25 for r in rows)
 meta=json.loads((bundle/'BUILD.json').read_bytes());producer=bundle/'producer-case'
 assert dict(inputs.inventory(producer))==meta['input_inventory']
 # Old compiled products retain their actual method/source actor. A later
 # reader or build recipe is not retroactively attached to that compilation.
 # Actual physical units and shared host/kernel dependencies stay literal.
 for p,sha in meta['sources'].items():
  b=subprocess.check_output(['git','cat-file','blob',meta['actual_source']+':'+p],cwd=ROOT)
  assert sha in (H(b),H(b.replace(b'\n',b'\r\n'))),p
  if p.endswith('.f90'):assert (ROOT/p).read_bytes().replace(b'\r\n',b'\n')==b,p
 for p,sha in meta['runtime_sources'].items():assert H((ROOT/p).read_bytes())==sha,p
 for n,sha in meta['generated'].items():assert H((bundle/n).read_bytes())==sha,n
 for n,sha in meta['objects'].items():assert H((bundle/n).read_bytes())==sha,n
 assert H(host.executable(bundle,'energy43-donor').read_bytes())==meta['donor_sha256']
 assert H(host.executable(bundle,'day_kernel').read_bytes())==meta['kernel_sha256'];host.validate_restart_publisher(bundle,meta['restart_publisher'])
 actual=dict(inputs.inventory(case));association=dict(kind='EXACT_PRODUCER_INPUTS',compiled_inputs=meta['input_inventory'],runtime_inputs=actual)
 if actual!=meta['input_inventory']:
  assert set(actual)==set(meta['input_inventory']) and {p for p in actual if actual[p]!=meta['input_inventory'][p]} <= {'swap.swp','283.met'}
  pattern=r'(  TSOILTB =\n)(.*?)(\* End of table)'
  def normalize(path):
   text=path.read_text(encoding='cp1252');m=re.search(pattern,text,re.S);assert m
   rows=[list(map(float,row.split())) for row in m[2].splitlines()];assert len(rows)==4 and all(len(row)==2 and 0<row[1]<=50 for row in rows)
   return text[:m.start(2)]+'EXPLICIT_RUNTIME_INITIAL_TEMPERATURE\n'+text[m.end(2):],[row[0] for row in rows]
  assert normalize(producer/'swap.swp')==normalize(case/'swap.swp')
  def numeric_weather(path):
   rows=[]
   for line in path.read_text(encoding='cp1252').splitlines():
    fields=line.split(',')
    rows.append([fields[0],*[float(x) for x in fields[1:]]] if len(fields)==12 and fields[0].startswith("'") else line)
   return rows
  assert numeric_weather(producer/'283.met')==numeric_weather(case/'283.met')

  assert association_work is not None
  provider=pathlib.Path(provider or meta['generation_provider_path']);assert H((provider/'PREPARED.json').read_bytes())==meta['generation_provider_prepared_sha256']
  with contextlib.redirect_stdout(__import__('io').StringIO()):source=emit(provider,case,association_work,meta['optimization'])
  assert source['generated_closure']==meta['generated_normalized_closure']
  association.update(kind='EXACT_NUMERICAL_SOURCE_RUNTIME_INITIAL_TEMPERATURE_OR_REAL_COLUMN_LEXICAL_ASSOCIATION',complete_numerical_source_sha256=source['generated_closure'],compiler_executions=0,production_model_executions=0)
 return dict(case=inputs.load(case,original_output=True).case,inputs=actual,compiled_producer_inputs=meta['input_inventory'],explicit_runtime_association=association,
  build=dict(restart_publisher=meta['restart_publisher'],original_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),donor_sha256=meta['donor_sha256'],kernel_sha256=meta['kernel_sha256']),energy_model='radiative-open-phase-original-water-soil-energy43-v1',forcing_sha256=H(forcing.read_bytes()))
def run(bundle,case,forcing,output,days,restart=None,restart_day=0,*,probe_late_day=0,probe_pending_day=0,probe_empty_heat_day=0,provider=None):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);identity=binding_for(bundle,case,forcing,output/'association-source-only',provider)
 (output/'BINDING.json').write_text(json.dumps(identity,indent=2)+'\n');origin=receipt=None
 if restart:
  origin=output/'origin';receipt=host.verify_checkpoint(restart,restart_day,identity,origin)
 env=dict(SWAP5_ENERGY08='1',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(forcing),SWAP5_ENERGY43_CONFIG=str(forcing),SWAP5_ENERGY43_BINDING=H(json.dumps(identity,sort_keys=True,separators=(',',':')).encode()),SWAP5_ENERGY43_PROBE_LATE_DAY=str(probe_late_day) if probe_late_day else '',SWAP5_ENERGY43_PROBE_PENDING_DAY=str(probe_pending_day) if probe_pending_day else '')
 env['SWAP5_ENERGY43_PROBE_EMPTY_HEAT_DAY']=str(probe_empty_heat_day) if probe_empty_heat_day else ''
 previous={k:os.environ.get(k) for k in env};os.environ.update(env);rows=[];start=time.monotonic()
 try:
  with contextlib.ExitStack() as stack:
   project=inputs.load(case,original_output=True)
   runner=host.DailyHost(stack,host.executable(bundle,'energy43-donor'),host.executable(bundle,'day_kernel'),case,output,[host.ColumnStart('original',restart_day,origin,receipt)],runtime=True,checkpoint_enabled=True,binding=identity,project=project)
   with (output/'daily.jsonl').open('w',encoding='utf8') as journal:
    for day in range(restart_day+1,days+1):
     row=runner.step(1,checkpoint=True);journal.write(json.dumps(row)+'\n');journal.flush();rows.append(row);assert row['committed'];assert time.monotonic()-start<180
   runner.close()
 except Exception as error:
  result=dict(status='ACTUAL_APPLICATION_FAILURE_NO_QUALIFICATION',error_type=type(error).__name__,error=str(error),accepted_days=len(rows),start_day=restart_day,end_day=days,actual_runtime_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),whole_SWAP_energy_qualified=False)
  (output/'EXECUTION.json').write_text(json.dumps(result,indent=2)+'\n');raise
 finally:
  for k,v in previous.items():
   if v is None:os.environ.pop(k,None)
   else:os.environ[k]=v
 result=dict(status='EXECUTED_INDEPENDENT_QUALIFICATION_PENDING',accepted_days=len(rows),start_day=restart_day,end_day=days,actual_runtime_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),binding_sha256=env['SWAP5_ENERGY43_BINDING'],wall_seconds=time.monotonic()-start,old_qualified_model_periods_repeated=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'EXECUTION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('bundle','case','forcing','output'):p.add_argument('--'+k,type=pathlib.Path,required=True)
 p.add_argument('--days',type=int,required=True);p.add_argument('--restart',type=pathlib.Path);p.add_argument('--restart-day',type=int,default=0);p.add_argument('--provider',type=pathlib.Path);a=p.parse_args();run(a.bundle,a.case,a.forcing,a.output,a.days,a.restart,a.restart_day,provider=a.provider)
