"""Read exact public transaction endpoints, original bundle reuse and raw custody."""
from contextlib import ExitStack
import hashlib,json,subprocess
from pathlib import Path
from analytical_hydraulic_archives import Archive
from explicit_bottom9_archive_science import ReadView
from implicit_ria12_archive_science import transactions
from implicit_ria12_noheat_transaction_science import observe as endpoints
from implicit_ria12_noheat_capture import source as source_capture
from implicit_ria12_means_capture import controller
from ria12_temperature_routes_accepted_platform import AcceptedPlatform,STEM as SDK_STEM
from frost_boundary_git_archive import GitArchiveSource
from ria12_aquifer_composition_science import WIN_STEM as PRIMARY_WIN,WIN_SHA as PRIMARY_WIN_SHA,PORTABLE as PRIMARY_PORTABLE,reuse
R=Path(__file__).resolve().parents[2]
SOURCE='a56b4f51f3815e96f56539279186503270b3875a'
WIN_STEM='RIA_AQUIFER27_WINDOWS_PUBLIC_TRANSACTIONS_RAW_V1'
WIN_SHA='da391be079607aa2013b49a028f01bdb94eb4e1250d975cd69b7650c1c9fada6'
PORTABLE={'O0':(15486125878,'a25f071fca3e1d12eaaf285d8150b03924ea2a64ebf1202a410c355c08faa1e4'),'O2':(15484347816,'dba9346a0cf29468587e717066a3a72ae4bf7d5810aa018c044b860978ca8bce')}
RUN=46639623458
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def audit(proof,platform):
 assert platform in ['Windows','Ubuntu']
 assert not git('diff','--name-only',SOURCE,'HEAD','--','app','src','tools','reference')
 reports=[];captures=[];restorations=[]
 with ExitStack() as stack:
  if platform=='Windows':
   shared=Archive(proof,WIN_STEM,stack);assert shared.record['sha256']==WIN_SHA
   primary_shared=Archive(proof,PRIMARY_WIN,stack);assert primary_shared.record['sha256']==PRIMARY_WIN_SHA
   captured=source_capture(shared,stack,SOURCE,'actual-source-custody');captured.update(controller(shared,stack,SOURCE,'actual-controller-source'));captures.append(captured)
  else:dependencies=Archive(GitArchiveSource(R,'306589fea3353cde0fe61d04d018d3bf93cef759'),SDK_STEM,stack)
  for opt in ['O0','O2']:
   with ExitStack() as current:
    if platform=='Windows':
     store=shared;primary=primary_shared;root='windows/'+opt+'/transactions';profiles='windows/'+opt+'/observations/profiles';producer='184bd0a5849286c90e274628cbb1af4429e0ae98'
     original_batch=json.loads(primary.get('windows/'+opt+'/observations/BATCH.json'))
    else:
     store=Archive(proof,'RIA_AQUIFER27_FIRST_SUCCESS_TRANSACTIONS_UBUNTU_'+opt+'_ORIGINAL_V1',current)
     assert (store.record['official_artifact_id'],store.record['sha256'])==PORTABLE[opt]
     assert store.record['original_run']==RUN and store.record['actual_scientific_producer']==SOURCE
     primary=Archive(proof,'RIA_AQUIFER27_FIRST_SUCCESS_UBUNTU_'+opt+'_ORIGINAL_V1',current)
     assert (primary.record['official_artifact_id'],primary.record['sha256'])==PRIMARY_PORTABLE[opt]
     root='transactions';profiles='runtime/profiles';producer='5384eafc1db12ed1794de495492b4169233131f2';original_batch=json.loads(primary.get('runtime/BATCH.json'))
     captured=source_capture(store,current,SOURCE);captured.update(controller(store,current,SOURCE,'controller-source'));captures.append(captured)
     workflow='.github/workflows/nomacro-ria-aquifer-composition27-transactions-ubuntu.yml'
     assert store.get('actual-workflow.yml')==git('show',SOURCE+':'+workflow) and store.get('actual-workflow-git-blob.txt').decode().strip()==git('rev-parse',SOURCE+':'+workflow).decode().strip()
     restored=json.loads(store.get('actual-original-runtime-restoration.json'))
     assert restored['actual_restore_source']==SOURCE and restored['actual_binary_producer']==producer
     assert restored['original_artifact_id']==PRIMARY_PORTABLE[opt][0] and restored['original_artifact_sha256']==PRIMARY_PORTABLE[opt][1]
     assert restored['original_root_preserved']=='/home/runner/work/_temp/proof27' and restored['SOURCE_BUILD_or_checkpoint_envelopes_rewritten'] is False
     assert restored['compiler_executions']==restored['model_executions']==0
     for name,item in restored['files'].items():
      raw=primary.get(name);assert len(raw)==item['bytes'] and SHA(raw)==item['sha256']
     restorations.append(reuse(store,AcceptedPlatform(dependencies,opt),opt,SOURCE))
    raw=store.get(root+'/BATCH.json');batch=json.loads(raw)
    assert batch['status']=='TWENTY_TWO_ACTUAL_PUBLIC_RIA_AQUIFER_DISCARD_REPLAY_ACCEPT_RECOVERY_COMPLETE_NATIVE_PASS'
    assert batch['actual_observer']==SOURCE and batch['actual_binary_producer']==producer
    assert batch['platform']==platform and batch['optimization']==opt
    assert batch['compiler_executions']==batch['full_periods_replayed']==0
    assert batch['actual_public_transactions']==22 and batch['actual_native_endpoints']==88 and batch['actual_transaction_trial_days']==66
    assert len(batch['contexts'])==22 and [v['case'] for v in batch['contexts']]==[v['case'] for v in original_batch['contexts']]
    for record,original in zip(batch['contexts'],original_batch['contexts']):
     slot=record['slot'];assert slot==original['actual_output_slot']
     profile=profiles+'/'+slot;controls=root+'/'+slot
     observed=json.loads(store.get(controls+'/RESULT.json'))
     assert observed['actual_observer']==SOURCE and observed['actual_binary_producer_source']==observed['actual_profile_source']==producer
     assert observed['actual_BUILD_sha256']==record['actual_build_sha256']==original['actual_BUILD_sha256']
     assert SHA(store.get(controls+'/RESULT.json'))==record['actual_transaction_RESULT_sha256']
     basic=transactions(store,controls,primary,profile)
     complete=endpoints(ReadView(primary,profile),ReadView(store,controls))
     assert complete==record['complete_four_native_endpoints']
     reports.append(dict(case=record['case'],optimization=opt,actual_binary_producer=producer,actual_transaction_observer=SOURCE,complete_public_transactions=basic,complete_native_endpoints=complete))
 assert len(reports)==44
 return dict(status='INDEPENDENT44_ACTUAL_PUBLIC_AQUIFER_RIA_TRANSACTIONS_ALL176_NATIVE_ENDPOINTS_EXACT_PASS',platform=platform,contexts=reports,source_captures=captures,exact_original_runtime_reuse=restorations,public_transactions=44,complete_native_endpoints=176,actual_transaction_trial_days=132,compiler_executions=0,full_periods_replayed=0)
