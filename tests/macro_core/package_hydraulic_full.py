"""Read both actual original481-day trajectories, native bodies and cold windows."""
import json,math,subprocess
from pathlib import Path
from preserve_representative import RAW,CENTRAL
from certified_original_period import Inventory
from run import ROOT,sha

def read(name):return json.loads((RAW/name/'result.json').read_text())
def write(path,d):path.write_text(json.dumps(d,indent=2)+'\n')

def main():
 initial=RAW/'original-initialization-003/result.json';inv=Inventory(initial,509801)
 statistics=[];trajectories=[];cold=[]
 for opt in ('O0','O2'):
  d=read('hydraulic-wall-original-period-'+opt+'-300');assert d['complete']and d['full_inclusive_period_pass']and d['final_endpoint_days']==481 and d['parameter_id']==509801
  parent=read('hydraulic-wall-own-prefix-'+opt+'-294');assert parent['complete']and sha(RAW/('hydraulic-wall-own-prefix-'+opt+'-294')/'result.json')==d['continued_prefix_receipt_sha256']
  all_days=parent['days']+d['days'];assert [x['day']for x in all_days]==list(range(1,481))
  maximum=0.0
  for row in all_days:
   child=Path(row['receipt_path']);assert row['complete']and sha(child)==row['receipt_sha256']
   assert row['run']['returncode']==0 and row['run']['seconds']<=20
   for name,item in row['files'].items():assert sha(child.parent/name)==item['sha256']
   boundary=child.parent/('day-final.bin'if row['day']==480 else'day-final.bin-day-'+str(row['day']+1)+'.bin')
   residual=math.fsum([inv(boundary),-inv.initial,-row['total_in_to_boundary_cm'],row['total_out_to_boundary_cm']])
   assert abs(residual)<=1e-9 and abs(residual-row['original_initial_boundary_inventory_residual_cm'])<=1e-12
   maximum=max(maximum,abs(residual),row['maximum_original_initial_observed_interval_residual_cm'])
  final=read('hydraulic-wall-final-cold-'+opt+'-318');assert final['complete']and final['final_hot_cold_native_exact']and final['own480boundary_exact']
  first=read('hydraulic-wall-day232-cold-'+opt+'-303');assert first['complete']
  events=[event for row in all_days for event in row['endpoint_events']];assert [event[0]for event in events]==[232,481]
  statistics.append(dict(optimization=opt,initial_inventory_cm=inv.initial,maximum_original_initial_inventory_residual_cm=maximum,maximum_daily_native_seconds=max(x['run']['seconds']for x in all_days),total_input_cm=all_days[-1]['total_in_to_boundary_cm'],total_output_cm=all_days[-1]['total_out_to_boundary_cm'],final_inventory_cm=inv(Path(all_days[-1]['receipt_path']).parent/'day-final.bin'),harvest_events=events,final_hot_boundary_window_native_seconds=final['run']['seconds'],final_hot_cold_inventory_residual_cm=final['independent_window_inventory_residual_cm'],own_cold_boundaries=[1,65,66,67,232,480]))
  trajectories.append(all_days);cold.append(final)
 assert all(a['files']==b['files']and a['day']==b['day']for a,b in zip(*trajectories))
 assert cold[0]['files']==cold[1]['files']
 name='PRIORITY04_HYDRAULIC_WALL_ORIGINAL_O0'
 if not(CENTRAL/(name+'_EVIDENCE.zip')).exists():subprocess.run(['python','-B',str(ROOT/'tests/macro_core/archive_selected.py'),'--name',name,'--patterns','hydraulic-wall-original-period-O0-300','hydraulic-wall-final-cold-O0-304','*310','*311','*313','*315','*318','original-initialization-003'],cwd=ROOT,check=True)
 storage=json.loads((CENTRAL/(name+'_STORAGE_RECEIPT.json')).read_text());o2=json.loads((CENTRAL/'PRIORITY04_HYDRAULIC_WALL_ORIGINAL_O2_STORAGE_RECEIPT.json').read_text())
 for item in (storage,o2):assert sha(CENTRAL/item['archive'])==item['sha256']and item['all_bodies_verified']
 receipt=dict(scope='Bounded v5water/calendar macropore core: authentic own-original-initial inclusive481days, independently reread every saved boundary inventory, all480daily native sets exact O0/O2, selected own cold windows and both harvest events. Daily native chaining with linked original cumulative history, not a single uninterrupted481dayprocess. No literal thermal PDE/output, broader historical combination, field calibration or canonical admission claim.',parameter_id=509801,physical_operator='hydraulic-potential-wall-v5',statistics=statistics,archives=[{k:x[k]for k in ('archive','sha256','bytes')}for x in (storage,o2)],own67_portable_receipt='PRIORITY04_HYDRAULIC_WALL_OWN67_PORTABLE_RECEIPT.json',runtime_receipt='PRIORITY04_HYDRAULIC_WALL_RUNTIME_RECEIPT.json',local_and_portable_core_qualified=True,full_selected_original_application_pass=True,MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE=False,canonical_admitted=False,full_macro_goal_achieved=False)
 write(CENTRAL/'PRIORITY04_HYDRAULIC_WALL_FULL_RECEIPT.json',receipt)
 p=ROOT/'integration/macro-core-priority04/STATUS.json';d=json.loads(p.read_text());d.update(status='HYDRAULIC_WALL_V5_FULL_SELECTED_APPLICATION_QUALIFIED_CANONICAL_ADMISSION_PENDING',scope=receipt['scope'],next_action='Qualify affected canonical preservation/admission seams for this exact source; maintain closed predecessor authority and no automatic inheritance for changed source.')
 d['hydraulic_wall_runtime'].update(full481='O0_O2_PASS',full_receipt='integration/macro-complete01/PRIORITY04_HYDRAULIC_WALL_FULL_RECEIPT.json',full_statistics=statistics);write(p,d)
 p=CENTRAL/'STATUS.json';s=json.loads(p.read_text());s.update(stage=d['status'],current_hypothesis=d['scope'],next_action=d['next_action'],hydraulic_wall_runtime=receipt);write(p,s)
 print('HYDRAULIC_WALL_FULL_SELECTED_APPLICATION_O0_O2_QUALIFIED',statistics)

if __name__=='__main__':main()
