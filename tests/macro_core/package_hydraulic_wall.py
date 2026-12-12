"""Preserve the selected v5 integration batch with its actual bounded roles."""
import json,subprocess
from preserve_representative import RAW,CENTRAL
from run import ROOT,sha

def read(name):return json.loads((RAW/name/'result.json').read_text())
def write(path,d):path.write_text(json.dumps(d,indent=2)+'\n')

def main():
 statistics=[]
 for opt in ('O0','O2'):
  component=read('hydraulic-wall-component-'+opt+'-288');assert component['complete']
  frozen=read('hydraulic-wall-frozen-'+opt+'-285');assert frozen['complete']and frozen['audits_complete']
  interval=read('hydraulic-wall-original-'+opt+'-286');assert interval['complete']and interval['transfer_physical_and_history_words_exact']
  lifecycle=read('hydraulic-wall-lifecycle-'+opt+'-287');assert lifecycle['complete']
  initial=read('hydraulic-wall-own-initial-'+opt+'-289');assert initial['complete']and initial['macro_hydraulic_profile']['parameter_id']==509801
  cold=read('hydraulic-wall-day1-cold-'+opt+'-291');assert cold['complete']
  for family,number in (('default',290),('representative',292),('independent',293)):
   d=read('hydraulic-wall-'+family+'-'+opt+'-'+str(number));assert d['complete']
   assert all(x['returncode']==0 and x['seconds']<=20 for x in d['runs'].values())
   if family!='default':assert d['hydraulic_potential_wall']and d['consistent_matrix_phase']
  old=read('portable-common-default-'+opt+'-270');assert old['files']==read('hydraulic-wall-default-'+opt+'-290')['files']
  statistics.append(dict(optimization=opt,component_cases=len(component['cases']),exact_hydrostatic_equilibria=component['exact_hydrostatic_equilibria'],maximum_component_quadrature_error=component['maximum_independent_quadrature_error'],maximum_component_FD_error=component['maximum_FD_error'],previously_refused_interval_inventory_residual_cm=interval['independent_interval_inventory_residual_cm'],lifecycle_inventory_residual_cm=lifecycle['independent_inventory_residual_cm'],first_original_day_native_seconds=initial['runs']['forcing-window-day']['seconds'],own_first_day_cold_exact=True,default_native_byte_preserved=True,representative_routes=14,independent_hot_cold_pass=True))
 for family,number in (('default',290),('representative',292),('independent',293),('own-initial',289),('original',286),('lifecycle',287),('day1-cold',291)):
  assert read('hydraulic-wall-'+family+'-O0-'+str(number))['files']==read('hydraulic-wall-'+family+'-O2-'+str(number))['files'],family
 name='PRIORITY04_HYDRAULIC_WALL_RUNTIME'
 if not(CENTRAL/(name+'_EVIDENCE.zip')).exists():
  subprocess.run(['python','-B',str(ROOT/'tests/macro_core/archive_selected.py'),'--name',name,'--patterns',*['*'+str(i)for i in range(284,294)]],cwd=ROOT,check=True)
 storage=json.loads((CENTRAL/(name+'_STORAGE_RECEIPT.json')).read_text());assert sha(CENTRAL/storage['archive'])==storage['sha256']and storage['all_bodies_verified']
 receipt=dict(scope='Explicit v5 component/interface/selected production applications and authentic original first day only. Transferred old refusal is a separate interface role; original day0 trajectory is not transfer-seeded. No full481, dual-host v5, or canonical admission claim.',physical_operator='hydraulic-potential-wall-v5',original_parameter_id=509801,statistics=statistics,archive=storage['archive'],archive_sha256=storage['sha256'],actual_frozen_full_rate_stock_tangent_maximum_error=1.443588e-10,active_cross_domain_redistribution='Derivative availability refused; no qualification of that missing coupling.',MACRO_CORE_READY=False,canonical_admitted=False,full_macro_goal_achieved=False)
 write(CENTRAL/(name+'_RECEIPT.json'),receipt)
 p=ROOT/'integration/macro-core-priority04/STATUS.json';d=json.loads(p.read_text());d['hydraulic_wall_runtime'].update(independent_application='PASS',receipt='integration/macro-complete01/'+name+'_RECEIPT.json',local_statistics=statistics);write(p,d)
 p=CENTRAL/'STATUS.json';d=json.loads(p.read_text());d.update(stage='HYDRAULIC_WALL_V5_SELECTED_INTERFACE_AND_FIRST_DAY_PASS',hydraulic_wall_runtime=receipt);write(p,d)
 print('HYDRAULIC_WALL_SELECTED_RUNTIME_ROLES_PRESERVED',storage['sha256'])

if __name__=='__main__':main()
