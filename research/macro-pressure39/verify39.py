"""Verify retained public interval bytes, independent native stocks, and replay identity."""
from pathlib import Path
import sys,json,hashlib,math,struct
root,d,output=map(lambda x:Path(x).resolve(),sys.argv[1:4])
sys.path.insert(0,str(root/'app/hybrid_water'))
from macro_inventory_general07 import material_from_source_packet,read_inventory
def load(p): return json.loads(p.read_bytes())
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compare(a,b):assert H(a)==H(b),(a,b);return H(a)
def heads(p,n):return struct.unpack_from('<'+'d'*n,p.read_bytes(),26*8)
def close(a,b,tol=1e-9): assert abs(a-b)<=tol,(a,b)
report=dict(parent='cd00a529353ceeb01e0e265d79c9fd1a33f41920',cases={},baseline_trace={},scope='normalized manufactured pressure pulse and original normalized public control; no field qualification')
for name,n,last,cut in [('grid5',5,5,2),('grid10',10,5,4),('grid10r2',10,10,8),('grid10r4',10,20,16),('control',None,2,1)]:
 report['cases'][name]={}
 for opt in ('O0','O2'):
  b=d/f'post{name}{opt}';hot=d/f'post{name}{opt}hot';cold=d/f'post{name}{opt}cold';r=load(hot/'RESULT.json');c=load(cold/'RESULT.json')
  meta=load(b/'APPLICATION.json');mat=material_from_source_packet((b/'material.bin').read_bytes())
  for result in (r,c):assert result['status']=='REQUESTED_INTERVALS_COMPLETED' and result['accepted_interval']==last and result['requested_interval']==last
  compare(hot/'accepted-history.json',cold/'accepted-history.json');compare(hot/'intervals.csv',cold/'intervals.csv')
  rows=load(hot/'accepted-history.json')['rows'];assert len(rows)==last
  balance=child=0.;ids=[];origin=None;cum_in=cum_out=0.
  for i,row in enumerate(rows,1):
   p=hot/f'interval-{i:04d}';a=read_inventory((p/'native-initial.bin').read_bytes(),mat);z=read_inventory((p/'native-final.bin').read_bytes(),mat)
   if i==1:origin=a['stock_cm']
   else:compare(p/'native-initial.bin',hot/f'interval-{i-1:04d}'/'native-final.bin')
   assert row['interval']==i and a['clock']==row['t0_day'] and z['clock']==row['t1_day'] and z['sha256']==row['native_sha256']
   if i>cut:compare(p/'native-final.bin',cold/f'interval-{i:04d}'/'native-final.bin');compare(p/'stdout',cold/f'interval-{i:04d}'/'stdout')
   v=row['components_cm'];assert len(v)==10
   close(v[0],z['stocks_cm'][0]-a['stocks_cm'][0]);close(v[1],z['stocks_cm'][1]-a['stocks_cm'][1]);close(v[2],-v[3])
   close(v[0],v[2]+sum(v[4:7]));close(v[1],v[3]+v[7]-sum(v[8:10]))
   cum_in+=row['in_cm'];cum_out+=row['out_cm']
   bal=math.fsum([z['stock_cm'],-a['stock_cm'],-row['in_cm'],row['out_cm']])
   cumulative=math.fsum([z['stock_cm'],-origin,-cum_in,cum_out])
   balance=max(balance,abs(bal),abs(cumulative));child=max(child,row['maximum_child_component_residual_cm'])
   assert balance<=1e-9 and child<=1e-10
   ids.append(z['sha256'])
  if name!='control':close(cum_in,.001,1e-12);close(cum_out,.001,1e-12)
  entry=dict(completed=last,cold_from=cut,source_head=meta['build']['source_head'],compiler_sha256=meta['build']['compiler_sha256'],max_independent_balance_cm=balance,max_child_balance_cm=child,native_sha256_by_interval=ids,max_native_seconds=max(x['seconds'] for x in r['routes']+c['routes']),final_stocks_cm=z['stocks_cm'])
  if name!='control':
   base=d/'recovered'/f'{name}{opt}hot'/f'interval-{(4 if name=="grid10" else last):04d}'/'native-final.bin'
   cand=hot/f'interval-{(4 if name=="grid10" else last):04d}'/'native-final.bin'
   old=read_inventory(base.read_bytes(),mat);new=read_inventory(cand.read_bytes(),mat)
   entry['prior_same_endpoint']={'max_head_difference_cm':max(abs(x-y)for x,y in zip(heads(base,n),heads(cand,n))),'max_stock_difference_cm':max(abs(x-y)for x,y in zip(old['stocks_cm'],new['stocks_cm']))}
  report['cases'][name][opt]=entry
 report['cases'][name]['O0_O2_native_byte_identity']=report['cases'][name]['O0']['native_sha256_by_interval']==report['cases'][name]['O2']['native_sha256_by_interval']
for opt in ('O0','O2'):
 old=d/f'lat{opt}'/'stdout';new=d/f'finalTrace{opt}'/'stdout'
 def trace(p):
  rows=[list(map(float,x.split()[1:]))for x in p.read_text().splitlines()if x.strip().startswith('M39_F ')]
  reconstruct=[list(map(float,x.split()[1:]))for x in p.read_text().splitlines()if x.strip().startswith('M39_F0 ')]
  assert len(rows)==len(reconstruct)==30
  return dict(iterations=len(rows),max_residual_by_iteration=[max(map(abs,r))for r in rows],final_total_residual=sum(rows[-1]),max_independent_reconstruction_error=max(abs(a-b)for r,s in zip(rows,reconstruct)for a,b in zip(r,s)),sha256=H(p))
 report['baseline_trace'][opt]={'before':trace(old),'after':trace(new),'fixed_seed_final':H(d/f'finalTrace{opt}'/'native-final.bin')}
report['public_primary_intervals']=sum(v[o]['completed']for v in report['cases'].values()for o in ('O0','O2'))
report['public_cold_intervals']=sum(v[o]['completed']-v[o]['cold_from']for v in report['cases'].values()for o in ('O0','O2'))
report['max_water_balance_cm']=max(v[o]['max_independent_balance_cm']for v in report['cases'].values()for o in ('O0','O2'))
report['max_child_balance_cm']=max(v[o]['max_child_balance_cm']for v in report['cases'].values()for o in ('O0','O2'))
output.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
print(report['public_primary_intervals'],report['public_cold_intervals'],report['max_water_balance_cm'],report['max_child_balance_cm'])
for k,v in report['cases'].items():print(k,v['O0_O2_native_byte_identity'],v['O0'].get('prior_same_endpoint'),v['O2'].get('prior_same_endpoint'))
