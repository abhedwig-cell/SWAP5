"""Current boundary64 source owner; bounded four-host science and true predecessor custody."""
import ast,hashlib,io,json,math,re,runpy,struct,subprocess,sys,zipfile
from contextlib import ExitStack
from decimal import Decimal
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_boundary64_parent_admission import parent_admission
from mean7_boundary64_source_inheritance import EDITS,production
PROGRAM_FILES=set(EDITS)
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata


PREFIX='integration/f-ci/nomacro-complete01/';SELF='tests/nomacro_drainage/mean7_boundary64_verify.py'
PARENT='c7e5719066ca7464698085d5a21199be94c4bd61'
QUALIFIED_DATA='a10a94df1b9ebb76112bc4f5bfe9e9b2b282cbb5'
METHOD_SOURCE='b7c982389a70e85255d53f7a3556fa534427a99b'
RECEIPT_SHA256='791ccebcdc96171e7ed17fab0871bd439b38d4ddef08a06906eb9bb526b848a0'
ORIGINAL_RECEIPT_SHA256='791ccebcdc96171e7ed17fab0871bd439b38d4ddef08a06906eb9bb526b848a0'
SCIENCE_ARCHIVE='SWKMEAN64_QUALIFIED_FOUR_HOST_INDEPENDENT_NATIVE_BOUNDARY_COLD_PUBLIC_SOURCE_AND_ORIGINAL_OBSERVER_ROLES_RAW_V8'
SCIENCE_SHA256='67bf064bf59d903c7ad8a349a92359bb149a2652a4067de4d15b7b77659dd3bc'
SEALED='ff5bb85294de61d023a294a4ad5072e5f520e9c2'
H=lambda b:hashlib.sha256(b).hexdigest();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
FCI='.github/workflows/fci-canonical.yml'
FROSS_CACHE='.github/workflows/fci107-rossfast-transform-cache-admission.yml'
OLD_SELECTION_RECORD=PREFIX+'SWKMEAN63_CURRENT_OWNER_PR_TEST_SELECTION_V1.json'
SELECTION_RECORD=PREFIX+'SWKMEAN64_CURRENT_OWNER_PR_TEST_SELECTION_V1.json'
HOOK='          if [[ -f tests/nomacro_drainage/mean7_boundary64_verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_drainage/mean7_boundary64_verify.py > "$RUNNER_TEMP/modular-feedback/mean7-boundary64-admission.json"\n          el'
ARTIFACT='            ${{ runner.temp }}/modular-feedback/mean7-boundary64-admission.json\n'


def inherited_tree():
 before,now=tree(PARENT),tree('HEAD');assert before.keys()<=now.keys()
 allowed=PROGRAM_FILES|{'tests/nomacro_drainage/initial_profile_age_groundwater_verify.py',FCI,FROSS_CACHE,PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
 for path in before:
  if path not in allowed:assert now[path]==before[path],'Changed inherited admitted dependency: '+path
 assert git('rev-parse','HEAD:src')==git('rev-parse',PARENT+':src'),'Changed admitted canonical physical source tree'
 actual,prior=git('cat-file','blob','HEAD:'+FCI),git('cat-file','blob',PARENT+':'+FCI)
 assert actual.count(HOOK.encode())==actual.count(ARTIFACT.encode())==1 and actual.replace(HOOK.encode(),b'          ',1).replace(ARTIFACT.encode(),b'',1)==prior,'Changed canonical workflow beyond exact boundary64 owner dispatch/artifact'
 actual,prior=git('cat-file','blob','HEAD:'+FROSS_CACHE),git('cat-file','blob',PARENT+':'+FROSS_CACHE)
 assert actual.count(SELECTION_RECORD.encode())==1 and actual.replace(SELECTION_RECORD.encode(),OLD_SELECTION_RECORD.encode(),1)==prior,'Changed RossFast workflow beyond exact current work-unit selection reference'
 return dict(actual_canonical=PARENT,whole_production_SRC_unchanged=True,existing_RossFast_and_FSI_owner_bodies_and_guards_unchanged=True)


def source():
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Actual source63 anchor not sealed'
 assert not git('for-each-ref','--format=%(refname)','refs/replace')
 current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys();preservation=inherited_tree();physical=production()
 tracked=tracked_working_files();pending=[];observed=0;present,metadata=working_metadata(R,tracked)
 for path,(mode,kind,digest) in current.items():
  assert mode!='120000' and kind=='blob' and tracked[path][1:]==(mode,digest)
  if path not in (SELF,SELECTION_RECORD):assert current[path]==frozen[path],'Changed actual frozen dependency: '+path
  if not present[path]:continue
  raw=(R/path).read_bytes()
  if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=digest:pending.append((path,digest,H(raw)))
  observed+=1
 pattern=br"(?m)^SEALED='[0-9a-f]{40}'$"
 after,n=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('cat-file','blob','HEAD:'+SELF));before,m=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('cat-file','blob',SEALED+':'+SELF));assert n==m==1 and after==before,'Changed current source-owner body'
 attrs,attribute_commands=source_attributes(R,[p for p,_,_ in pending]);unusual=[]
 for path,digest,original in pending:
  raw=(R/path).read_bytes();assert H(raw)==original
  if not indexed_text(raw,path,digest,attrs[path]):unusual.append((path,digest,original))
 eols,commands=actual_eol_inventory([p for p,_,_ in unusual])
 for path,digest,original in unusual:
  raw=(R/path).read_bytes();assert H(raw)==original;original_git_payload(raw,path,digest,eols)
 selection_raw=git('cat-file','blob','HEAD:'+SELECTION_RECORD);selection_frozen=git('cat-file','blob',SEALED+':'+SELECTION_RECORD)
 selection_pattern=br'(?m)^    "candidate": "[0-9a-f]{40}",$'
 left,n=re.subn(selection_pattern,b'    "candidate": "ACTUAL_SELECTION_ANCHOR",',selection_raw);right,m=re.subn(selection_pattern,b'    "candidate": "ACTUAL_SELECTION_ANCHOR",',selection_frozen)
 assert n==m==1 and left==right,'Changed fresh selection decision beyond its exact actual source anchor'
 route='tests/nomacro_drainage/initial_profile_age_groundwater_verify.py';actual,prior=git('cat-file','blob','HEAD:'+route),git('cat-file','blob',PARENT+':'+route)
 new=b' import mean7_boundary64_verify as closed_owner\n';old=b' import mean7_crop63_verify as closed_owner\n';assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert (status['functional_completeness'],status['scientific_equivalence'],status['release_readiness'])==('PARTIAL','NOT_QUALIFIED','RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY')
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,unchanged_inherited_owner_registration=preservation,source_or_HEAD_projected=False)

def validate_raw(proof):
 current,qualified=tree(proof.revision),tree(QUALIFIED_DATA)
 with ExitStack() as st:
  a=Archive(proof,SCIENCE_ARCHIVE,st);assert a.record['sha256']==SCIENCE_SHA256
  records=json.loads(a.get('original-scientific-reports-and-observer-roles/SWKMEAN64_QUALIFIED_RAW_RECORDS_V1.json'));assert len(records)==9
 checked=0;compressed_bytes=0
 for stem,pin in records.items():
  path=PREFIX+stem+'.json';body=git('cat-file','blob',proof.revision+':'+path);m=json.loads(body)
  assert H(body)==pin['manifest_sha256'] and m['sha256']==pin['sha256'] and m['bytes']==pin['bytes'] and len(m['parts'])==pin['parts'],'Changed qualified boundary64 archive manifest: '+path
  assert current[path]==qualified[path],'Changed qualified boundary64 raw Git object: '+path
  digest=hashlib.sha256();size=0
  for part in m['parts']:
   path=PREFIX+part['file'];assert current[path]==qualified[path],'Changed qualified boundary64 raw Git object: '+path
   b=git('cat-file','blob',proof.revision+':'+path);assert len(b)==part['bytes'] and H(b)==part['sha256'];digest.update(b);size+=len(b);checked+=1
  assert size==pin['bytes'] and digest.hexdigest()==pin['sha256'];compressed_bytes+=size
 for path in [PREFIX+SCIENCE_ARCHIVE+'.json',PREFIX+SCIENCE_ARCHIVE+'.zip',PREFIX+'SWKMEAN64_SCIENTIFIC_QUALIFICATION_V1.json']:
  assert current[path]==qualified[path],'Changed independent boundary64 scientific custody: '+path
 return dict(actual_qualified_data=QUALIFIED_DATA,original_producer_archives=9,science_archive=SCIENCE_ARCHIVE,compressed_bytes_checked=compressed_bytes,actual_parts_hashed=checked,original_SOURCE_BUILD_native_input_and_failure_roles_retained=True)


def science(proof):
 flat=git('cat-file','blob',proof.revision+':'+PREFIX+'SWKMEAN64_SCIENTIFIC_QUALIFICATION_V1.json');assert H(flat)==RECEIPT_SHA256
 q=json.loads(flat)
 assert q['status']=='BOUNDED_EXPLICIT_MEAN7_BOUNDARY_WATER_CDE_AGE_INDEPENDENT_FOUR_HOST_SCIENCE_QUALIFIED_CANONICAL_ADMISSION_PENDING'
 assert q['actual_parent_canonical']==PARENT and q['actual_reviewed_production_source']=='2987efa74809b2cea6ef4e32789e85a76fa0791b'
 assert tuple(q[k] for k in ('actual_contexts','actual_primary_days','exact_full_native_and_original_output_cold_windows','actual_restored_native_node_observations','actual_constituent_native_pointwise_node_laws','actual_all_loaded_mean7_parameter_bit_witnesses','original_groundwater_hydraulic_carry_bits_compared_contexts','public_contexts','public_native_endpoints','public_one_day_trials_separate','coherent_compiled_footer_refusals','coherent_public_early_refusals_before_model_launch','coherent_groundwater_hydraulic_native_refusals','genuine_native_negative_control_initializations','actual_original_parent_HTTP_success_logs'))==(160,640,160,16320,12240,480,24,6,48,24,174,174,10,16,38)
 for k in ('maximum_daily_water_cm','maximum_every_prefix_water_cm','maximum_daily_CDE_mg_cm2','maximum_every_prefix_CDE_mg_cm2'):assert Decimal(q[k])<=Decimal('1e-10')
 assert (q['Hupsel1096_daily_cm'],q['Hupsel1096_stronger_prefix_failure_cm'])==('9.99765498e-11','2.6692277665e-10')
 for k in ('canonical_admission','historical_field_calibration','source_BUILD_native_and_failure_identities_rewritten','new_physical_inventory','native_layout_changed','full_heat_energy_PDE_equivalence_claimed','whole_WOFOST_or_oxygen_physiology_qualified','universal_inner_donor_substep_rollback_claimed','old_primary_periods_reexecuted','excluded_SWTILL1_SWBOTB9_model_or_negative_selections'):assert not q[k]
 with ExitStack() as st:
  a=Archive(proof,SCIENCE_ARCHIVE,st);assert a.record['sha256']==SCIENCE_SHA256
  for name in a.names:a.get(name)
  root='original-scientific-reports-and-observer-roles/'
  original=a.get(root+'SWKMEAN64_SCIENTIFIC_QUALIFICATION_V1.json');assert H(original)==ORIGINAL_RECEIPT_SHA256 and json.loads(original)==q
  identity=json.loads(a.get('SCIENTIFIC_METHOD_SOURCE_IDENTITY_AND_ORIGINAL_OBSERVER_ROLES_V1.json'));assert identity['actual_versioned_method_source']==q['actual_independent_method_source']==METHOD_SOURCE
  observer=a.get('actual-versioned-methods/mean7_boundary64_archive_science.py')
  assert H(observer)==identity['original_actual_archive_science_body_sha256']==q['actual_executed_archive_observer_whole_body_sha256']
  for name in ('mean7_boundary64_archive_science.py','mean7_boundary64_parent_admission.py','mean7_boundary64_source_inheritance.py'):
   assert git('cat-file','blob','HEAD:tests/nomacro_drainage/'+name)==a.get('actual-versioned-methods/'+name)
  producers={};names=None
  for label,pin in q['exact_independent_reports'].items():
   body=a.get(root+pin['file']);assert H(body)==pin['sha256'];v=json.loads(body)
   assert v['status'].endswith('_PASS') and len(v['contexts'])==40 and v['compiler_executions']==v['model_executions']==0
   assert v['actual_archive_reader_sha256']==H(observer)
   cases={c['name'] for c in v['contexts']};assert len(cases)==40
   if names is None:names=cases
   else:assert names==cases
   for c in v['contexts']:
    n=c['retained_ledger_native_cold'];assert n['status']=='INDEPENDENT_RETAINED_BOUNDARY64_WATER_CONSTITUENT_FULL_NATIVE_COLD_AND_ORIGINAL_OUTPUT_PASS' and n['exact_complete_native_cold']
    for key in ('daily_water_max_cm','every_prefix_water_max_cm','daily_CDE_max_mg_cm2','every_prefix_CDE_max_mg_cm2'):assert Decimal(n[key])<=Decimal('1e-10')
    actor=n['actual_model_producer'];producers[actor]=producers.get(actor,0)+1
    p=c['original_object_native_point_laws'];assert p['actual_model_producer']==actor and p['actual_BUILD_sha256']==n['actual_BUILD_sha256'] and p['independent_reader_sha256']==H(observer)
    assert p['status']=='INDEPENDENT_BOUNDARY64_REAL_NATIVE_HYDRAULIC_CARRY_MATRIX_AND_CONSTITUENT_LAWS_PASS'
    assert [x['day'] for x in p['observations']]==[1,2,4]
    assert all(x['all_immutable_matrix_bits_exact'] and x['actual_inactive_runtime_SWCALT']==0 and x['water_stock_error_cm']<=1e-10 for x in p['observations'])
  assert producers==q['actual_primary_producer_context_counts']=={'b50bf01aff3111495964a10bbd58d13fab3e947b':154,'2987efa74809b2cea6ef4e32789e85a76fa0791b':5,'09dd589937d6d937158abf89536519fdc535de9a':1}
  controls=json.loads(a.get(root+'SWKMEAN64_INDEPENDENT_SIX_PUBLIC_AND_FOOTER_CONTROL_RAW_READ_V1.json'));assert controls['status']=='INDEPENDENT_SIX_PUBLIC_DISK_NATIVE_IDENTITIES_174_COHERENT_REFUSALS_AND12_GENUINE_CONTROLS_PASS' and len(controls['contexts'])==6
  event=json.loads(a.get(root+'SWKMEAN64_INDEPENDENT_ACTUAL_FUTURE_BOUNDARY_KNOT_V1.json'));assert event['status']=='INDEPENDENT_FUTURE_BOUNDARY_KNOT_SIGN_RESPONSE_AND_EXACT_COLD_CONTINUATION_PASS'
  original=Archive(proof,'SWKMEAN64_SIX_ACTUAL_BOUNDARY_INTERFACES_CORRECTED_INPUTS_NATIVE_POINT_LAWS_AND_ORIGINAL_FAILURE_ROLES_RAW_V3',st)
  hydraulic=json.loads(original.get('original-records/SWKMEAN64_GW_HYDRAULIC_NATIVE_NEGATIVES_V1.json'))
  assert hydraulic['status']=='TWO_COMPOSED_GROUNDWATER_CONTEXTS_TEN_COHERENT_NATIVE_REFUSALS_FOUR_GENUINE_ZERO_DAY_CONTROLS_PASS' and len(hydraulic['contexts'])==2
  for index,context in enumerate(hydraulic['contexts']):
   tag='gwcde' if index==0 else 'gwage';prefix='actual-coherent-groundwater-native-controls/mean64-'+tag+'-hydraulic-controls-v1/'
   assert [v['role'] for v in context['controls']]==['genuine-before','both-domain-copies','NaN-head','NaN-theta','negative-capacity','finite-volume-mismatch','genuine-after']
   saved=None
   for control in context['controls']:
    role=control['role'];envelope=original.get(prefix+role+'/coherent-envelope.zip');assert H(envelope)==control['coherent_envelope_sha256']
    with zipfile.ZipFile(io.BytesIO(envelope)) as z:
     m=json.loads(z.read('checkpoint.json'));files={n:z.read(n) for n in ('macro.bin','result.end')}
    assert m['files']=={n:H(b) for n,b in files.items()}
    stdout=original.get(prefix+role+'/native.stdout');stderr=original.get(prefix+role+'/native.stderr');assert H(stdout)==control['stdout_sha256'] and H(stderr)==control['stderr_sha256'] and b'HYBRID_DAY_RETURN' not in stdout
    genuine=role.startswith('genuine');assert (b'HYBRID_READY' in stdout)==control['READY']==genuine
    if genuine:assert control['returncode']==100
    else:assert control['returncode']!=100 and b'groundwater' in stderr.lower()
    if saved is None:saved=(m,files)
    else:
     assert m['binding']==saved[0]['binding'] and m['receipt']==saved[0]['receipt'] and files['result.end']==saved[1]['result.end']
     assert (files['macro.bin']==saved[1]['macro.bin'])==genuine

 return dict(qualification_receipt=q,independent_reports_checked=4,original_receipt_sha256=ORIGINAL_RECEIPT_SHA256,flat_Git_receipt_sha256=RECEIPT_SHA256,compiler_executions=0,model_executions=0)


def inherited_macro():
 path='integration/macro-core-priority04/CANONICAL_ADMISSION_RECEIPT.json';raw=git('cat-file','blob',PARENT+':'+path);assert git('cat-file','blob','HEAD:'+path)==raw
 q=json.loads(raw);assert q['canonical_admitted'] and q['actual_PR']==1855 and q['actual_M']=='ce599e02cd1c88d6cffe803ea03696fabb2fb623'
 assert git('rev-parse','HEAD:src').decode().strip()==q['qualified_production_source_tree']
 for ref in (q['actual_C'],q['actual_S'],q['actual_M']):assert git('rev-parse',ref+'^{tree}').decode().strip()==q['qualified_C_S_M_whole_tree']
 assert git('show','-s','--format=%P',q['actual_M']).decode().split()==q['ordered_merge_parents']
 return dict(actual_canonical=PARENT,actual_admitted_macro_merge=q['actual_M'],immutable_receipt_sha256=H(raw),production_source_tree_unchanged=True,original_macro_owner_not_executed_on_new_source=True,macro_current_whole_source_or_extended_scientific_claim=False)

def selection_source():
 selected=json.loads(git('cat-file','blob','HEAD:'+SELECTION_RECORD))['test_selection']['candidate'];assert selected!='0'*40
 assert git('diff','--name-only',selected,'HEAD').decode().splitlines()==[SELECTION_RECORD],'Selection source differs beyond its own exact persisted record'
 assert not git('diff','--name-only',selected,'HEAD','--','src','app','tools','tests','.github','reference')
 return dict(actual_selection_candidate=selected,actual_record=SELECTION_RECORD,only_persisted_selection_record_changed=True,scientific_admission_granted_by_selection=False)

def verify():
 current=source();proof=GitArchiveSource(R,current['actual_head']);raw=validate_raw(proof);parent=parent_admission(R);macro=inherited_macro();checked=science(proof);selected=selection_source()
 return dict(status='BOUNDED_EXPLICIT_MEAN7_BOUNDARY64_CURRENT_SOURCE_FOUR_HOST_NATIVE_POINT_LAWS_COLD_PUBLIC_AND_TRUE63_CANONICAL_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_nonmacro_canonical=parent,inherited_actual_macro_canonical=macro,actual_owner_test_selection=selected,independent_science_and_original_custody=checked,actual_primary_days=640,actual_cold_windows=160,public_native_endpoints=48,public_one_day_trials_separate=24,native_node_observations=16320,constituent_native_pointwise_nodes=12240,coherent_native_refusals=184,excluded_tillage9_model_periods=0,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


def guard_previous_source():verify();return True

def publication_dependencies_unchanged():
 guard_previous_source();assert not git('diff','--name-only',PARENT,'HEAD','--','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90');return True

def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
