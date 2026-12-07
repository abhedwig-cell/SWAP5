"""One original daily handoff, own restart and true refusal controls."""
import argparse,hashlib,importlib.util,io,json,os,re,struct,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from macro_day11 import prepare_day
from macro_v5_mapping import number
H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--prepared',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
build=json.loads(a.build.read_text());assert build['build_complete'];exe=Path(build['executable']);assert H(exe.read_bytes())==build['executable_sha256']
out=a.output;out.mkdir(parents=True,exist_ok=False)
m=prepare_day(a.prepared/'case',json.loads((a.prepared/'declaration.json').read_text()),out/'input')
env={**os.environ,'GIT_NO_LAZY_FETCH':'1','PYTHONDONTWRITEBYTECODE':'1','PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH','')}
if os.environ.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None) # isolated CI may read exact promised input blobs
commit='610fb009199e047cb0d2c0810f40f95e9605ca37' # exact retained input; no prefix replay
record=json.loads(subprocess.check_output(['git','show',commit+':integration/macro-window09/FIRSTDAY10_RECORD.json'],env=env,cwd=ROOT))
raw=subprocess.check_output(['git','show',commit+':integration/macro-window09/'+record['archive']],env=env,cwd=ROOT);assert H(raw)==record['sha256']
with zipfile.ZipFile(io.BytesIO(raw))as z:
 manifest=json.loads(z.read('manifest.json'));row=next(r for r in manifest['files']if r['path']=='O0/day.bin');initial=z.read(row['member']);assert H(initial)==row['sha256']and len(initial)==row['bytes']
(out/'original-day.bin').write_bytes(initial)
runs={};result=dict(complete=False,actual_build_source_head=build['source_head'],compiler_sha256=build['compiler_sha256'],optimization=build['optimization'],executable_sha256=H(exe.read_bytes()),original_input_custody=dict(commit=commit,record=record,member=row),runs=runs)
def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
def run(label,argv,expected):
 start=time.monotonic()
 try:
  q=subprocess.run(list(map(str,argv)),env=env,capture_output=True,timeout=20);r=dict(argv=list(map(str,argv)),returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=20,censored=False)
 except subprocess.TimeoutExpired as e:r=dict(argv=list(map(str,argv)),returncode=None,stdout=str(e.stdout),stderr=str(e.stderr),seconds=time.monotonic()-start,limit_seconds=20,censored=True)
 runs[label]=r;persist();assert not r['censored']and r['seconds']<=20
 assert (r['returncode']==0)==expected,(label,r)
def native(label,mode,input,output,*extra):run(label,[exe,mode,out/'input',input,out/output,m.material_id,*extra],True)
native('wet','wet',out/'original-day.bin','wet.bin')
native('wet-two','wet-two',out/'original-day.bin','wet-two.bin')
native('cold','cold',out/'wet-two.bin-first.bin','cold.bin','1.002')
native('direct','direct',out/'original-day.bin','direct.bin')
native('retry','reject',out/'original-day.bin','retry.bin')
assert (out/'wet-two.bin').read_bytes()==(out/'cold.bin').read_bytes()
assert (out/'direct.bin').read_bytes()==(out/'retry.bin').read_bytes()
assert (out/'retry.bin-initial.bin').read_bytes()==(out/'retry.bin-rejected.bin').read_bytes()==initial
assert re.search(r'DAY11_REJECTION_WORK\s+[1-9]\d*\s+[1-9]\d*',runs['retry']['stdout'])
calendar=(out/'input/calendar.bin').read_bytes();bad=bytearray(calendar);bad[-1]^=1
(out/'input/calendar.bin').write_bytes(bad);(out/'invalid-calendar.bin').write_bytes(bad)
run('calendar-refusal',[exe,'wet',out/'input',out/'original-day.bin',out/'refused.bin',m.material_id],False)
assert not (out/'refused.bin').exists()and not (out/'refused.bin-initial.bin').exists()
(out/'input/calendar.bin').write_bytes(calendar)
run('public',[sys.executable,'-B',ROOT/'app/hybrid_water/macro_day11.py','--input',a.prepared/'case','--v5-declaration',a.prepared/'declaration.json','--native',exe,'--work',out/'public-input','--checkpoint',out/'original-day.bin','--output',out/'public.bin'],True)
assert (out/'public.bin').read_bytes()==(out/'wet.bin').read_bytes()
spec=importlib.util.spec_from_file_location('day11_native_reader',ROOT/'tests/macro_window09/audit.py');reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
files={p.name:reader.read_native(p,m.material_packet)for p in out.glob('*.bin')if p.name!='invalid-calendar.bin'}
assert (out/'original-day.bin').read_bytes()==initial
residuals=[];source=[]
cycle=struct.unpack_from('<q',(out/'input/forcing.bin').read_bytes())[0]
for label,name in [('wet','wet'),('wet-two','wet-two'),('cold','cold'),('direct','direct'),('retry','retry')]:
 rows=re.findall(r'DAY11_INVENTORY\s+([^\r\n]+)',runs[label]['stdout']);assert len(rows)==1
 clock,before,after,ins,outs,recorded=map(float,rows[0].split());x=files[name+'.bin-initial.bin']['stock_cm'];y=files[name+'.bin']['stock_cm'];res=y-x-ins+outs
 assert abs(x-before)<1e-10 and abs(y-after)<1e-10 and abs(res)<1e-9;residuals.append(res)
 rows=re.findall(r'DAY11_SOURCE_DAY\s+([^\r\n]+)',runs[label]['stdout']);assert len(rows)==1
 day,dvs,et,rate,start,end=map(float,rows[0].split())
 assert day==1 and dvs==2/float(cycle) and abs(et-number('.1314'))<=1e-14 and abs(rate-.2)<=1e-14
 assert start==1 and abs(end-1.017)<=1e-14
 source.append(dict(route=label,completed_crop_days=day,DVS=dvs,original_daily_reference_ET_mm=et,rain_rate_cm_per_day=rate,source_start=start,source_end=end))
result.update(complete=True,files=files,source_day_views=source,original_native_immutable=True,full_rollback_exact=True,full_retry_direct_exact=True,full_own_cold_exact=True,public_matches_native=True,calendar_refusal_no_partial_output=True,maximum_mass_residual_cm=max(map(abs,residuals)),maximum_native_route_seconds=max(r['seconds']for r in runs.values()),MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED');persist()
print(json.dumps({k:result[k]for k in ('complete','maximum_mass_residual_cm','maximum_native_route_seconds','full_rollback_exact','full_retry_direct_exact','full_own_cold_exact')}))
