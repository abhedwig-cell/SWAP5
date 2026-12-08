"""One original day2->3 from its own Windows state; total20s per native route."""
import argparse,hashlib,importlib.util,io,json,os,re,subprocess,sys,time,zipfile
from datetime import date
from decimal import Decimal,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from macro_day11 import prepare_day
H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--prepared',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
build=json.loads(a.build.read_text());assert build['build_complete'];exe=Path(build['executable']);assert H(exe.read_bytes())==build['executable_sha256']
out=a.output;out.mkdir(parents=True,exist_ok=False);m=prepare_day(a.prepared/'case',json.loads((a.prepared/'declaration.json').read_text()),out/'input')
env={**os.environ,'GIT_NO_LAZY_FETCH':'1','PYTHONDONTWRITEBYTECODE':'1','PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH','')}
commit='ddf0016abd58355020553e1738301700d71d5428';raw=subprocess.check_output(['git','show',commit+':integration/macro-wet12/CACHED_RAW.zip'],env=env,cwd=ROOT)
assert H(raw)=='9bbf1d0fc4a1ae5b4fe3d0f52aee071685672add29caddd1a1cecdf30ca2e583'
with zipfile.ZipFile(io.BytesIO(raw))as z:
 rows={r['path']:r for r in json.loads(z.read('manifest.json'))['files']}
 def body(name):
  r=rows[name];b=z.read(r['member']);assert H(b)==r['sha256']and len(b)==r['bytes'];return b
 initial=body('O0-cached/day.bin');material=body('O0-build004/input/material.bin');prior=json.loads(body('O0-cached/result.json'));assert material==m.material_packet and H(initial)=='ebeb54396b4dd1166b0f57513892681864473058d90cf8ae5e4ef4d1b3445355'
(out/'original-2.bin').write_bytes(initial)
runs={};r=dict(qualification='PENDING',platform='Windows',actual_build_source_head=build['source_head'],compiler_sha256=build['compiler_sha256'],optimization=build['optimization'],executable_sha256=H(exe.read_bytes()),input_custody=dict(commit=commit,archive_sha256=H(raw),member=rows['O0-cached/day.bin'],original_qualified_run=prior['actual_build_source_head']),period=[2,3],runs=runs,native_limit_seconds=20,prior_period_replayed=False,canonically_admitted=False,Ubuntu='NOT_EXECUTED',MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
spec=importlib.util.spec_from_file_location('next13_native',ROOT/'tests/macro_window09/audit.py');reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
def persist():
 r['native_files']={p.name:reader.read_native(p,material)for p in out.glob('*.bin')};(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
def run(label,input,output):
 argv=[str(exe),'day',str(out/'input'),str(input),str(output),str(m.material_id)];start=time.monotonic();q=subprocess.Popen(argv,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 try:
  stdout,stderr=q.communicate(timeout=max(0,20-(time.monotonic()-start)));call=dict(argv=argv,returncode=q.returncode,stdout=stdout.decode(errors='replace'),stderr=stderr.decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=20,censored=False)
 except subprocess.TimeoutExpired:
  q.kill();stdout,stderr=q.communicate();call=dict(argv=argv,returncode=None,stdout=stdout.decode(errors='replace'),stderr=stderr.decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=20,censored=True)
 call.update(deadline_includes_process_creation=True,executed_runner_sha256=H(Path(__file__).read_bytes()));runs[label]=call;persist();return call['returncode']==0 and not call['censored']and call['seconds']<=20
persist();success=run('primary',out/'original-2.bin',out/'day.bin')
if not success:
 r.update(qualification='CENSORED_NOT_QUALIFIED'if runs['primary']['censored']else'REFUSED_NOT_QUALIFIED',attempt_observed=True,cold_route='NOT_EXECUTED_AFTER_UNSUCCESSFUL_PRIMARY',accepted_trace_rows=re.findall(r'NEXT13_STEP\s+([^\r\n]+)',runs['primary']['stdout']));persist();print(json.dumps(dict(qualification=r['qualification'],native_seconds=runs['primary']['seconds'],observed_rows=len(r['accepted_trace_rows']))));sys.exit(0)
assert r['native_files']['day.bin']['clock']==3 and 2.5<=r['native_files']['day.bin-checkpoint.bin']['clock']<3
success=run('cold',out/'day.bin-checkpoint.bin',out/'cold.bin')
if not success:
 r.update(qualification='COLD_CENSORED_NOT_QUALIFIED'if runs['cold']['censored']else'COLD_REFUSED_NOT_QUALIFIED');persist();print(json.dumps(dict(qualification=r['qualification'])));sys.exit(0)
assert(out/'day.bin').read_bytes()==(out/'cold.bin').read_bytes()
balances={}
for name,label in [('day','primary'),('cold','cold')]:
 rows=re.findall(r'NEXT13_INVENTORY\s+([^\r\n]+)',runs[label]['stdout']);assert len(rows)==1
 t,before,after,ins,outs,recorded=map(float,rows[0].split());x=r['native_files'][name+'.bin-initial.bin']['stock_cm'];y=r['native_files'][name+'.bin']['stock_cm'];res=y-x-ins+outs
 assert t==3 and abs(x-before)<=1e-10 and abs(y-after)<=1e-10 and abs(res)<=1e-9;balances[label]=dict(start_stock_cm=x,end_stock_cm=y,in_cm=ins,out_cm=outs,independent_residual_cm=res)
views=[list(map(float,row.split()))for row in re.findall(r'DAY11_SOURCE_DAY\s+([^\r\n]+)',runs['primary']['stdout'])]
lcc=int(re.search(r'(?mi)^\s*LCC\s*=\s*(\d+)',(out/'input/sources/wintcer1.crp').read_text()).group(1));dvs=0.0
for _ in range(2):dvs=min(2.0,dvs+2.0/lcc)
assert len(views)==1 and views[0][0]==2 and views[0][1]==dvs
windows=[v[3:]for v in views]+[list(map(float,row.split()))for row in re.findall(r'NEXT13_SOURCE_WINDOW\s+([^\r\n]+)',runs['primary']['stdout'])]
with localcontext()as ctx:
 ctx.prec=40;points=[]
 for name in ('andelst_rain.998','andelst_rain.999'):
  for line in(out/'input/sources'/name).read_text().splitlines():
   w=line.split()
   if len(w)==6 and w[0].startswith("'ANDE"):
    d,mo,y=map(int,w[1:4]);points.append((Decimal((date(y,mo,d)-date(1998,1,1)).days)+Decimal(w[4]),Decimal(w[5])*Decimal('.1')))
 rain=Decimal(0)
 for(start,_),(end,amount)in zip(points,points[1:]):
  overlap=max(Decimal(0),min(end,Decimal(3))-max(start,Decimal(2)))
  if overlap:rain+=amount*overlap/(end-start)
 observed=sum(rate*(min(3,end)-max(2,start))for rate,start,end in windows);assert abs(observed-float(rain))<=1e-14
r.update(qualification='LOCAL_NEXT_ORIGINAL_DAY_AND_OWN_COLD_PASS',balances=balances,source_daily_view=views[0],source_windows=len(windows),outer_steps=len(re.findall(r'NEXT13_STEP',runs['primary']['stdout'])),original_detailed_rain_cm=str(rain),observed_source_rain_cm=observed,own_cold_full_native_exact=True,input_immutable=(out/'original-2.bin').read_bytes()==initial,maximum_native_seconds=max(c['seconds']for c in runs.values()),attempt_observed=True)
persist();print(json.dumps({k:r[k]for k in('qualification','balances','source_daily_view','source_windows','outer_steps','maximum_native_seconds')}))
