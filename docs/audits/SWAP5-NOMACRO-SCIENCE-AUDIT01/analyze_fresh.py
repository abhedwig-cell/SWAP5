"""Independent Decimal analysis of fresh public journals and refinement norms."""
import argparse,csv,hashlib,json,math,re,zipfile
from decimal import Decimal as D,getcontext
from pathlib import Path
getcontext().prec=60
SHA=lambda b:hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser()
 for n in ['work','evidence']:ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();work=a.work.resolve();ev=a.evidence.resolve();ev.mkdir(parents=True,exist_ok=True)
 def save(n,d):(ev/n).write_text(json.dumps(d,indent=2,default=str)+'\n')
 def rows(path):return [json.loads(l,parse_float=D) for l in path.read_bytes().splitlines() if l.strip()] if path.exists() else []
 def stats(rr):
  wr=[];sr=[];maxdisc=D(0)
  for i,r in enumerate(rr):
   q=list(map(D,r['external_flux_cm']));s=list(map(D,r['stock_start_cm']));e=list(map(D,r['stock_end_cm']));wr.append(sum(e)-sum(s)-sum(q[:7])+sum(q[7:]));salt=D(0)
   if 'solute_ledger_mg_cm2' in r:
    end,delta,rain,irrig,bottom,drain,decay,root,reported=map(D,r['solute_ledger_mg_cm2']);salt=end-D(r['solute_start_mg_cm2'])-rain-irrig-bottom+drain+decay+root
   sr.append(salt)
   if i:maxdisc=max(maxdisc,*[abs(D(x)-D(y)) for x,y in zip(r['stock_start_cm'],rr[i-1]['stock_end_cm'])])
  return dict(records=len(rr),max_water_cm=max(map(abs,wr),default=None),signed_water_cm=sum(wr),max_solute_mg_cm2=max(map(abs,sr),default=None),signed_solute_mg_cm2=sum(sr),water_origin_max_discontinuity_cm=maxdisc,
      daily_guards_pass=bool(rr) and max(map(abs,wr))<=D('1e-10') and max(map(abs,sr))<=D('1e-10'),all_committed=all(r['committed'] for r in rr))
 clean=[]
 for name in ['grass','hupsel','saltfarm']:
  full=work/(name+'-full');resume=work/(name+'-resume');rr=rows(full/'daily.jsonl');rs=rows(resume/'daily.jsonl');first=rs[0]['day'];suffix=rr[first-1:]
  physical=lambda r:[{k:v for k,v in x.items() if k!='revision'} for x in r]
  clean.append(dict(project=name,**stats(rr),cold_suffix_records=len(rs),raw_records_including_revision_exact=rs==suffix,physical_and_diagnostic_fields_except_instance_revision_exact=physical(rs)==physical(suffix),native_terminal={n:'NOT_TESTED_TERMINAL_NOT_REQUESTED' for n in ['result.end','macro.bin']},journal_sha256=SHA((full/'daily.jsonl').read_bytes())))
 save('fresh_rc3_independent_results.json',clean)
 config=[];series={};events=[]
 execution=json.loads((ev/'refinement-v2/execution.json').read_text())
 followup=ev/'salt-grid-followup-v2/execution.json'
 if followup.exists():execution['results']+=json.loads(followup.read_text())['results']
 for r in execution['results']:
  label=r['label'];basename=Path(r['full']).name
  # Resolve retained relative experiment layout under the supplied archive
  # extraction, never borrow an old absolute producer path from metadata.
  candidates=[p for p in work.glob('*/'+basename) if p.is_dir()];assert len(candidates)<=1
  full=candidates[0] if candidates else work/'UNAVAILABLE_NOT_EXECUTED'/basename
  rr=rows(full/'daily.jsonl');config.append(dict(label=label,project=r['project'],dtmax=r['dtmax'],grid_factor=r['grid_factor'],execution_status=r['status'],**stats(rr),complete=len(rr)==400))
  if not rr:continue
  cum={k:D(0) for k in ['ET','drainage','bottom','solute_drainage','solute_bottom']};seq=[]
  initial=sum(map(D,rr[0]['stock_start_cm']));initial_s=D(rr[0].get('solute_start_mg_cm2',0));last_rain=D(0);last_irrig=D(0)
  for row in rr:
   q=list(map(D,row['external_flux_cm']));cum['ET']+=sum(q[i] for i in [7,9,10,11,12]);cum['drainage']+=q[13]+q[14];cum['bottom']+=q[15]-q[6]
   if 'solute_ledger_mg_cm2' in row:
    v=list(map(D,row['solute_ledger_mg_cm2']));cum['solute_drainage']+=v[5];cum['solute_bottom']-=v[4]
   rain=sum(q[:3]);irrig=q[3]+q[5]
   if rain!=last_rain or irrig!=last_irrig:
    events.append(dict(configuration=label,day=row['day'],rain_cm=str(rain),irrigation_cm=str(irrig),rain_jump_cm=str(rain-last_rain),irrigation_jump_cm=str(irrig-last_irrig)))
   last_rain=rain;last_irrig=irrig
   seq.append(dict(GWL=D(row['groundwater_cm']),storage_delta=sum(map(D,row['stock_end_cm']))-initial,solute_stock_delta=D(row.get('solute_end_mg_cm2',0))-initial_s,**cum))
  series[label]=seq
 save('refinement_independent_balances.json',config)
 comparisons=[]
 for name in ['grass','hupsel','saltfarm']:
  for family,labels in [('time',[f'{name}-dt{x}-grid1' for x in ['0.04','0.02','0.01']]),('space',[f'{name}-dt0.01-grid{x}' for x in [1,2,4]])]:
   if name=='saltfarm' and family=='space' and followup.exists():
    mapped=json.loads(followup.read_text())['results']
    if len(mapped)==2 and all(r.get('initial_inventory_preserved') for r in mapped):labels=[labels[0],*[r['label'] for r in mapped]]
   lengths=[len(series.get(x,[])) for x in labels]
   if lengths!=[400]*3:
    comparisons.append(dict(project=name,family=family,status='NOT_TESTED_COMPLETE_LADDER_UNAVAILABLE',labels=labels,completed_records=lengths));continue
   ss=[series[x] for x in labels];metrics={}
   for key in ss[0][0]:
    e1=max(abs(x[key]-y[key]) for x,y in zip(ss[0],ss[1]));e2=max(abs(x[key]-y[key]) for x,y in zip(ss[1],ss[2]));ratio=e2/e1 if e1 else None
    at=max(range(400),key=lambda i:abs(ss[1][i][key]-ss[2][i][key]));scale=max(abs(x[key]) for x in ss[2]);fraction=e2/scale if scale else None
    contraction=(e1<=D('1e-8') and e2<=D('1e-8')) or (ratio is not None and ratio<=D('.8'))
    resolution=e2<=D('1') if key=='GWL' else fraction is not None and fraction<=D('.01') if key.startswith('solute') else e2<=D('.1')
    if key.startswith('solute') and scale==0:resolution=True
    metrics[key]=dict(coarse_medium_max=e1,medium_fine_max=e2,ratio=ratio,finest_series_scale=scale,relative_to_finest_scale=fraction,worst_day=at+1,contraction_screen_pass=contraction,resolution_screen_pass=resolution,
     empirical_log2_order=math.log2(float(e1/e2)) if e1>0 and e2>0 and ratio<D(1) else None)
   comparisons.append(dict(project=name,family=family,status='EXECUTED',labels=labels,metrics=metrics,all_screens_pass=all(v['contraction_screen_pass'] and v['resolution_screen_pass'] for v in metrics.values())))
 save('refinement_norms.json',comparisons)
 with (ev/'forcing_discontinuities.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(events[0]));w.writeheader();w.writerows(events)
 print(json.dumps(dict(clean_release=clean,refinement=[dict(project=x['project'],family=x['family'],status=x['status'],all_screens_pass=x.get('all_screens_pass')) for x in comparisons]),default=str))
if __name__=='__main__':main()
