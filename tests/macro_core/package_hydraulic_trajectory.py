"""Preserve the authentic v5 own65/66 trajectory and actual portable artifacts."""
import json,subprocess
from preserve_representative import RAW,CENTRAL
from run import ROOT,sha

def read(name):return json.loads((RAW/name/'result.json').read_text())
def write(path,d):path.write_text(json.dumps(d,indent=2)+'\n')

def main():
 ds=[read('hydraulic-wall-own-prefix-'+o+'-294')for o in ('O0','O2')]
 assert all(d['complete']and d['final_endpoint_days']==67.002 and d['parameter_id']==509801 and not d['full_inclusive_period_pass']for d in ds)
 assert all(a['files']==b['files']and a['day']==b['day']for a,b in zip(ds[0]['days'],ds[1]['days']))
 statistics=[]
 for opt,d in zip(('O0','O2'),ds):
  assert len(d['days'])==66
  for row in d['days']:
   child=__import__('pathlib').Path(row['receipt_path']);assert sha(child)==row['receipt_sha256']
   for name,item in row['files'].items():assert sha(child.parent/name)==item['sha256']
  cold=[]
  for day,number in ((65,296),(66,297),(67,298)):
   r=read('hydraulic-wall-day'+str(day)+'-cold-'+opt+'-'+str(number));assert r['complete'];cold.append(r)
  statistics.append(dict(optimization=opt,own_original_initial_endpoint_days=67.002,maximum_daily_native_seconds=max(x['run']['seconds']for x in d['days']),maximum_original_initial_observed_interval_residual_cm=max(x['maximum_original_initial_observed_interval_residual_cm']for x in d['days']),exact_own_cold_boundaries=[65,66,67],all_daily_native_files_O0_O2_exact=True))
 ci=read('hydraulic-wall-ci-validation-299');assert ci['complete']and ci['physical_operator']=='hydraulic-potential-wall-v5'and len(ci['hosts'])==2
 name='PRIORITY04_HYDRAULIC_WALL_OWN67_PORTABLE'
 if not(CENTRAL/(name+'_EVIDENCE.zip')).exists():subprocess.run(['python','-B',str(ROOT/'tests/macro_core/archive_selected.py'),'--name',name,'--patterns',*['*'+str(i)for i in range(294,300)]],cwd=ROOT,check=True)
 storage=json.loads((CENTRAL/(name+'_STORAGE_RECEIPT.json')).read_text());assert sha(CENTRAL/storage['archive'])==storage['sha256']
 receipt=dict(scope='Actual509801original day0to67.002 and exact own65/66/67cold, O0/O2; separately actual dual-host bounded v5 core/independent applications. No full481, literal thermal equivalence or canonical admission claim.',statistics=statistics,portable=ci,archive=storage['archive'],archive_sha256=storage['sha256'],MACRO_CORE_READY=False,canonical_admitted=False,full_macro_goal_achieved=False)
 write(CENTRAL/(name+'_RECEIPT.json'),receipt)
 p=ROOT/'integration/macro-core-priority04/STATUS.json';d=json.loads(p.read_text());d.update(status='HYDRAULIC_WALL_V5_OWN67_AND_PORTABLE_PASS',scope=receipt['scope'],next_action='Continue one fixed original application from exact own67boundary and linked original cumulative history, O0/O2. Preserve20seconds per daily route, stop on first failure; no source/physics/budget change.')
 d['hydraulic_wall_runtime'].update(own65_66='PASS',v5_portable='PASS',own67_statistics=statistics,own67_portable_receipt='integration/macro-complete01/'+name+'_RECEIPT.json',full481='NOT_RUN')
 write(p,d)
 p=CENTRAL/'STATUS.json';c=json.loads(p.read_text());c.update(stage=d['status'],current_hypothesis=d['scope'],next_action=d['next_action'],hydraulic_wall_runtime=d['hydraulic_wall_runtime']);write(p,c)
 print('HYDRAULIC_WALL_OWN67_AND_PORTABLE_PRESERVED',storage['sha256'])

if __name__=='__main__':main()
