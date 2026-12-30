"""Audit MOD40 accepted public/research histories, exact cold seeds and comparisons."""
from pathlib import Path
import sys,json,csv,math,hashlib,zipfile
root,d,out=map(lambda x:Path(x).resolve(),sys.argv[1:4])
sys.path.insert(0,str(root/'app/hybrid_water'))
from native_inventory import read_native
from macro_project import check_components
from statistics import mean
H=lambda b:hashlib.sha256(b).hexdigest()
historic={int(row['day']):row for row in csv.DictReader(open(d/'study/old-daily.csv'))}
historical_trial={r['day']:r for r in map(json.loads,(d/'study/old-accepted.jsonl').read_text().splitlines())}
def load(path):return json.loads(Path(path).read_bytes())
def accepted(path):return [json.loads(l)for l in path.read_text().splitlines()if l.strip()]
def hist_diff(vals):
 return dict(mae_cm=mean(abs(x)for x in vals),rmse_cm=math.sqrt(mean(x*x for x in vals)),maximum_cm=max(map(abs,vals)))
report=dict(source_head='673ae50fd83ec4e0e4af5c0bea2a0c6a722a3f7a',prior_mod35='ef81f45c1be15ee049bf5bf53888c2092899f583',public={},research={},late={},gates={})
for opt in ('O0','O2'):
 for kind in ('public','mod40'):
  w=d/(kind+opt)
  if kind=='public':
   with zipfile.ZipFile(w/'latest-accepted.zip')as z: rows=json.loads(z.read('record.json'))['rows']
   mat=(d/f'bundle{opt}'/'input/native-input/material.bin').read_bytes()
   final_name='native.bin'
  else:
   rows=accepted(w/'accepted.jsonl');mat=(w/'input/native-input/material.bin').read_bytes()
   final_name='candidate.bin'
  limit=int(sys.argv[4])if len(sys.argv)>4 and opt=='O2' else len(rows);rows=rows[:limit]
  balance=child=0.;cum=[];oldheads=[];stockdelta=[];componentdelta=[];gwlref=[];start=None;previous=None;ids=[];splits=0;intervals=0;inflow=[];outflow=[]
  for i,r in enumerate(rows,1):
   assert i==r['day']
   p=w/f'day-{i:04d}';a=(p/(final_name+'-initial.bin')).read_bytes();b=(p/final_name).read_bytes()
   if previous is not None:assert a==previous,'Exact native continuation'
   previous=b;old,new=read_native(a,mat),read_native(b,mat);assert old['clock']==i-1 and new['clock']==i
   if i==1:start=old['stock_cm']
   c=r['components_cm'];assert r.get('native_sha256',r.get('final'))==new['sha256']
   ir=r.get('in_cm',r.get('external_in_cm'));ou=r.get('out_cm',r.get('external_out_cm'))
   check_components(c,old['stocks_cm'],new['stocks_cm'],r['maximum_child_component_residual_cm'])
   residual=math.fsum([new['stock_cm'],-old['stock_cm'],-ir,ou]);balance=max(balance,abs(residual));child=max(child,r['maximum_child_component_residual_cm'])
   inflow.append(ir);outflow.append(ou);cumulative=math.fsum([new['stock_cm'],-start,-math.fsum(inflow),math.fsum(outflow)]);cum.append(cumulative)
   assert abs(residual)<=1e-9 and abs(cumulative)<=1e-9
   column='public'if kind=='public'else'candidate'
   q=historic[i];oldheads.append(new['groundwater_cm']-float(q[column]));gwlref.append(new['groundwater_cm']-float(q['original']))
   stockdelta.append(max(abs(new['stocks_cm'][j]-float(q[column+'_'+k]))for j,k in enumerate(('matrix','macro','pond'))))
   if kind=='mod40':
    prior=historical_trial[i];componentdelta.append(max(abs(x-y)for x,y in zip(c,prior['components_cm'])))
   ids.append(new['sha256']);text=(p/'stdout').read_text()
   intervals+=sum(1 for line in text.splitlines() if line.split()[:1]==['PROJECT_INTERVAL'] and line.split()[4]=='0')
   local=[l.split() for l in text.splitlines()if 'STUDY_SPLIT' in l]
   for j,info in enumerate(local,1):
    pre=(p/(final_name+'.pre'+str(j))).read_bytes();post=(p/(final_name+'.post'+str(j))).read_bytes();assert pre==post and read_native(pre,mat)['clock']==float(info[2])
   splits+=len(local)
  row=dict(days=len(rows),actual_accepted_intervals=intervals,subdivisions=splits,maximum_daily_balance_cm=balance,max_cumulative_balance_cm=max(map(abs,cum)),maximum_child_residual_cm=child,max_gwl_difference_from_same_prior_route_cm=max(map(abs,oldheads)),max_stock_difference_from_same_prior_route_cm=max(stockdelta),gwl_original_reference_difference=hist_diff(gwlref),last_native_sha256=ids[-1],native_sha256_by_day=ids)
  if componentdelta:row['max_component_delta_from_MOD35_cm']=max(componentdelta)
  report['public' if kind=='public'else'research'][opt]=row
for k in ('public','research'):
 m=report[k];n=min(m['O0']['days'],m['O2']['days']);assert m['O0']['native_sha256_by_day'][:n]==m['O2']['native_sha256_by_day'][:n];m['common_exact_native_days']=n
for opt in ('O0','O2'):
 report['late'][opt]=load(d/f'late{opt}'/'results.json')
 for label,row in report['late'][opt].items():assert row['status']==0 and abs(row['residual_cm'])<=1e-9
 p=load(d/'gate'/f'refusals{opt}'/'RESULT.json');assert len(p['cases'])==8 and p['status']=='PUBLIC_NATIVE_AND_CUMULATIVE_HISTORY_PREFLIGHT_REFUSALS_PASS'
 cr=(d/'gate'/f'cold{opt}/day-0003/native.bin').read_bytes();assert cr==(d/f'public{opt}/day-0003/native.bin').read_bytes()
 base=d/'gate/macro-release06-evidence'
 for name in ('accepted-output-controls008','accepted-output-controlsindependent009'):
  c=load(base/f'{name}-{opt}'/'RESULT.json');assert c['complete'] and all(x['returncode']==0 and not x['censored']for x in c['commands'])
 report['gates'][opt]=dict(public_preflight_refusals=8,public_cold_day3_exact=True,existing_output_controls=True,existing_independent_output_controls=True)
for label in ('carried','registered'):
 for key in ('final_sha256','stdout_sha256','splits','residual_cm','stocks_cm','groundwater_cm'):assert report['late']['O0'][label][key]==report['late']['O2'][label][key]
# Independently replayed high-value crop transition / groundwater event.
report['cross_optimization_exact_days']={}
for folder,days in (('crossO0',(62,63)),('cross104O0',(104,))):
 for day in days:
  p=d/folder/f'day-{day:04d}';q=d/'mod40O2'/f'day-{day:04d}'
  assert (p/'candidate.bin').read_bytes()==(q/'candidate.bin').read_bytes() and (p/'stdout').read_bytes()==(q/'stdout').read_bytes()
  report['cross_optimization_exact_days'][str(day)]=H((p/'candidate.bin').read_bytes())
assert (d/'gate/cold104O2-fixed/day-0104/native.bin').read_bytes()==(d/'publicO2/day-0104/native.bin').read_bytes()
report['public_cold_day104_exact']=True
report['historical_day104']={'public': read_native((d/'publicO2/day-0104/native.bin').read_bytes(),(d/'bundleO2/input/native-input/material.bin').read_bytes())['groundwater_cm'],
 'research':next(r['groundwater_cm']for r in accepted(d/'mod40O2/accepted.jsonl')if r['day']==104),
 'MOD35':float(historic[104]['candidate']),'original_431':float(historic[104]['original'])}
report['research_restart_day9_to10_exact']={opt:(d/f'resume{opt}/day-0010/candidate.bin').read_bytes()==(d/f'mod40{opt}/day-0010/candidate.bin').read_bytes() for opt in ('O0','O2')}
assert all(report['research_restart_day9_to10_exact'].values())
out.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
for k in ('public','research'):
 for opt in ('O0','O2'):
  p=report[k][opt];print(k,opt,{x:v for x,v in p.items()if x!='native_sha256_by_day'})
