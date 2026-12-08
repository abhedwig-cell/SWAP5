"""Independent original day2->3 stocks, source views and same-platform restart."""
import argparse,hashlib,importlib.util,json,os,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='ddf0016abd58355020553e1738301700d71d5428';H=lambda b:hashlib.sha256(b).hexdigest()
spec=importlib.util.spec_from_file_location('nextday_reader',ROOT/'tests/macro_window09/audit.py');reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
def git(*x):return subprocess.check_output(['git',*x],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'})
def audit(ev):
 expected=json.loads((ev/'SOURCE_EXPECTATION.json').read_text());reports={};states={};steps={};views={}
 for opt in ('O0','O2'):
  d=ev/(opt+'-run001');r=json.loads((d/'result.json').read_text());material=(d/'input/material.bin').read_bytes();files={p.name:reader.read_native(p,material)for p in d.glob('*.bin')};assert files==r['native_files'];states[opt]=files
  assert H((d/'original-2.bin').read_bytes())=='ebeb54396b4dd1166b0f57513892681864473058d90cf8ae5e4ef4d1b3445355'
  assert(d/'day.bin-initial.bin').read_bytes()==(d/'original-2.bin').read_bytes()and files['original-2.bin']['clock']==2
  steps[opt]=re.findall(r'NEXT13_STEP\s+([^\r\n]+)',r['runs']['primary']['stdout'])
  original_qualification=r['qualification'];complete=original_qualification=='LOCAL_NEXT_ORIGINAL_DAY_AND_OWN_COLD_PASS';balances={}
  if original_qualification=='PENDING':
   erratum=json.loads((ev/'OBSERVER_ERRATUM.json').read_text());assert opt=='O0'and erratum['case']==opt+'-run001'and H((ev/erratum['executed_control']).read_bytes())==erratum['executed_runner_sha256']
   assert all(c['executed_runner_sha256']==erratum['executed_runner_sha256']for c in r['runs'].values())and set(r['runs'])=={'primary','cold'};complete=True
  if complete:
   assert(d/'day.bin').read_bytes()==(d/'cold.bin').read_bytes()and files['day.bin']['clock']==3
   assert(d/'day.bin-checkpoint.bin').read_bytes()==(d/'cold.bin-initial.bin').read_bytes()
   assert 2.5<=files['day.bin-checkpoint.bin']['clock']<=2.502+64*2.502*2.220446049250313e-16
   for label,name in(('primary','day'),('cold','cold')):
    c=r['runs'][label];assert c['returncode']==0 and not c['censored']and c['seconds']<=20 and c['limit_seconds']==20 and c['deadline_includes_process_creation']
    rows=re.findall(r'NEXT13_INVENTORY\s+([^\r\n]+)',c['stdout']);assert len(rows)==1
    t,old,new,ins,outs,recorded=map(float,rows[0].split());x=files[name+'.bin-initial.bin']['stock_cm'];y=files[name+'.bin']['stock_cm'];res=y-x-ins+outs
    assert t==3 and abs(x-old)<=1e-10 and abs(y-new)<=1e-10 and abs(res)<=1e-9;balances[label]=dict(begin_cm=x,end_cm=y,in_cm=ins,out_cm=outs,independent_residual_cm=res)
   end=2
   for i,row in enumerate(steps[opt],1):
    v=list(map(float,row.split()));assert v[0]==i and v[1]==end and v[2]>end and v[2]-end<=.002+64*3*2.220446049250313e-16 and v[3]==0 and min(v[4:8])>=0 and abs(v[8])<=1e-9;end=v[2]
   assert end==3
   if 'outer_steps'in r:assert len(steps[opt])==r['outer_steps']
   initial=[list(map(float,row.split()))for row in re.findall(r'DAY11_SOURCE_DAY\s+([^\r\n]+)',r['runs']['primary']['stdout'])];assert len(initial)==1
   assert initial[0][0]==expected['completed_crop_days']and initial[0][1]==expected['DVS']and initial[0][2]==expected['daily_reference_ET_mm']
   windows=[initial[0][3:]]+[list(map(float,row.split()))for row in re.findall(r'NEXT13_SOURCE_WINDOW\s+([^\r\n]+)',r['runs']['primary']['stdout'])];views[opt]=windows
   source=expected['detailed_source_segments'];assert len(windows)==len(source)
   if 'source_windows'in r:assert len(windows)==r['source_windows']
   for(rate,start,stop),original in zip(windows,source):
    assert abs(rate-float(original['rate_cm_day']))<=1e-14 and abs(start-float(original['start']))<=1e-14 and abs(stop-float(original['end']))<=1e-14
   rain=sum(rate*(stop-start)for rate,start,stop in windows);assert abs(rain-float(expected['original_detailed_rain_cm']))<=1e-14
   if 'original_detailed_rain_cm'in r:assert r['original_detailed_rain_cm']==expected['original_detailed_rain_cm']
  else:
   assert r['qualification']in('CENSORED_NOT_QUALIFIED','REFUSED_NOT_QUALIFIED','COLD_CENSORED_NOT_QUALIFIED','COLD_REFUSED_NOT_QUALIFIED')
  reports[opt]=dict(qualification='INDEPENDENT_ORIGINAL_DAY_AND_OWN_COLD_PASS'if complete else original_qualification,original_result_qualification=original_qualification,original_observer_error_retained=original_qualification=='PENDING',complete=complete,actual_build_source_head=r['actual_build_source_head'],runs_seconds={k:v['seconds']for k,v in r['runs'].items()},observed_trace_rows=len(steps[opt]),native_files=files,balances=balances,source_daily_view=initial[0]if complete else None,source_windows=len(windows)if complete else None)
 # Entire source delta is additive bounded caller/test/evidence only.
 changed=git('diff','--name-status',BASE,'HEAD').decode().splitlines()
 assert all(line.startswith('A\t')and(line.split('\t')[1]=='app/hybrid_water/macro_nextday13.f90'or line.split('\t')[1].startswith(('tests/macro_nextday13/','integration/macro-nextday13/')))for line in changed),changed
 original=git('show',BASE+':app/hybrid_water/macro_wet12.f90').decode();current=git('show','HEAD:app/hybrid_water/macro_nextday13.f90').decode();inverse=json.loads((ev/'CALLER_INVERSE.json').read_text())
 for old,new in reversed(inverse['changes']):current=current.replace(new,old)
 assert current==original and not git('diff','--name-only',BASE,'HEAD','--','src/')
 image_rows=[row for opt in('O0','O2')for row in json.loads((ev/(opt+'-build001/result.json')).read_text())['compile']];names=sorted({row['source']for row in image_rows});packed=subprocess.check_output(['git','cat-file','--batch'],input=''.join('HEAD:'+p+'\n'for p in names).encode(),cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'});bodies={};offset=0
 for name in names:
  end=packed.index(b'\n',offset);header=packed[offset:end].split();assert len(header)==3 and header[1]==b'blob';size=int(header[2]);offset=end+1;bodies[name]=packed[offset:offset+size];offset+=size+1
 for row in image_rows:
  b=bodies[row['source']];assert row['source_sha256']in {H(b),H(b.replace(b'\n',b'\r\n'))}and row['command']['returncode']==0,row['source']
 exact=states['O0']==states['O2'];trace_exact=steps['O0']==steps['O2'];both=all(r['complete']for r in reports.values());qualified=both and exact and trace_exact and views['O0']==views['O2']
 result=dict(status='WINDOWS_O0_O2_NEXT_ORIGINAL_DAY_AND_OWN_COLD_PASS'if qualified else'NOT_QUALIFIED_RETAIN_ORIGINAL_OBSERVATIONS',period=[2,3],reports=reports,all_corresponding_native_files_exact=exact,all_step_rows_exact=trace_exact,exact_caller_inverse=True,production_source_files_literal=len(git('ls-tree','-r',BASE,'src/').splitlines()),all_compiled_source_images_verified=True,native_executions_in_audit=0,physics_and_budget_changes=False,native_limit_seconds=20,prior_period_replayed=False,canonically_admitted=False,Ubuntu='NOT_EXECUTED',MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
 (ev/'INDEPENDENT_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='reports'}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);audit(p.parse_args().evidence)
