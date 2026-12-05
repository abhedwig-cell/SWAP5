"""Current thermal62 source owner; bounded four-host science and true predecessor custody."""
import hashlib,json,re,runpy,subprocess,sys
from contextlib import ExitStack
from decimal import Decimal
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_thermal62_parent_admission import parent_admission
from mean7_thermal62_source_inheritance import PROGRAM_FILES,production
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
PREFIX='integration/f-ci/nomacro-complete01/';SELF='tests/nomacro_drainage/mean7_thermal62_verify.py'
PARENT='96dcd865d8767d9a3e07eb6888fe790c7b537c91'
NOMACRO_PARENT='b49a8b625dc8ab253fcec9369ceaba0695f602cd'
QUALIFIED_DATA='39fda23fa5f8bc88df3a231f16514990d825d0ab'
METHOD_SOURCE='9c66689e7e43e70b86b7dbf36eb6a93955b33e31'
RECEIPT_SHA256='7c11aef7290f7d25e2ce4b5f2b04a7f2c5ae2d5da21ab286f2e21a9a9ae0082a'
SCIENCE_ARCHIVE='SWKMEAN62_QUALIFIED_INDEPENDENT_SCIENCE_SOURCE_INHERITANCE_AND_ORIGINAL_OBSERVER_FAILURE_CUSTODY_RAW_V5'
SCIENCE_SHA256='f5285362c0a1c0adc0a67629d5f1ead958186ef1bcfa607f45f944d46ed17663'
SEALED='7ebea4cc64be8361b801d6c71c508e664c3086e4'
H=lambda b:hashlib.sha256(b).hexdigest();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
FCI='.github/workflows/fci-canonical.yml'
FROSS='.github/workflows/fci96-fross12-postimage-preservation.yml'
FROSS_CACHE='.github/workflows/fci107-rossfast-transform-cache-admission.yml'
FSI_READER='tests/fci/verify_fsi35_nomacro_source.py'
FSI_WORKFLOW='.github/workflows/fci58p-fsi35-postimage-reconciliation.yml'
FSI_PR_ADDITION="      - 'tests/fci/verify_fsi35_nomacro_source.py'\n      - 'tests/fci/verify_fsi35_macro_gated_successor.py'\n      - 'integration/f-ci/nomacro-complete01/CANONICAL_LEGACY_FSI35_MACRO_GATED_SOURCE_SUCCESSOR_V2.json'\n"
FROSS_CACHE_MOVING_BLOCK='          moving_preservation=()\n          if [[ "$(git rev-parse HEAD^1:src/solver/mod_soil_water_solver_contract.f90)" == "$(git rev-parse HEAD:src/solver/mod_soil_water_solver_contract.f90)" ]]; then\n            moving_preservation=(env PPA_WU05B_MOVING_CANONICAL_PRESERVATION=1)\n          fi\n'
SELECTION_RECORD='integration/f-ci/nomacro-complete01/SWKMEAN62_PR1857_CHECKOUT_CAPACITY_CORRECTION_TEST_SELECTION_V1.json'
SUPPORT='tests/support/augment_bartholomeus_backend_sources.py'
SUPPORT_DEPENDENCY_ADDITION='            "mod_ppa_wu05a6_rate_bundle.f90",\n'
FROSS_CHECKOUT_ADDITION='          filter: blob:none\n          sparse-checkout-cone-mode: false\n          sparse-checkout: |\n            /*\n            !/integration/**/*.zip\n            !/integration/**/*.zip.part*\n            !/integration/**/*.tar*\n            !/research/**/*.tar*\n'
HOOK='          if [[ -f tests/nomacro_drainage/mean7_thermal62_verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_drainage/mean7_thermal62_verify.py > "$RUNNER_TEMP/modular-feedback/mean7-thermal62-admission.json"\n          el'
ARTIFACT='            ${{ runner.temp }}/modular-feedback/mean7-thermal62-admission.json\n'


def inherited_tree():
 before,now=tree(PARENT),tree('HEAD');assert before.keys()<=now.keys()
 allowed=PROGRAM_FILES|{'tests/nomacro_drainage/initial_profile_age_groundwater_verify.py',FCI,FROSS,FROSS_CACHE,FSI_READER,FSI_WORKFLOW,SUPPORT,PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
 for path in before:
  if path not in allowed:assert now[path]==before[path],'Changed inherited admitted dependency: '+path
 assert git('rev-parse','HEAD:src')==git('rev-parse',PARENT+':src'),'Changed admitted canonical physical source tree'
 actual_support=git('cat-file','blob','HEAD:'+SUPPORT);old_support=git('cat-file','blob',PARENT+':'+SUPPORT)
 normalized_support=actual_support.replace(SUPPORT_DEPENDENCY_ADDITION.encode(),b'',1)
 assert normalized_support.count(b'modules[name.lower()] = path.relative_to(root).as_posix()')==1
 normalized_support=normalized_support.replace(b'modules[name.lower()] = path.relative_to(root).as_posix()',b'modules[name.lower()] = str(path.relative_to(root))',1)
 assert actual_support.count(SUPPORT_DEPENDENCY_ADDITION.encode())==1 and normalized_support==old_support,'Changed regression dependency builder beyond exact rate-bundle closure root and canonical relative path spelling'
 actual_fross=git('cat-file','blob','HEAD:'+FROSS);old_fross=git('cat-file','blob',PARENT+':'+FROSS)
 assert actual_fross.count(FROSS_CHECKOUT_ADDITION.encode())==1 and actual_fross.replace(FROSS_CHECKOUT_ADDITION.encode(),b'',1)==old_fross,'Changed FROSS workflow beyond exact partial sparse checkout capacity correction'
 actual_cache=git('cat-file','blob','HEAD:'+FROSS_CACHE);old_cache=git('cat-file','blob',PARENT+':'+FROSS_CACHE)
 assert actual_cache.count(FROSS_CHECKOUT_ADDITION.encode())==1 and actual_cache.count(repr(SELECTION_RECORD).encode())==1
 normalized_cache=actual_cache.replace(FROSS_CHECKOUT_ADDITION.encode(),b'',1).replace(repr(SELECTION_RECORD).encode(),b"'integration/f-ci/F-CI107_STATUS.json'",1)
 assert normalized_cache.count(FROSS_CACHE_MOVING_BLOCK.encode())==1 and normalized_cache.count(b'"${moving_preservation[@]}" ')==1
 normalized_cache=normalized_cache.replace(FROSS_CACHE_MOVING_BLOCK.encode(),b'',1).replace(b'"${moving_preservation[@]}" ',b'',1)
 assert normalized_cache==old_cache,'Changed FCI107 beyond exact checkout, fresh selection and existing doubly checked moving-parent owner routing'
 actual,old=git('cat-file','blob','HEAD:'+FCI),git('cat-file','blob',PARENT+':'+FCI)
 assert actual.count(HOOK.encode())==actual.count(ARTIFACT.encode())==1 and actual.replace(HOOK.encode(),b'          ',1).replace(ARTIFACT.encode(),b'',1)==old,'Changed canonical workflow beyond exact current-owner dispatch/artifact'
 reader,prior=git('cat-file','blob','HEAD:'+FSI_READER),git('cat-file','blob',PARENT+':'+FSI_READER)
 assert H(reader)=='648a6d5a58c69d0dc01bc836ac7ec7d6a35a42c633cef7a715de1229a915dad5' and H(prior)=='b637bb09fbb20e6fdb3d4a3cd172fc08556f6f67a23e03864f82f927a58cdd20','Changed exact bounded FSI35 source reader'
 workflow,prior=git('cat-file','blob','HEAD:'+FSI_WORKFLOW),git('cat-file','blob',PARENT+':'+FSI_WORKFLOW)
 assert workflow.count(FSI_PR_ADDITION.encode())==1 and workflow.replace(FSI_PR_ADDITION.encode(),b'',1)==prior,'Changed FSI35 workflow beyond selecting its actual reader and source record before merge'
 return runpy.run_path(str(R/FSI_READER))['verify_source']()


def source():
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Actual source62 anchor not sealed'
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
 new=b' import mean7_thermal62_verify as closed_owner\n';old=b' import mean7_constituents61_verify as closed_owner\n';assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert (status['functional_completeness'],status['scientific_equivalence'],status['release_readiness'])==('PARTIAL','NOT_QUALIFIED','RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY')
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,fsi35_exact_preexisting_source_registration_pending_native_oracles=preservation,source_or_HEAD_projected=False)


def validate_raw(proof):
 raw=(proof/'SWKMEAN62_QUALIFICATION_RECEIPT_V1.json').read_bytes();assert H(raw)==RECEIPT_SHA256 and raw==git('cat-file','blob',QUALIFIED_DATA+':'+PREFIX+'SWKMEAN62_QUALIFICATION_RECEIPT_V1.json')
 q=json.loads(raw);current,qualified=tree(proof.revision),tree(QUALIFIED_DATA);assert len(q['qualified_raw_records'])==8;checked=0
 for stem,pin in q['qualified_raw_records'].items():
  body=(proof/(stem+'.json')).read_bytes();v=json.loads(body);assert H(body)==pin['manifest_sha256'] and v['sha256']==pin['sha256'] and v['parts']==pin['parts']
  for path in [PREFIX+stem+'.json']+[PREFIX+p['file'] for p in v['parts']]:assert current[path]==qualified[path],'Changed actually qualified thermal raw Git object: '+path;checked+=1
 for path in [PREFIX+SCIENCE_ARCHIVE+'.json',PREFIX+SCIENCE_ARCHIVE+'.zip']:assert current[path]==qualified[path],'Changed actual independent science custody: '+path
 return dict(actual_qualified_data=QUALIFIED_DATA,actual_archives=9,actual_manifest_and_part_Git_objects_checked=checked+2,original_SHA256_and_failure_roles_retained=True)


def science(proof):
 raw=(proof/'SWKMEAN62_QUALIFICATION_RECEIPT_V1.json').read_bytes();q=json.loads(raw);assert H(raw)==RECEIPT_SHA256
 assert q['status']=='SELECTED_ORIGINAL_MEAN7_THERMAL_WATER_CDE_AGE_FOUR_HOSTS_INDEPENDENT_SCIENCE_QUALIFIED_CANONICAL_ADMISSION_PENDING'
 assert q['actual_science_checkpoint_source']==METHOD_SOURCE and q['actual_parent_canonical']==PARENT and q['actual_nomacro_parent']==NOMACRO_PARENT
 assert tuple(q[k] for k in ('current_contexts','current_primary_days','exact_full_native_and_original_user_output_cold_windows','native_pointwise_nodes','current_numeric_nonfinite_native_refusals','current_analytic_derived_cache_controls','current_guard_genuine_native_controls','new_Ubuntu_literal_original_decay_component_A_cases','Windows_literal_original_decay_component_A_cases','new_Ubuntu_original_lookup_numeric_A_queries','new_Ubuntu_original_lookup_A_exact_parameter_bits','public_contexts','public_endpoints','public_one_day_physical_trials_separate','coherent_public_native_temperature_refusals'))==(64,256,64,6528,32,32,128,1200,1200,40200,39660,9,72,36,1)
 for k in ('maximum_daily_water_cm','maximum_every_prefix_water_cm','maximum_daily_CDE_mg_cm2','maximum_every_prefix_CDE_mg_cm2'):assert Decimal(q[k])<=Decimal('1e-10')
 assert not q['canonical_admission'] and not q['historical_field_calibration'] and not q['full_heat_energy_PDE_equivalence_claimed'] and not q['universal_inner_donor_substep_rollback_claimed']
 assert q['positive_original_thermal_decay_verified'] and q['original_all_failure_roles_retained'] and not q['old_SOURCE_BUILD_checkpoint_or_failure_roles_rewritten'] and q['excluded_tillage9_model_or_negative_selections']==0
 reports={}
 with ExitStack() as st:
  a=Archive(proof,SCIENCE_ARCHIVE,st);assert a.record['sha256']==SCIENCE_SHA256 and a.get('original-records/SWKMEAN62_QUALIFICATION_RECEIPT_V1.json')==raw
  for n in a.names:a.get(n)
  for n,pin in q['independent_reports_sha256'].items():
   body=a.get('original-records/'+n);assert H(body)==pin;reports[n]=json.loads(body)
  cohorts=[reports[n] for n in ('SWKMEAN62_ALL32_WINDOWS_INDEPENDENT_GIT_LEDGER_NATIVE_COLD_V1.json','SWKMEAN62_UBUNTU_O0_INDEPENDENT_GIT_LEDGER_NATIVE_COLD_PUBLIC_V1.json','SWKMEAN62_UBUNTU_O2_INDEPENDENT_GIT_LEDGER_NATIVE_COLD_PUBLIC_V1.json')];assert sum(len(v['contexts']) for v in cohorts)==64
  assert {(v['host'],v['optimization']) for c in cohorts for v in c['contexts']}=={('Windows','O0'),('Windows','O2'),('Ubuntu','O0'),('Ubuntu','O2')}
  for n in ('SWKMEAN62_ALL32_UBUNTU_INDEPENDENT_GIT_NATIVE_NODE_LAWS_TEMPERATURE_CONTROLS_AND_DECAY_A_V1.json','SWKMEAN62_ALL32_WINDOWS_INDEPENDENT_GIT_GUARD_ABI_AND_NATIVE_CONTROLS_V1.json','SWKMEAN62_ALL32_INDEPENDENT_GIT_THERMAL_NATIVE_POINTWISE_LAWS_V2.json'):assert 'PASS' in reports[n]['status'] and len(reports[n]['contexts'])==32
  numeric=reports['SWKMEAN62_INDEPENDENT_CURRENT_CANONICAL_SOURCE_AND_UBUNTU_NUMERIC_A_V2.json'];assert numeric['numeric_queries']==40200 and numeric['numeric_exact_parameter_bits']==39660 and len(numeric['source_contexts'])==16
  assert reports['SWKMEAN62_WINDOWS_INDEPENDENT_GIT_CURRENT_PUBLIC_PARTIAL_CONTINUATION_AND_COHERENT_TEMPERATURE_REFUSAL_V1.json']['original_failure_role_retained']
  for path,pin in q['actual_method_Git_sha256'].items():assert H(git('cat-file','blob','HEAD:'+path))==pin,'Changed actually qualified method: '+path
 return dict(qualification_receipt=q,independent_reports_checked=len(reports),compiler_executions=0,model_executions=0)


def inherited_parent(proof):
 admission='75bab1079ac192956046d0dbc83c577f60726cec';raw=(proof/'SWKMEAN61_MERGE_RECEIPT_V1.json').read_bytes()
 assert H(raw)=='e77258591c8147bd74c58784c9056f1aa47116cc17b98617805c67fb5d95370b'
 assert raw==git('cat-file','blob',admission+':'+PREFIX+'SWKMEAN61_MERGE_RECEIPT_V1.json'),'Changed actually inherited61 admission receipt'
 q=json.loads(raw);current,accepted=tree(proof.revision),tree(admission)
 stems=set(q['qualified_raw_records'])|{'SWKMEAN61_ADMISSION_RAW_V1','SWKMEAN61_ACTUAL_CANDIDATE_AND_FOUR_GENUINE_NEGATIVE_CONTROLS_RAW_V11','SWKMEAN61_PR1854_PREMERGE_CI_CUSTODY_RAW_V1'}
 for stem in stems:
  path=PREFIX+stem+'.json';meta=json.loads(git('cat-file','blob',admission+':'+path))
  for p in [path]+[PREFIX+v['file'] for v in meta['parts']]:assert current[p]==accepted[p],'Changed inherited61 final admission custody: '+p
 return parent_admission(proof.revision)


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
 current=source();proof=GitArchiveSource(R,current['actual_head']);raw=validate_raw(proof);parent=inherited_parent(proof);macro=inherited_macro();checked=science(proof);selected=selection_source()
 return dict(status='BOUNDED_ORIGINAL_MEAN7_THERMAL62_CURRENT_SOURCE_FOUR_HOST_NATIVE_LAWS_COLD_PUBLIC_AND_TRUE61_CANONICAL_ADMISSION_PASS',actual_current_source=current,independent_raw=raw,inherited_actual_nonmacro_canonical=parent,inherited_actual_macro_canonical=macro,actual_owner_test_selection=selected,independent_science_and_original_custody=checked,actual_primary_days=256,actual_cold_windows=64,current_numeric_nonfinite_native_refusals=32,analytic_derived_cache_controls=32,public_native_endpoints=72,public_one_day_trials_separate=36,native_pointwise_nodes=6528,numeric_A_queries_new_Ubuntu=40200,numeric_A_exact_parameter_bits_new_Ubuntu=39660,excluded_tillage9_model_periods=0,old_SOURCE_BUILD_or_reader_identities_rebound=False,mass_or_nonlinear_limits_relaxed=False,default_and_fixed_RC3_changed=False,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)


def guard_previous_source():verify();return True

def publication_dependencies_unchanged():
 guard_previous_source();assert not git('diff','--name-only',PARENT,'HEAD','--','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90');return True

def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
