"""Explicit test-only unchanged TSUM physics bridge, never general restart portability."""
import hashlib,json,struct,subprocess
from pathlib import Path
from prior_actor14 import verify_prior,PIN
R=Path(__file__).resolve().parents[2];CURRENT='795874c548cd403d47fb2a11bc7a88c8fac624ff';H=lambda b:hashlib.sha256(b).hexdigest()

def verify_compat(previous,current,previous_prefix,current_prefix,run,audit):
 from macro_biology14 import verify_bundle
 old,authority=verify_prior(previous);new,_=verify_bundle(current);assert new['project']['mode']==2
 audited=json.loads(Path(audit).read_bytes());assert audited['status']=='ACTUAL_FULL_JOINT_NATIVE_WEATHER_PHENOLOGY_ROOT_MASS_AUDIT_PASS'and audited['days']==481 and audited['original_actor_authority']['actual_binding']==old['binding']
 assert dict(old['project'],maximum_caller_interval_days=.002)==new['project']and old['material']==new['material']
 old_doc=json.loads((Path(previous)/'source'/old['manifest_name']).read_bytes());new_doc=json.loads((Path(current)/'source'/new['manifest_name']).read_bytes());assert dict(old_doc,maximum_caller_interval_days=.002)==new_doc
 assert {k:v for k,v in old['sources'].items()if k!=old['manifest_name']}=={k:v for k,v in new['sources'].items()if k!=new['manifest_name']}
 material=(Path(previous)/'input/native-input/material.bin').read_bytes();assert material==(Path(current)/'input/native-input/material.bin').read_bytes();assert struct.unpack_from('<d',material,64)[0]==.002
 changed={p for p in old['host_sources']if old['host_sources'][p]!=new['host_sources'][p]};assert changed=={'app/hybrid_water/macro_biology14.py','app/hybrid_water/biology_native14.py'}and set(old['host_sources'])==set(new['host_sources'])
 source='app/hybrid_water/macro_biology14.f90'
 def body(ref,path):return subprocess.check_output(['git','show',ref+':'+path],cwd=R).decode().replace('\r\n','\n')
 prior=body(PIN,source);present=body(CURRENT,source);edits=[
 (' real(real64)::root_amount14,potential_amount14,new_capacity14,initial_export14\n',' real(real64)::root_amount14,potential_amount14,new_capacity14,initial_export14\n real(real64)::caller_step14\n'),
 (' call get_command_argument(6,biology_input);call get_command_argument(7,diagnostic)\n',' call get_command_argument(6,biology_input);call get_command_argument(7,diagnostic)\n call get_command_argument(8,word);read(word,*,iostat=s)caller_step14\n call require(s==0.and.ieee_is_finite(caller_step14),\'explicit fixed caller step\')\n call require(caller_step14>=config%tiles(1)%parameters%min_step_duration.and. &\n  caller_step14<=material%values(3),\'caller step within unchanged material and kernel limits\')\n'),
 (' ins=0d0;outs=0d0;start=t0;dt=material%values(3)\n',' ins=0d0;outs=0d0;start=t0;dt=caller_step14\n')]
 recovered=prior
 for before,after in edits:assert recovered.count(before)==1;recovered=recovered.replace(before,after)
 assert recovered==present,'Any unreviewed physical driver change refuses compatibility'
 assert (R/source).read_text().replace('\r\n','\n')==present
 assert old['build']['optimization']==new['build']['optimization']and old['build']['flags']==new['build']['flags']
 before={r['source']:r for r in old['build']['compile']};after={r['source']:r for r in new['build']['compile']};assert set(before)==set(after)
 for path in before:
  if path!=source:assert before[path]['source_sha256']==after[path]['source_sha256']and before[path]['object_sha256']==after[path]['object_sha256'],path
 for folder,expected in [(previous_prefix,old['binding']),(current_prefix,new['binding'])]:
  result=json.loads((Path(folder)/'RESULT.json').read_bytes());assert result['status']=='EXPLICIT_PREFIX_COMPLETED'and result['accepted_day']==2 and result['binding']==expected
 assert (Path(previous_prefix)/'daily.jsonl').read_bytes()==(Path(current_prefix)/'daily.jsonl').read_bytes()
 for day in(1,2):
  for name in('native.bin','native.bin-initial.bin','native.bin-crop.bin','native.bin-crop-initial.bin'):assert(Path(previous_prefix)/f'day-{day:04d}'/name).read_bytes()==(Path(current_prefix)/f'day-{day:04d}'/name).read_bytes()
 rows=[json.loads(line)for line in(Path(run)/'daily.jsonl').read_text().splitlines()];assert len(rows)==481
 for day in range(1,482):
  folder=Path(previous_prefix if day<=2 else run)/f'day-{day:04d}';receipt=json.loads((folder/'NATIVE_EXECUTION14.json').read_bytes());assert receipt['binding']==old['binding']and receipt['argv'][-1]==''and len(receipt['argv'])==8 and receipt['returncode']==0 and not receipt['censored']and receipt['seconds']<=20
 return dict(role='EXPLICIT_TEST_ONLY_TSUM_SOURCE_COMPATIBILITY_NOT_NEW_FULL_MODEL_RUN',original_actor=authority,current_source_pin=CURRENT,previous_binding=old['binding'],current_binding=new['binding'],fixed_caller_argument_equals_original_material_step_exact=True,all_unchanged_compiled_physics_objects_exact=True,only_native_driver_edits=edits,current_first_two_whole_joint_days_and_history_exact=True,actual_original_full481_native_calls_validated=True,general_cross_build_checkpoint_portability_claim=False,public_wrong_build_refusal_must_remain=True,scope='Only this complete unchanged .002day TSUM physics. Current late cold/refusal test capsules are newly named and source-proved from retained old actors; original capsules/records remain untouched. No WOFOST refined trajectory inheritance, no fresh current481 model claim.')
