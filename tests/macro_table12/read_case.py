"""Independent retained-byte table, root-support and water inventory readback."""
import hashlib,json,math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'app/hybrid_water'))
from native_inventory import read_native
from oracle import validate
H=lambda b:hashlib.sha256(b).hexdigest()
def inspect(read,material,crop):
 r=json.loads(read('RESULT.json'));assert r['complete'] and not r['physics_changes'] and not r['budget_changes']
 for build in (r['build'],r['reference_build']):
  assert build['build_complete'] and build['optimization']==r['optimization']
  for row in build['compile']:
   c=row['command'];assert c['returncode']==0 and not c['censored'] and c['seconds']<=c['limit_seconds']
   assert c['limit_seconds']==(60 if Path(row['source']).stem in ('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20)
  assert build['link']['returncode']==0 and not build['link']['censored'] and build['link']['seconds']<=20
 routes=r['routes'];assert all(q['returncode']==0 and not q['censored'] and q['limit_seconds']==20 and q['seconds']<=20 for q in routes.values())
 view=validate(routes['hot']['stdout'],crop,material)
 assert read('native.bin')==read('cold.bin') and read('native.bin-post-first.bin')==read('cold.bin-initial.bin')
 assert read('native.bin-boundary.bin')==read('reference.bin') and read('native.bin-initial.bin')==read('reference.bin-initial.bin')
 assert H(read('native.bin-initial.bin'))==r['custody']['seed_sha256']
 archival_exact=H(read('native.bin-boundary.bin'))==r['custody']['accepted_boundary_sha256']
 assert archival_exact==r.get('archival_windows_boundary_exact',True)
 summary_correction=r.get('current_boundary_original_native_exact',archival_exact)!=archival_exact
 if summary_correction:assert r['reader']=='425b49b022be975d02ac96fd548d396ebeeac58a'and not archival_exact
 states={n:read_native(read(n),material)for n in ('native.bin-initial.bin','native.bin-boundary.bin','native.bin-post-first.bin','native.bin')}
 assert [s['clock']for s in states.values()]==[62,63,63.001,63.002]
 def rows(text,label):return [list(map(float,l.split()[1:]))for l in text.splitlines()if l.split()and l.split()[0]==label]
 cumulative=0;maximum=0
 for mode in ('hot','cold'):
  text=routes[mode]['stdout'];roots=rows(text,'CROP09_ROOT');stocks=rows(text,'PUBLIC_INVENTORY');support=rows(text,'TABLE12_SUPPORT');budgets=rows(text,'CROP10_ROOT_BUDGET')
  assert len(roots)==len(stocks)==len(support)==len(budgets)>0
  start=states['native.bin-initial.bin'if mode=='hot'else'native.bin-post-first.bin'];previous=start['stock_cm'];t=start['clock'];ins=0;outs=0
  for a,v,s,b in zip(roots,stocks,support,budgets):
   assert a[:2]==s[:2]==b[:2] and a[0]==t and a[1]>t;t=a[1]
   assert all(math.isfinite(x)and x>=0 for x in (a[2],a[3],s[3],s[4],*b[2:]))
   assert s[4]==0 and (s[2]==30 and s[3]==0 if a[0]<63 else s[2]==31 and s[3]>0)
   assert abs(b[2]-b[3]-b[4]-b[5])<=1e-12 and b[5]==a[2] and a[3]<=1e-10
   assert abs(v[2]-previous-a[4]+a[5])<=1e-9;previous=v[2];ins+=a[4];outs+=a[5]
   assert abs(v[2]-start['stock_cm']-ins+outs)<=1e-9 and abs(v[3]-ins)<=1e-12 and abs(v[4]-outs)<=1e-12
   maximum=max(maximum,a[3]);cumulative=max(cumulative,abs(v[2]-start['stock_cm']-ins+outs))
  assert t==63.002 and abs(previous-states['native.bin']['stock_cm'])<=1e-12
 assert rows(routes['cold']['stdout'],'TABLE12_SUPPORT')==rows(routes['hot']['stdout'],'TABLE12_SUPPORT')[-1:]
 assert len(r['negatives'])==7 and len({n['label']for n in r['negatives']})==7
 for n in r['negatives']:
  assert n['refused']
  if 'route'in n:
   q=n['route'];assert q['returncode']not in(None,0)and not q['censored']and q['limit_seconds']==20 and q['seconds']<=20
  else:
   try:validate(read(n['label']+'.stdout').decode(),crop,material)
   except AssertionError:pass
   else:raise AssertionError('False promotion accepted')
 return dict(optimization=r['optimization'],producer=r['producer'],reader=r['reader'],native_sha256=states['native.bin']['sha256'],boundary_sha256=states['native.bin-boundary.bin']['sha256'],archival_windows_boundary_exact=archival_exact,explicit_stale_summary_correction=summary_correction,views=view['views'],maximum_cdf_difference=view['maximum_cdf_oracle_difference'],maximum_component_residual_cm=maximum,maximum_cumulative_residual_cm=cumulative,maximum_native_seconds=max(q['seconds']for q in routes.values()),accepted_intervals=len(rows(routes['hot']['stdout'],'CROP09_ROOT')),cell31_after_cm=sum(x[3]for x in rows(routes['hot']['stdout'],'TABLE12_SUPPORT')if x[0]>=63),refusals=7,own_restart_exact=True,native_calls=0,compiler_calls=0)
