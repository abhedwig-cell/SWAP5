"""Persist actual CI and original-initial failures without mixing their roles."""
import json,struct,subprocess
from pathlib import Path
from preserve_representative import RAW,CENTRAL
from run import ROOT,sha

def read(name):return json.loads((RAW/name/'result.json').read_text())
def write(path,d):path.write_text(json.dumps(d,indent=2)+'\n')
def main():
 ci=read('portable-ci-validation-280');assert ci['complete']and len(ci['hosts'])==2
 statistics=[]
 for o in ('O0','O2'):
  for family,number in (('default',270),('representative',271),('independent',272)):
   d=read('portable-common-'+family+'-'+o+'-'+str(number));assert d['complete']
   assert all(x in d['flags']for x in ('-ffp-contract=off','-march=x86-64','-mtune=generic'))
   if family!='default':assert d['consistent_matrix_phase']
  original=read('matrix-phase-own-initial-'+o+'-273');assert not original['complete']
  run=original['runs']['forcing-window-day'];assert run['returncode']!=0
  assert original['macro_hydraulic_profile']['parameter_id']==509701 and not original['macro_hydraulic_profile']['source_state_transfer']
  origin=RAW/('matrix-phase-own-initial-'+o+'-273')/(Path(run['argv'][4]).name+'-refusal-origin.bin')
  assert struct.unpack_from('<q',origin.read_bytes(),24)[0]==509701
  clock=struct.unpack_from('<d',origin.read_bytes(),88)[0];assert clock==.20214142135623747
  diagnostic=read('matrix-phase-own-refusal-'+o+'-279');assert diagnostic['outcome']=='MODEL_REFUSAL'
  assert'ANDELST_NEWTON'in diagnostic['run']['stdout']and'ANDELST_BOOTSTRAP_REFUSAL ADMITTED'in diagnostic['run']['stdout']
  limit=read('matrix-phase-limit-'+o+'-282');assert limit['complete']and not limit['physical_correction_qualified']
  lines=limit['run']['stdout'].splitlines()
  contacts=[list(map(float,x.split()[1:]))for x in lines if x.strip().startswith('LOCAL_PHASE_LIMIT_CONTACT ')]
  jump=list(map(float,next(x for x in reversed(lines)if x.strip().startswith('LOCAL_PHASE_LIMIT_JUMP ')).split()[1:]))
  oracle=sum(v[1]*v[5]*(v[3]-v[4])for v in contacts)
  assert abs(jump[1]-oracle)<1e-8
  statistics.append(dict(optimization=o,fresh_original_accepted_to_days=clock,original_first_day_complete=False,own65_66_reached=False,forward_zero_head_gap_cm_day=jump[1],independent_contact_head_representation_gap_cm_day=oracle,source_owner_sha256=sha(origin),actual_refusal_native_seconds=diagnostic['run']['seconds']))
 for family,number in (('default',270),('representative',271),('independent',272)):
  assert read('portable-common-'+family+'-O0-'+str(number))['files']==read('portable-common-'+family+'-O2-'+str(number))['files']
 assert statistics[0]['source_owner_sha256']==statistics[1]['source_owner_sha256']
 name='PRIORITY04_PORTABLE_CORE_AND_OWN_INITIAL'
 target=CENTRAL/(name+'_EVIDENCE.zip')
 if not target.exists():subprocess.run(['python','-B',str(ROOT/'tests/macro_core/archive_selected.py'),'--name',name,'--patterns',*['*'+str(i)for i in range(266,283)]],cwd=ROOT,check=True)
 storage=json.loads((CENTRAL/(name+'_STORAGE_RECEIPT.json')).read_text());assert sha(target)==storage['sha256']and storage['all_bodies_verified']
 receipt=dict(scope='Bounded dual-host common-arithmetic core/applications qualified; actual new-model original initialization refuses on first day. These are separate roles and no full application/release admission.',physical_operator='manual-darcy-local-matrix-phase-v4',parameter_id=509701,portable_ci=ci,local_statistics=statistics,first_ci_negative_retained=True,fixture275_277_roles='275old selected_end>2fixture refusal (its original generic MODEL_REFUSAL label is not a hydraulic claim);277missing explicit next-day scope before bootstrap initialization. Both retained, zero HeadCalc.279uses exact own clock and reproduces real hydraulic refusal.',physical_diagnosis='Candidate v2/v4 composition uses mean hydrostatic macro pressure over wetted wall only on the unsaturated side, while saturated side uses clipped cell-centre pressure. Same coefficients but nonvanishing partial-contact gap at h=0. This is a candidate composition inconsistency, not proof of an original source-law defect or a missing Jacobian term.',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),archive=target.name,archive_sha256=storage['sha256'],MACRO_CORE_READY=False,canonical_admitted=False,full_macro_goal_achieved=False)
 write(CENTRAL/(name+'_RECEIPT.json'),receipt)
 statuspath=ROOT/'integration/macro-core-priority04/STATUS.json';status=json.loads(statuspath.read_text())
 status.update(status='PORTABLE_BOUNDED_CORE_PASS_LOCAL_PHASE_OWN_INITIAL_FORWARD_GAP',scope=receipt['scope'],next_action='Use manual same-height hydraulic-head definitions to declare a common conservative wall exchange across partial saturation; prove equilibrium, zero-head/contact limits and tangent before changing production or repeating original prefix.')
 status['portable_bounded_core']=dict(receipt='integration/macro-complete01/'+name+'_RECEIPT.json',ci_source_head=ci['source_head'],ci_run_id=ci['run_id'],dual_host_actual_artifacts_verified=True,scope='Existing v4representatives/independent application only, no original-initial qualification.')
 status['local_matrix_phase']['fresh_original_initial']=statistics
 write(statuspath,status)
 centralpath=CENTRAL/'STATUS.json';c=json.loads(centralpath.read_text());c.update(stage=status['status'],current_hypothesis=status['scope'],next_action=status['next_action'],portable_bounded_core=status['portable_bounded_core'],local_matrix_phase=status['local_matrix_phase']);write(centralpath,c)
 print('PORTABLE_CORE_AND_OWN_INITIAL_ROLES_PRESERVED',storage['sha256'])
if __name__=='__main__':main()
