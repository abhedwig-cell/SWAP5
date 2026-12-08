"""One fixed original wet day;20s per native route, no replay of its prefix."""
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
if os.environ.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
commit='903b5720defd8a175d4a96cfbb84fadd855c8eb8';raw=subprocess.check_output(['git','show',commit+':integration/macro-day11/DAY_RAW.zip'],env=env,cwd=ROOT)
assert H(raw)=='275828908172d973615028355a29499e8981f1b9d710e325c6c65d374d9a268b'
with zipfile.ZipFile(io.BytesIO(raw))as z:
 manifest=json.loads(z.read('manifest.json'));rows={r['path']:r for r in manifest['files']}
 def body(name):
  r=rows[name];b=z.read(r['member']);assert H(b)==r['sha256']and len(b)==r['bytes'];return b
 initial=body('O0-run003/wet.bin');prefix=json.loads(body('O0-run003/result.json'))['runs']['wet'];material=body('O0-build003/input/material.bin');assert material==m.material_packet
(out/'original-1.002.bin').write_bytes(initial)
runs={};result=dict(qualification='PENDING',actual_build_source_head=build['source_head'],compiler_sha256=build['compiler_sha256'],optimization=build['optimization'],executable_sha256=H(exe.read_bytes()),
 input_custody=dict(commit=commit,archive_sha256=H(raw),member=rows['O0-run003/wet.bin'],prefix_record=prefix),runs=runs,native_limit_seconds=20,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
def run(label,input,output):
 argv=[str(exe),'day',str(out/'input'),str(input),str(output),str(m.material_id)];start=time.monotonic()
 q=subprocess.Popen(argv,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 try:
  stdout,stderr=q.communicate(timeout=max(0,20-(time.monotonic()-start)));r=dict(argv=argv,returncode=q.returncode,stdout=stdout.decode(errors='replace'),stderr=stderr.decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=20,censored=False)
 except subprocess.TimeoutExpired:
  q.kill();stdout,stderr=q.communicate();r=dict(argv=argv,returncode=None,stdout=stdout.decode(errors='replace'),stderr=stderr.decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=20,censored=True)
 r['deadline_includes_process_creation']=True;r['executed_runner_sha256']=H(Path(__file__).read_bytes())
 runs[label]=r;persist();return not r['censored']and r['returncode']==0 and r['seconds']<=20
persist();success=run('primary',out/'original-1.002.bin',out/'day.bin')
spec=importlib.util.spec_from_file_location('wet12_native',ROOT/'tests/macro_window09/audit.py');reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
result['native_files']={p.name:reader.read_native(p,material)for p in out.glob('*.bin')}
if not success:
 result.update(qualification='CENSORED_NOT_QUALIFIED'if runs['primary']['censored']else'REFUSED_NOT_QUALIFIED',attempt_observed=True,
  accepted_trace_rows=re.findall(r'WET12_STEP\s+([^\r\n]+)',runs['primary']['stdout']),cold_route='NOT_EXECUTED_AFTER_UNSUCCESSFUL_PRIMARY');persist();print(json.dumps(dict(qualification=result['qualification'],native_seconds=runs['primary']['seconds'],trace_rows=len(result['accepted_trace_rows']))));sys.exit(0)
assert result['native_files']['day.bin']['clock']==2
success=run('cold',out/'day.bin-checkpoint.bin',out/'cold.bin')
result['native_files']={p.name:reader.read_native(p,material)for p in out.glob('*.bin')}
if not success:
 result.update(qualification='COLD_CENSORED_NOT_QUALIFIED'if runs['cold']['censored']else'COLD_REFUSED_NOT_QUALIFIED');persist();print(json.dumps(dict(qualification=result['qualification'])));sys.exit(0)
assert(out/'day.bin').read_bytes()==(out/'cold.bin').read_bytes()
mass=[];balances={}
for name,label in [('day','primary'),('cold','cold')]:
 rows=re.findall(r'WET12_INVENTORY\s+([^\r\n]+)',runs[label]['stdout']);assert len(rows)==1
 t,before,after,ins,outs,recorded=map(float,rows[0].split());x=result['native_files'][name+'.bin-initial.bin']['stock_cm'];y=result['native_files'][name+'.bin']['stock_cm'];res=y-x-ins+outs
 assert t==2 and abs(x-before)<=1e-10 and abs(y-after)<=1e-10 and abs(res)<=1e-9;mass.append(res);balances[label]=dict(start_stock_cm=x,end_stock_cm=y,in_cm=ins,out_cm=outs,independent_residual_cm=res)
prefix_rows=re.findall(r'DAY11_INVENTORY\s+([^\r\n]+)',prefix['stdout']);assert len(prefix_rows)==1
t,first,joined,pin,pout,pres=map(float,prefix_rows[0].split());assert t==1.002 and abs(joined-result['native_files']['original-1.002.bin']['stock_cm'])<=1e-10
whole=result['native_files']['day.bin']['stock_cm']-first-pin-balances['primary']['in_cm']+pout+balances['primary']['out_cm'];assert abs(whole)<=1e-9
views=[list(map(float,row.split()))for row in re.findall(r'DAY11_SOURCE_DAY\s+([^\r\n]+)',runs['primary']['stdout'])];assert views
assert all(v[0]==1 and v[1]==2/232 and abs(v[2]-.1314)<=1e-14 for v in views)
cached=[list(map(float,row.split()))for row in re.findall(r'WET12_SOURCE_WINDOW\s+([^\r\n]+)',runs['primary']['stdout'])]
if cached:
 assert len(views)==1
 views.extend([[1,2/232,.1314,*v]for v in cached])
with localcontext()as ctx:
 ctx.prec=40;points=[]
 for name in ('andelst_rain.998','andelst_rain.999'):
  for line in (out/'input/sources'/name).read_text().splitlines():
   words=line.split()
   if len(words)==6 and words[0].startswith("'ANDE"):
    d,mo,y=map(int,words[1:4]);points.append((Decimal((date(y,mo,d)-date(1998,1,1)).days)+Decimal(words[4]),Decimal(words[5])*Decimal('.1')))
 rain=Decimal(0)
 for (start,_),(end,amount)in zip(points,points[1:]):
  overlap=max(Decimal(0),min(end,Decimal(2))-max(start,Decimal(1)))
  if overlap:rain+=amount*overlap/(end-start)
 observed=sum(v[3]*(min(2,v[5])-max(1,v[4]))for v in views)
 assert abs(observed-float(rain))<=1e-14
result.update(qualification='LOCAL_FULL_WET_DAY_AND_OWN_COLD_PASS',whole_day_start=1,whole_day_end=2,remaining_route_start=1.002,balances=balances,
 full_day_independent_mass_residual_cm=whole,original_detailed_rain_cm=str(rain),observed_source_rain_cm=observed,source_windows=len(views),outer_steps=len(re.findall(r'WET12_STEP',runs['primary']['stdout'])),
 own_cold_full_native_exact=True,input_immutable=(out/'original-1.002.bin').read_bytes()==initial,maximum_native_seconds=max(r['seconds']for r in runs.values()),attempt_observed=True)
persist();print(json.dumps({k:result[k]for k in ('qualification','full_day_independent_mass_residual_cm','source_windows','outer_steps','maximum_native_seconds')}))
