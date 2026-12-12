"""Read-only full compound native/CRC, original day view and independent mass."""
import importlib.util,json,re,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('day11_native',ROOT/'tests/macro_window09/audit.py');reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
def inspect(directory,material):
 d=Path(directory);r=json.loads((d/'result.json').read_text());assert r['complete']
 files={p.name:reader.read_native(p,material)for p in d.glob('*.bin')if p.name!='invalid-calendar.bin'}
 assert files['wet-two.bin']==files['cold.bin']and files['direct.bin']==files['retry.bin']
 assert files['original-day.bin']==files['retry.bin-initial.bin']==files['retry.bin-rejected.bin']
 assert files['public.bin']==files['wet.bin']
 residuals=[]
 for label,name in [('wet','wet'),('wet-two','wet-two'),('cold','cold'),('direct','direct'),('retry','retry')]:
  rows=re.findall(r'DAY11_INVENTORY\s+([^\r\n]+)',r['runs'][label]['stdout']);assert len(rows)==1
  clock,old,new,ins,outs,recorded=map(float,rows[0].split());before=files[name+'.bin-initial.bin']['stock_cm'];after=files[name+'.bin']['stock_cm']
  assert abs(old-before)<=1e-10 and abs(new-after)<=1e-10
  residual=after-before-ins+outs;assert abs(residual)<=1e-9;residuals.append(residual)
  rows=re.findall(r'DAY11_SOURCE_DAY\s+([^\r\n]+)',r['runs'][label]['stdout']);assert len(rows)==1
  day,dvs,et,rate,start,end=map(float,rows[0].split())
  assert day==1 and dvs==2/232 and abs(et-.1314)<=1e-14 and abs(rate-(.301*.1)/((1+.017)-.8665))<=1e-14
  assert start==1 and abs(end-1.017)<=1e-14
 assert re.search(r'DAY11_REJECTION_WORK\s+[1-9]\d*\s+[1-9]\d*',r['runs']['retry']['stdout'])
 assert r['runs']['calendar-refusal']['returncode']!=0 and not(d/'refused.bin').exists()and not(d/'refused.bin-initial.bin').exists()
 assert all(c['limit_seconds']==20 and c['seconds']<=20 and not c['censored']for c in r['runs'].values())
 return dict(complete=True,files=files,maximum_mass_residual_cm=max(map(abs,residuals)),maximum_native_route_seconds=max(c['seconds']for c in r['runs'].values()),
  original_next_daily_ET_mm=.1314,completed_crop_days=1,DVS=2/232,rollback_retry_cold_full_native_exact=True)
