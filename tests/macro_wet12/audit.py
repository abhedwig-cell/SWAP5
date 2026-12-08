"""Independent bounded wet-day native/trace/source/period checks, no model calls."""
import argparse,hashlib,importlib.util,json,os,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);a=p.parse_args();H=lambda b:hashlib.sha256(b).hexdigest();ev=a.evidence
spec=importlib.util.spec_from_file_location('wet12_native',ROOT/'tests/macro_window09/audit.py');reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
reports={};states={};step_traces={};views={}
for opt,case in [('O0','O0-cached'),('O2','O2-cached'),('uncached_O2','O2-route')]:
 d=ev/case;r=json.loads((d/'result.json').read_text());assert r['qualification']=='LOCAL_FULL_WET_DAY_AND_OWN_COLD_PASS'
 m=(d/'input/material.bin').read_bytes();states[opt]={x.name:reader.read_native(x,m)for x in d.glob('*.bin')}
 assert states[opt]['day.bin']['clock']==states[opt]['cold.bin']['clock']==2
 assert(d/'day.bin').read_bytes()==(d/'cold.bin').read_bytes()
 balances={}
 for label,name in [('primary','day'),('cold','cold')]:
  call=r['runs'][label];assert call['returncode']==0 and not call['censored']and call['seconds']<=20 and call['deadline_includes_process_creation']
  rows=re.findall(r'WET12_INVENTORY\s+([^\r\n]+)',call['stdout']);assert len(rows)==1
  end,before,after,ins,outs,recorded=map(float,rows[0].split());x=states[opt][name+'.bin-initial.bin']['stock_cm'];y=states[opt][name+'.bin']['stock_cm']
  assert abs(x-before)<=1e-10 and abs(y-after)<=1e-10
  residual=y-x-ins+outs;assert end==2 and abs(residual)<=1e-9;balances[label]=dict(begin_cm=x,end_cm=y,in_cm=ins,out_cm=outs,independent_residual_cm=residual)
 rows=re.findall(r'DAY11_INVENTORY\s+([^\r\n]+)',r['input_custody']['prefix_record']['stdout']);assert len(rows)==1
 t,first,join,pin,pout,recorded=map(float,rows[0].split());assert t==1.002 and abs(join-states[opt]['original-1.002.bin']['stock_cm'])<=1e-10
 residual=states[opt]['day.bin']['stock_cm']-first-pin-balances['primary']['in_cm']+pout+balances['primary']['out_cm'];assert abs(residual)<=1e-9
 step_traces[opt]=re.findall(r'WET12_STEP\s+([^\r\n]+)',r['runs']['primary']['stdout']);assert len(step_traces[opt])==505
 for row in step_traces[opt]:
  v=list(map(float,row.split()));assert v[3]==0 and min(v[4:8])>=0 and abs(v[8])<=1e-9
 initial=[list(map(float,row.split()))for row in re.findall(r'DAY11_SOURCE_DAY\s+([^\r\n]+)',r['runs']['primary']['stdout'])];assert initial
 assert all(v[0]==1 and v[1]==2/232 and abs(v[2]-.1314)<=1e-14 for v in initial)
 source=[v[3:]for v in initial]+[list(map(float,row.split()))for row in re.findall(r'WET12_SOURCE_WINDOW\s+([^\r\n]+)',r['runs']['primary']['stdout'])]
 views[opt]=source;assert len(source)==23
 rain=sum(rate*(min(2,end)-max(1,start))for rate,start,end in source);assert abs(rain-float(r['original_detailed_rain_cm']))<=1e-14
 reports[opt]=dict(qualification=r['qualification'],native_source=r['actual_build_source_head'],routes_seconds={k:v['seconds']for k,v in r['runs'].items()},source_windows=len(source),outer_steps=len(step_traces[opt]),
  balances=balances,full_day_independent_residual_cm=residual,detailed_rain_cm=rain,native_files=states[opt],
  observed_internal_rejection_rows=[row for row in step_traces[opt]if max(list(map(float,row.split()))[5:8])>0])
assert states['O0']==states['O2']==states['uncached_O2']
assert step_traces['O0']==step_traces['O2']==step_traces['uncached_O2']and views['O0']==views['O2']==views['uncached_O2']
original=json.loads((ev/'O0-route/result.json').read_text());assert original['qualification']=='CENSORED_NOT_QUALIFIED'and original['runs']['primary']['censored']
trace=re.findall(r'WET12_STEP\s+([^\r\n]+)',original['runs']['primary']['stdout']);assert trace==step_traces['O0'][:len(trace)]
for name,row in original['native_files'].items():assert row==states['O0'][name]
assert original['cold_route']=='NOT_EXECUTED_AFTER_UNSUCCESSFUL_PRIMARY'
env={**os.environ,'GIT_NO_LAZY_FETCH':'1'};rows=[row for opt in ('O0','O2')for row in json.loads((ev/(opt+'-build004')/'result.json').read_text())['compile']];paths=sorted({r['source']for r in rows})
def batch(ref,names):
 packed=subprocess.check_output(['git','cat-file','--batch'],input=''.join(ref+':'+p+'\n'for p in names).encode(),env=env,cwd=ROOT);bodies={};offset=0
 for path in names:
  end=packed.index(b'\n',offset);head=packed[offset:end].split();assert len(head)==3 and head[1]==b'blob';n=int(head[2]);offset=end+1;bodies[path]=packed[offset:offset+n];offset+=n+1
 return bodies
bodies=batch('HEAD',paths);baseline=batch('87bbaa08129b64f9c419c3180a654b6a07d45069',[p for p in paths if p!='app/hybrid_water/macro_wet12.f90'])
for row in rows:
 b=bodies[row['source']];assert row['source_sha256']in {H(b),H(b.replace(b'\n',b'\r\n'))},row['source']
 if row['source']!='app/hybrid_water/macro_wet12.f90':assert baseline[row['source']]==b
assert not subprocess.check_output(['git','diff','--name-only','87bbaa08129b64f9c419c3180a654b6a07d45069','HEAD','--','src/'],env=env,cwd=ROOT)
result=dict(status='WINDOWS_O0_O2_FULL_ORIGINAL_WET_DAY_AND_OWN_NATIVE_RESTART_PASS',period=[1,2],native_primary_period=[1.002,2],source_prefix_replayed=False,
 all_complete_O0_O2_and_original_uncached_O2_native_images_exact=True,all505_step_rows_and23_original_source_windows_exact=True,
 original_O0_uncached_censor_retained_not_PASS=True,original_O0_observed_prefix_rows_exact=len(trace),original_O0_wait_timeout_seconds=20,original_O0_measured_launch_wait_cleanup_seconds=original['runs']['primary']['seconds'],
 cached_deadline_includes_process_creation=True,solver_physics_and_budgets_unchanged=True,production_source_base='87bbaa08129b64f9c419c3180a654b6a07d45069',all290_compiled_current_source_images_verified=True,
 reports=reports,native_limit_seconds=20,canonically_admitted=False,Ubuntu='NOT_EXECUTED',MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',model_executions_in_this_audit=0)
(ev/'INDEPENDENT_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='reports'}))
