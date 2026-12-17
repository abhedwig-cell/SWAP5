"""Explicit test-only unchanged TSUM physics bridge, never general restart portability."""
import hashlib,json,struct,subprocess,zipfile
from pathlib import Path
from prior_actor14 import verify_prior,PIN
R=Path(__file__).resolve().parents[2];CURRENT='fc6317e6df6249f2616dda726e1fc5bd5be1002d';H=lambda b:hashlib.sha256(b).hexdigest()

def verify_compat(previous,current,previous_prefix,current_prefix,run,audit,materialized_build=None,original_archive=None,original_receipt=None):
 from macro_biology14 import verify_bundle
 from verify_scope import require_commit
 require_commit(CURRENT)
 old,authority=verify_prior(previous);new,_=verify_bundle(current);assert new['project']['mode']==2
 audited=json.loads(Path(audit).read_bytes());assert audited['status']=='ACTUAL_FULL_JOINT_NATIVE_WEATHER_PHENOLOGY_ROOT_MASS_AUDIT_PASS'and audited['days']==481 and audited['original_actor_authority']['actual_binding']==old['binding']
 assert dict(old['project'],maximum_caller_interval_days=.002)==new['project']and old['material']==new['material']
 old_doc=json.loads((Path(previous)/'source'/old['manifest_name']).read_bytes());new_doc=json.loads((Path(current)/'source'/new['manifest_name']).read_bytes());assert dict(old_doc,maximum_caller_interval_days=.002)==new_doc
 assert {k:v for k,v in old['sources'].items()if k!=old['manifest_name']}=={k:v for k,v in new['sources'].items()if k!=new['manifest_name']}
 material=(Path(previous)/'input/native-input/material.bin').read_bytes();assert material==(Path(current)/'input/native-input/material.bin').read_bytes();assert struct.unpack_from('<d',material,64)[0]==.002
 changed={p for p in old['host_sources']if old['host_sources'][p]!=new['host_sources'][p]};assert changed=={'app/hybrid_water/macro_biology14.py','app/hybrid_water/biology_native14.py','app/hybrid_water/macro_biology14_build.py'}and set(old['host_sources'])==set(new['host_sources'])
 source='app/hybrid_water/macro_biology14.f90'
 def body(ref,path):return subprocess.check_output(['git','show',ref+':'+path],cwd=R).decode().replace('\r\n','\n')
 prior=body(PIN,source);present=body(CURRENT,source);edits=[
 (' real(real64)::root_amount14,potential_amount14,new_capacity14,initial_export14\n',' real(real64)::root_amount14,potential_amount14,new_capacity14,initial_export14\n real(real64)::caller_step14\n real(real64)::source_anchor14\n integer(int64)::source_tick14\n'),
 (' call get_command_argument(6,biology_input);call get_command_argument(7,diagnostic)\n',' call get_command_argument(6,biology_input);call get_command_argument(7,diagnostic)\n call get_command_argument(8,word);read(word,*,iostat=s)caller_step14\n call require(s==0.and.ieee_is_finite(caller_step14),\'explicit fixed caller step\')\n call require(caller_step14>=config%tiles(1)%parameters%min_step_duration.and. &\n  caller_step14<=material%values(3),\'caller step within unchanged material and kernel limits\')\n'),
 (' ins=0d0;outs=0d0;start=t0;dt=material%values(3)\n',' ins=0d0;outs=0d0;start=t0;dt=caller_step14\n'),
 (' call report_forcing13()\n limit=',' call report_forcing13()\n source_anchor14=t0;source_tick14=0_int64\n limit='),
 ('   call report_forcing13()\n  endif\n  next_time=min(target,until,t0+dt)\n','   call report_forcing13()\n   source_anchor14=t0;source_tick14=0_int64\n  endif\n  if(biology%mode==1)then\n   ! An indexed grid limits clock error independently of the number of steps.\n   ! Repeated addition left a 5.8e-12 day fragment before an authentic rain\n   ! boundary at day304.642. Keep the existing snap and all kernel gates.\n   source_tick14=source_tick14+1_int64\n   next_time=min(target,until,source_anchor14+real(source_tick14,real64)*dt)\n  else\n   ! Preserve the complete qualified TSUM caller sequence literally.\n   next_time=min(target,until,t0+dt)\n  endif\n'),
 ('  if(abs(min(target,until)-next_time)<=64d0*epsilon(1d0)*max(1d0,abs(target)))next_time=min(target,until)\n','  if(abs(min(target,until)-next_time)<=64d0*epsilon(1d0)*max(1d0,abs(target)))next_time=min(target,until)\n  call require(next_time>t0,\'positive planned source interval\')\n')]
 recovered=prior
 for before,after in edits:assert recovered.count(before)==1;recovered=recovered.replace(before,after)
 assert recovered==present,'Any unreviewed physical driver change refuses compatibility'
 assert (R/source).read_text().replace('\r\n','\n')==present
 assert old['build']['optimization']==new['build']['optimization']and old['build']['compiler_sha256']==new['build']['compiler_sha256']
 def physical_flags(build,bundle):
  allowed={Path(bundle,'native-build').resolve(),*[Path(r['object']).parent.resolve()for r in build['compile']],*[Path(p).parent.resolve()for p in build['reused_module_images']]}
  for flag in build['flags']:
   if flag.startswith(('-I','-J')):assert Path(flag[2:]).resolve()in allowed,flag
  return[f for f in build['flags']if not f.startswith(('-I','-J'))]
 assert physical_flags(old['build'],previous)==physical_flags(new['build'],current)
 # Reconstruct each actual legacy compilation's module lookup, including its
 # own current directory. Every consumed imported interface must be a bound
 # retained image and equal the fresh coherent provider. A stale ABI refuses.
 from fortran_build import closure
 _,imports=closure(source);providers=new['build']['module_providers14']
 recorded={str(Path(path).resolve()):digest for path,digest in old['build']['reused_module_images'].items()}
 materialized_proof=None
 def actual_path(path):return Path(path)
 if materialized_build:
  assert original_archive and original_receipt and not old['build']['reused_module_images']
  original_root=Path(old['build']['compile'][0]['object']).parent
  for row in old['build']['compile']:
   assert not row.get('reused_verified')and Path(row['object']).parent==original_root
   assert [f for f in row['command']['argv']if f.startswith('-I')]==['-I'+str(original_root)]and '-J'+str(original_root)in row['command']['argv']
   assert row['command']['returncode']==0 and not row['command']['censored']
  received=json.loads(Path(original_receipt).read_bytes());item=next(x for x in received['artifacts']if x['descriptor']['name']=='arch-mod14-tsum-'+old['build']['optimization']);body=Path(original_archive).read_bytes();assert H(body)==item['original_sha256']and 'sha256:'+H(body)==item['descriptor']['digest']
  def actual_path(path):return Path(materialized_build)/Path(path).relative_to(original_root)
  with zipfile.ZipFile(original_archive)as z:
   for path in Path(materialized_build).glob('*.mod'):
    body=z.read('biology14/bundle/native-build/'+path.name);assert path.read_bytes()==body;recorded[str(path.resolve())]=H(body)
   for row in old['build']['compile']:
    path=actual_path(row['object']);body=z.read('biology14/bundle/native-build/'+path.name);assert path.read_bytes()==body and H(body)==row['object_sha256']
  materialized_proof=dict(role='AUTHENTICATED_ACTUAL_FRESH_SINGLE_DIRECTORY_LEGACY_COMPILATION_NOT_CACHE_WAIVER',original_api_archive_sha256=item['original_sha256'],original_root=str(original_root),materialized_build=str(materialized_build),all_original_objects_exact=True,all_module_images_exact_original_archive_members=True,legacy_object_reuse=False)
 consumed=[]
 for row in old['build']['compile']:
  path=R/row['source'];required=imports[path]&set(providers)
  from fortran_build import MODULE
  required-=set(m.lower()for m in MODULE.findall(path.read_text()))
  dirs=[actual_path(Path(row['object']).parent),*[actual_path(f[2:])for f in row['command']['argv']if f.startswith('-I')and len(f)>2]]
  for name in sorted(required):
   selected=next((d/(name+'.mod')for d in dirs if(d/(name+'.mod')).is_file()),None)
   assert selected is not None,('Missing actual legacy interface',row['source'],name)
   digest=H(selected.read_bytes());assert recorded.get(str(selected.resolve()))==digest,('Unbound selected legacy module',selected)
   assert digest==providers[name]['sha256'],('Actual imported ABI differs from coherent provider',row['source'],name,selected)
   consumed.append(dict(source=row['source'],module=name,selected_path=str(selected),sha256=digest))
 before={r['source']:r for r in old['build']['compile']};after={r['source']:r for r in new['build']['compile']};assert set(before)==set(after)
 for path in before:
  if path!=source:assert before[path]['source_sha256']==after[path]['source_sha256'],path
 for folder,expected in [(previous_prefix,old['binding']),(current_prefix,new['binding'])]:
  result=json.loads((Path(folder)/'RESULT.json').read_bytes());assert result['status']=='EXPLICIT_PREFIX_COMPLETED'and result['accepted_day']==2 and result['binding']==expected
 assert (Path(previous_prefix)/'daily.jsonl').read_bytes()==(Path(current_prefix)/'daily.jsonl').read_bytes()
 for day in(1,2):
  for name in('native.bin','native.bin-initial.bin','native.bin-crop.bin','native.bin-crop-initial.bin'):assert(Path(previous_prefix)/f'day-{day:04d}'/name).read_bytes()==(Path(current_prefix)/f'day-{day:04d}'/name).read_bytes()
 rows=[json.loads(line)for line in(Path(run)/'daily.jsonl').read_text().splitlines()];assert len(rows)==481
 for day in range(1,482):
  folder=Path(previous_prefix if day<=2 else run)/f'day-{day:04d}';receipt=json.loads((folder/'NATIVE_EXECUTION14.json').read_bytes());assert receipt['binding']==old['binding']and receipt['argv'][-1]==''and len(receipt['argv'])==8 and receipt['returncode']==0 and not receipt['censored']and receipt['seconds']<=20
 return dict(role='EXPLICIT_TEST_ONLY_TSUM_SOURCE_COMPATIBILITY_NOT_NEW_FULL_MODEL_RUN',original_actor=authority,current_source_pin=CURRENT,previous_binding=old['binding'],current_binding=new['binding'],fixed_caller_argument_equals_original_material_step_exact=True,all_unchanged_compiled_physics_source_and_actual_imported_ABIs_exact=True,actual_legacy_imported_interfaces=consumed,authenticated_fresh_legacy_materialization=materialized_proof,object_byte_identity_claim=False,only_native_driver_edits=edits,current_first_two_whole_joint_days_and_history_exact=True,actual_original_full481_native_calls_validated=True,general_cross_build_checkpoint_portability_claim=False,public_wrong_build_refusal_must_remain=True,scope='Only this complete unchanged .002day TSUM physics. Current late cold/refusal test capsules are newly named and source-proved from retained old actors; original capsules/records remain untouched. No WOFOST refined trajectory inheritance, no fresh current481 model claim.')
