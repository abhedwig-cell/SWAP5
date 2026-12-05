"""Read and preserve the bounded local-phase batch; never rerun a model."""
import json,struct,subprocess
from pathlib import Path
from preserve_representative import RAW,CENTRAL
from run import ROOT,sha

def read(name):return json.loads((RAW/name/'result.json').read_text())
def write(path,value):path.write_text(json.dumps(value,indent=2)+'\n')
def main():
 statistics=[]
 for o in ('O0','O2'):
  transfer=read('matrix-phase-transfer-'+o+'-253');life=read('matrix-phase-lifecycle-'+o+'-254')
  short=read('matrix-phase-short-'+o+'-255');topology=read('groundwater-topology-'+o+'-265')
  independent=read('matrix-phase-independent-'+o+'-264');default=read('matrix-phase-default-'+o+'-263')
  assert transfer['complete']and transfer['audits_complete']and transfer['transfer_physical_and_history_words_exact']
  assert life['complete']and independent['complete']and independent['consistent_matrix_phase']and default['complete']
  assert not short['complete']and short['outcome']=='MODEL_REFUSAL'
  assert read('matrix-phase-temporal-'+o+'-257')['outcome']=='MODEL_REFUSAL'
  assert read('matrix-phase-growth-'+o+'-261')['outcome']=='MODEL_REFUSAL'
  assert topology['complete']and topology['independent_literal_option1_exact']
  previous=read('source-window-default-'+o+'-232');assert default['files']==previous['files']
  for name in default['files']:
   assert(RAW/('matrix-phase-default-'+o+'-263')/name).read_bytes()==(RAW/('source-window-default-'+o+'-232')/name).read_bytes()
  line=next(x for x in independent['runs']['hot']['stdout'].splitlines()if x.strip().startswith('INDEPENDENT_APPLICATION_PASS '))
  v=line.split();numbers=list(map(float,v[2:]));assert len(numbers)==7 and abs(numbers[4])<=1e-9
  for name in ('hot-final.bin','cold-final.bin'):
   path=RAW/('matrix-phase-independent-'+o+'-264')/name;assert sha(path)==independent['files'][name]['sha256']
  assert(RAW/('matrix-phase-independent-'+o+'-264')/'hot-final.bin').read_bytes()==(RAW/('matrix-phase-independent-'+o+'-264')/'cold-final.bin').read_bytes()
  origin=RAW/('matrix-phase-short-'+o+'-255')/'hot.bin-refusal-origin.bin'
  assert struct.unpack_from('<d',origin.read_bytes(),88)[0]==300.46000000000004
  for source in topology['compile']['argv']:
   path=Path(source)
   if path.suffix=='.f90':
    expected=topology['probe_sha256']if path.name=='probe.f90'else topology['projection_sha256']
    assert sha(path)==expected
    target=RAW/('groundwater-topology-'+o+'-265')/path.name
    if target.exists():assert target.read_bytes()==path.read_bytes()
    else:target.write_bytes(path.read_bytes())
  application=dict(initial_stock_cm=numbers[0],final_stock_cm=numbers[1],input_cm=numbers[2],rapid_outflow_cm=numbers[3],inventory_residual_cm=numbers[4],final_macro_cm=numbers[5],upper_macro_cm=numbers[6],maximum_native_seconds=max(x['seconds']for x in independent['runs'].values()))
  statistics.append(dict(optimization=o,original_refused_interval_pass=True,transfer_inventory_residual_cm=transfer['independent_interval_inventory_residual_cm'],rollback_smaller_retry_own_cold_exact=True,lifecycle_inventory_residual_cm=life['independent_inventory_residual_cm'],short_accepted_to_days=300.46000000000004,short_complete=False,independent_application=application,default181unit19routes_all11native_files_exact=True,groundwater_topology_jump_cm=topology['jumps_cm'][-1]))
 for stem in ('matrix-phase-transfer','matrix-phase-lifecycle','matrix-phase-independent','matrix-phase-default'):
  suffix={'matrix-phase-transfer':253,'matrix-phase-lifecycle':254,'matrix-phase-independent':264,'matrix-phase-default':263}[stem]
  a=read(stem+'-O0-'+str(suffix));b=read(stem+'-O2-'+str(suffix))
  assert a['files']==b['files'],stem
 name='PRIORITY04_LOCAL_MATRIX_PHASE'
 archive=CENTRAL/(name+'_EVIDENCE.zip');storage=CENTRAL/(name+'_STORAGE_RECEIPT.json')
 if not archive.exists():
  patterns=['*'+str(i)for i in range(252,266)]
  subprocess.run(['python','-B',str(ROOT/'tests/macro_core/archive_selected.py'),'--name',name,'--patterns',*patterns],cwd=ROOT,check=True)
 saved=json.loads(storage.read_text());assert sha(archive)==saved['sha256']and saved['all_bodies_verified']
 receipt=dict(scope='Explicit local-matrix-phase-v4physical option, original selected transfer/rollback/native qualification and independent integrated application; original full period remains refused.',physical_operator='manual-darcy-local-matrix-phase-v4',original_parameter_id=509701,statistics=statistics,production_growth_extension_withdrawn=True,groundwater_topology_contract='integration/macro-core-priority04/GROUNDWATER_TOPOLOGY_CONTRACT.md',frozen_component251_archive='PRIORITY04_SOURCE_WINDOW_ORIGINAL_DAY300_EVIDENCE.zip',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),archive=archive.name,archive_sha256=saved['sha256'],MACRO_CORE_READY=False,canonical_admitted=False,full_macro_goal_achieved=False)
 write(CENTRAL/(name+'_RECEIPT.json'),receipt)
 statuspath=ROOT/'integration/macro-core-priority04/STATUS.json';status=json.loads(statuspath.read_text())
 status.update(status='LOCAL_MATRIX_PHASE_SELECTED_PASS_ORIGINAL_GROUNDWATER_TOPOLOGY_REFUSAL',scope=receipt['scope'],next_action='Quantify actual main/perched groundwater drainage response at the original disappearing gap, preserve temporal/mass/budget guards; continue bounded independent core/portable admission qualification without another full period replay.')
 status['production_delta']=sorted(set(status['production_delta'])|{'src/process/macropore/mod_ppa_wu05a6_saturated_sources.f90'})
 status['source_window_proposal']['fresh_original_period230_running']=False
 status['original_day300']={'accepted_to_days':300.36600000000004,'global_inventory_residual_cm':2.231570483957057e-11,'full_period_pass':False,'receipt':'integration/macro-complete01/PRIORITY04_SOURCE_WINDOW_ORIGINAL_DAY300_RECEIPT.json'}
 status['local_matrix_phase']=dict(receipt='integration/macro-complete01/'+name+'_RECEIPT.json',archive_sha256=saved['sha256'],statistics=statistics,full_period_pass=False)
 write(statuspath,status)
 centralpath=CENTRAL/'STATUS.json';cs=json.loads(centralpath.read_text());cs.update(stage=status['status'],current_hypothesis=status['scope'],next_action=status['next_action'],local_matrix_phase=status['local_matrix_phase']);write(centralpath,cs)
 reconcilepath=ROOT/'integration/macro-core-priority04/CANONICAL_INPUT_SOURCE_RECONCILIATION.json';reconcile=json.loads(reconcilepath.read_text())
 canonical=subprocess.check_output(['git','rev-parse','origin/integration/f-ci-canonical'],cwd=ROOT,text=True).strip();tree=subprocess.check_output(['git','rev-parse',canonical+':src'],cwd=ROOT,text=True).strip()
 assert tree==reconcile['original_src_tree'];reconcile['feature_source_delta']={x:sha(ROOT/x)for x in status['production_delta']}
 reconcile['latest_canonical_observation']=dict(commit=canonical,src_tree=tree,source_tree_unchanged=True,canonical_admission_claim=False,status_scope='Calendar59 admitted PR1852; bounded original mean7table60qualified, its admission pending. No macro inheritance.')
 write(reconcilepath,reconcile)
 print('LOCAL_MATRIX_PHASE_BOUNDED_CHECKPOINT_PRESERVED',saved['sha256'])
if __name__=='__main__':main()
