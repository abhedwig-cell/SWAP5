"""Read actual complete native days and accepted flux history; no model calls."""
import argparse,hashlib,json,math,os,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from native_inventory import read_native
H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--run',type=Path,required=True);p.add_argument('--prefix',type=Path);p.add_argument('--source',type=Path,default=ROOT);p.add_argument('--source-ref');p.add_argument('--observed-executable',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
meta=json.loads((a.bundle/'APPLICATION.json').read_text());result=json.loads((a.run/'RESULT.json').read_text());assert result['status']=='FULL_ORIGINAL_PERIOD_COMPLETED'and result['accepted_day']==meta['project']['complete_days']==481
source_files=dict(meta['host_sources'])
for row in meta['build']['compile']:source_files[row['source']]=row['source_sha256']
if a.source_ref:
 assert meta['build']['source_head']==a.source_ref and meta['host_source_head']==a.source_ref
 names=list(source_files);env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}
 batch=subprocess.check_output(['git','cat-file','--batch'],input=('\n'.join(a.source_ref+':'+n for n in names)+'\n').encode(),cwd=ROOT,env=env);cursor=0
 for name in names:
  end=batch.index(b'\n',cursor);header=batch[cursor:end].decode().split();assert len(header)==3 and header[1]=='blob';size=int(header[2]);body=batch[end+1:end+1+size];cursor=end+2+size
  assert hashlib.sha1(b'blob '+str(size).encode()+b'\0'+body).hexdigest()==header[0]and H(body)==source_files[name],name
 assert cursor==len(batch)
else:
 for path,digest in source_files.items():assert H((a.source/path).read_bytes())==digest,path
assert H((a.observed_executable or Path(meta['build']['executable'])).read_bytes())==meta['build']['executable_sha256']
for path,digest in meta['project']['native_input_files'].items():assert H((a.bundle/'input/native-input'/path).read_bytes())==digest,path
material=(a.bundle/'input/native-input/material.bin').read_bytes();rows=[json.loads(line)for line in(a.run/'daily.jsonl').read_text().splitlines()];assert len(rows)==481
routes=list(result['day_routes']);prefix_days=0
if a.prefix:
 prefix=json.loads((a.prefix/'RESULT.json').read_text());prefix_days=prefix['accepted_day'];assert prefix['status']=='EXPLICIT_PREFIX_COMPLETED'and prefix['binding']==result['binding']
 assert [json.loads(x)for x in(a.prefix/'daily.jsonl').read_text().splitlines()]==rows[:prefix_days];routes=prefix['day_routes']+routes
assert len(routes)==481 and [r['day']for r in routes]==list(range(1,482))
assert all(r['returncode']==0 and not r['censored']and r['seconds']<=20 and r['limit_seconds']==20 and r['deadline_includes_process_creation']for r in routes)
previous=None;origin=None;ins=[];outs=[];components=[[]for _ in range(10)];native=[];max_daily=0.0;max_period=0.0;max_components=0.0;initial_stocks=None
for day,row in enumerate(rows,1):
 assert row['day']==day
 folder=(a.prefix if day<=prefix_days else a.run)/f'day-{day:04d}';old=read_native((folder/'native.bin-initial.bin').read_bytes(),material);new=read_native((folder/'native.bin').read_bytes(),material)
 assert old['clock']==day-1 and new['clock']==day and new['sha256']==row['native_sha256']
 assert old['stocks_cm']==row['stocks_start_cm']and new['stocks_cm']==row['stocks_end_cm']
 if previous is not None:assert old['sha256']==previous['sha256']
 else:origin=old['stock_cm'];initial_stocks=old['stocks_cm']
 ins.append(row['in_cm']);outs.append(row['out_cm']);assert all(math.isfinite(x)for x in[ins[-1],outs[-1]])
 daily=math.fsum([new['stock_cm'],-old['stock_cm'],-ins[-1],outs[-1]]);period=math.fsum([new['stock_cm'],-origin,-math.fsum(ins),math.fsum(outs)]);assert max(abs(daily),abs(period))<=1e-9
 c=row['components_cm'];assert len(c)==10 and all(math.isfinite(x)for x in c)
 mr=math.fsum([c[0],-c[2],-c[4],-c[5],-c[6]]);wr=math.fsum([c[1],-c[3],-c[7],c[8],c[9]]);paired=math.fsum(c[2:4]);assert max(abs(mr),abs(wr),abs(paired))<=1e-9
 assert max(abs(c[i]-new['stocks_cm'][i]+old['stocks_cm'][i])for i in[0,1])<=1e-9
 assert 0<=row['maximum_child_component_residual_cm']<=1e-10
 for i,value in enumerate(c):components[i].append(value)
 native.append(dict(day=day,sha256=new['sha256'],clock=new['clock'],revision=new['revision']));previous=new;max_daily=max(max_daily,abs(daily));max_period=max(max_period,abs(period));max_components=max(max_components,abs(mr),abs(wr))
totals=list(map(math.fsum,components));matrix_residual=math.fsum([previous['stocks_cm'][0],-initial_stocks[0],-totals[2],-totals[4],-totals[5],-totals[6]]);macro_residual=math.fsum([previous['stocks_cm'][1],-initial_stocks[1],-totals[3],-totals[7],totals[8],totals[9]])
assert max(abs(matrix_residual),abs(macro_residual),abs(math.fsum(totals[2:4])))<=1e-9
assert totals[7]>0 and totals[9]>0 and math.fsum(abs(x)for x in components[2])>0
with zipfile.ZipFile(a.run/'latest-accepted.zip')as z:
 record=json.loads(z.read('record.json'));assert H(z.read('native.bin'))==native[-1]['sha256']and record['rows']==rows and record['day']==481 and record['binding']==meta['binding']
r=dict(scope='Actual public original-initial481day native, accepted flux and component-history independent readback; not historical scientific equivalence or canonical admission.',build_source=meta['build']['source_head'],host_source=meta.get('host_source_head'),binding=meta['binding'],source_files_verified=len(source_files),complete=True,native_days=native,maximum_daily_residual_cm=max_daily,maximum_original_initial_residual_cm=max_period,maximum_daily_component_residual_cm=max_components,whole_matrix_residual_cm=matrix_residual,whole_macropore_residual_cm=macro_residual,whole_opposite_exchange_residual_cm=math.fsum(totals[2:4]),component_integrals_cm=totals,maximum_native_seconds=max(x['seconds']for x in routes),native_limit_seconds=20,compiler_calls=0,model_calls=0,canonical_admitted=False)
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items()if k!='native_days'}))
