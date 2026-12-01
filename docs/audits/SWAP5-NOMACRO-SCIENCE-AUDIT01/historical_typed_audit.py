"""Independent primitive inventories and retained typed-route reference witness.

Historical typed Hupsel is NOT the fixed-RC3 hybrid route. Never rebind evidence.
"""
import argparse,csv,hashlib,io,json,subprocess,tarfile
from decimal import Decimal as D,getcontext
from pathlib import Path
getcontext().prec=60
PIN='306589fea3353cde0fe61d04d018d3bf93cef759'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 path='integration/dataqual15_hupsel/SPRINT03_SCIENCE_EVIDENCE.tar.xz';b=subprocess.check_output(['git','-C',str(a.repo),'show',PIN+':'+path]);t=tarfile.open(fileobj=io.BytesIO(b));ident={}
 def read(n):
  raw=t.extractfile(n).read();ident[n]=hashlib.sha256(raw).hexdigest();return raw
 def csvrows(n):return list(csv.DictReader([l for l in read(n).decode().splitlines() if l.strip() and not l.startswith('*')]))
 native=csvrows('native/native-dtmax-0.01/budget.csv');state=csvrows('native/native-dtmax-0.01/state.csv');ref=csvrows('original/dtmax-0.0003125/result_output.csv');bounds=json.loads(read('science/FROZEN_BOUNDS_BEFORE_HOLDOUT.json'),parse_float=D)
 ordinary={};excluded=[]
 for r in native:
  start,end=D(r['t0_day']),D(r['t1_day'])
  if end-start!=1:excluded.append(dict(t0=start,t1=end,reason='NOT_ONE_DAILY_WINDOW'));continue
  day=int(end);assert day not in ordinary;ordinary[day]=r
 water=sum(D(r['theta'])*D(r['dz_cm']) for r in state);salt=sum(D(r['dissolved_mg_cm2'])+D(r['sorbed_mg_cm2']) for r in state)
 last=ordinary[max(ordinary)];watererr=water-D(last['water_end_cm']);salterr=salt-D(last['solute_end_mg_cm2'])
 mapping={'water_global':('water_end_cm','WTOT'),'solute_stock':('solute_end_mg_cm2','S_STOT'),'actual_transpiration':('actual_transpiration_cm','TACT'),'oxygen':('oxygen_reduction_cm','TREDWET'),'drought':('drought_reduction_cm','TREDDRY'),'potential_transpiration':('potential_transpiration_cm','TPOT'),'drainage':('drainage_cm','DRN')}
 results={}
 for metric,(nf,rf) in mapping.items():
  values=[(day,abs(D(row[nf])-D(ref[day][rf]))) for day,row in ordinary.items()];day,value=max(values,key=lambda x:x[1]);limit=D(bounds[metric]['limit']);results[metric]=dict(maximum_error=value,day=day,frozen_limit=limit,inside_frozen_limit=value<=limit)
 wr=[D(r['water_end_cm'])-D(r['water_start_cm'])-D(r['water_in_cm'])+D(r['water_out_cm']) for r in ordinary.values()]
 sr=[D(r['solute_end_mg_cm2'])-D(r['solute_start_mg_cm2'])-D(r['solute_in_mg_cm2'])+D(r['solute_out_mg_cm2']) for r in ordinary.values()]
 output=dict(scope='HISTORICAL_TYPED_HUPSEL_FINE_DTMAX0.01_COUNTERFACTUAL_NOT_RC3_NOT_CURRENT_CANONICAL_EXECUTION',source_archive=path,source_archive_sha256=hashlib.sha256(b).hexdigest(),member_hashes=ident,
   daily_windows=len(ordinary),excluded_windows=excluded,primitive_final_water_cm=water,primitive_final_solute_mg_cm2=salt,primitive_minus_receipt_water_cm=watererr,primitive_minus_receipt_solute_mg_cm2=salterr,
   independent_daily_water_max_cm=max(map(abs,wr)),independent_daily_solute_max_mg_cm2=max(map(abs,sr)),metrics=results,
   scientific_promotion='REFUSED_RETAINED_DIFFERENCES_EXCEED_FROZEN_BOUNDS',causal_attribution='INCONCLUSIVE',current_route_defect_inferred=False)
 a.output.write_text(json.dumps(output,indent=2,default=str)+'\n');print(json.dumps(results,default=str))
if __name__=='__main__':main()
