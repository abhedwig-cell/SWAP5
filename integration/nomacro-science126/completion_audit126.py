"""Requirement completion audit without narrowing the historical goal."""
import hashlib,io,json,pathlib,subprocess,sys,zipfile
R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H
W=pathlib.Path(__file__).parent
HEAD='d56aaaaf513f9dc060477ff4697043370e2e30f0';PREFIX='integration/f-ci/nomacro-complete01/'
assert git('rev-parse','HEAD').decode().strip()==HEAD and not git('status','--porcelain')
assert git('ls-remote','origin','refs/heads/integration/f-ci-canonical').decode().split()[0]==HEAD
evidence={}
def read(path):
 b=git('show',HEAD+':'+path);evidence[path]=dict(blob=git('rev-parse',HEAD+':'+path).decode().strip(),bytes=len(b),sha256=H(b));return json.loads(b)
status=read(PREFIX+'RELEASE06_STATUS.json');receipt=read(PREFIX+'RELEASE06_CANONICAL_ADMISSION_RECEIPT_V1.json')
scope=read(PREFIX+'RELEASE06_SCOPE_CATALOG_V1.json');gap=read(PREFIX+'GAP_MATRIX.json')
catalog=read(PREFIX+'NOMACRO_CLOSURE03_ORIGINAL_SOURCE_CALL_CATALOG_V1.json')
convergence=read(PREFIX+'RELEASE06_DISCRETE_CONVERGENCE_SOURCE_AUDIT_V1.json')
architecture=read(PREFIX+'RELEASE06_ARCHITECTURE_REVIEW_V1.json')
current=read('integration/nomacro-release-current123/RELEASE06_CURRENT_DEPENDENCIES_V1.json')
code_receipt=read('integration/nomacro-science124/CANONICAL_ADMISSION_RECEIPT.json')
assert status['canonical_admitted'] and status['release_judgements']['TECHNICAL_RELEASE_READY'] and status['release_judgements']['PRACTICAL_FUNCTIONAL_COMPLETE']
assert not status['blockers'] and receipt['actual_canonical_merge']=='c63ba7cda085a0e7d16fb6c720bab01fd19bfa18'
assert len(receipt['final_pr_workflows'])==17 and len(receipt['canonical_workflows'])==7
assert all(r['status']=='completed' and r['conclusion']=='success' for r in receipt['final_pr_workflows']+receipt['canonical_workflows'])
assert current['status']=='ACTUAL_DAILY_DEPENDENCIES_AND_TWELVE_ORIGINAL_RELEASE_COHORTS_PRESERVED'
assert code_receipt['canonical_admitted'] and code_receipt['source_controls_per_actual_C_S_M']==545
distribution=status['distribution'];raw=git('show',distribution['custody_commit']+':'+distribution['archive_git_path'])
assert len(raw)==distribution['bytes'] and H(raw)==distribution['sha256']
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 manifest=json.loads(z.read('RELEASE_MANIFEST.json'));assert H(z.read('RELEASE_MANIFEST.json'))==distribution['manifest_sha256']
 assert len(z.infolist())==distribution['members']==1234 and set(z.namelist())==set(manifest['files'])|{'RELEASE_MANIFEST.json'}
 assert manifest['source_commit']==distribution['source_commit']
 names=sorted(manifest['files']);refs=[manifest['source_commit']+':'+n for n in names]
 batch=subprocess.check_output(['git','cat-file','--batch'],cwd=R,input=('\n'.join(refs)+'\n').encode());offset=0;package_rows={}
 for name in names:
  end=batch.index(b'\n',offset);header=batch[offset:end].split();assert len(header)==3 and header[1]==b'blob'
  size=int(header[2]);offset=end+1;b=batch[offset:offset+size];offset+=size;assert batch[offset:offset+1]==b'\n';offset+=1
  assert z.read(name)==b and H(b)==manifest['files'][name]
  package_rows[name]=dict(blob=header[0].decode(),bytes=size,sha256=H(b))
 assert offset==len(batch)
archive=git('show',HEAD+':'+catalog['original_source_path']);assert H(archive)==catalog['original_archive_sha256']
with zipfile.ZipFile(io.BytesIO(archive)) as z:
 for name,row in catalog['source_members'].items():
  b=z.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256']
assert [len(catalog[k]) for k in ['source_members','reader_sites','guard_sites','direct_call_edges']]==[63,983,368,2322]
assert catalog['global_historical_valid_configuration_inventory_complete'] is False
scientific=json.loads(git('show','6c5f623336f2b6b71ed6995f4e0d0017dcc87882:integration/nomacro-science124/ACTUAL_FINAL_RECOVERY_V1.json'))
frontier=json.loads(git('show','d67dab797589ffc2d99d240ad4b4a909107f5012:integration/nomacro-science125/CURRENT_FULL_ENERGY_FRONTIER125_V1.json'))
assert scientific['actual_metadata']['M']==frontier['actual_reader_source']==HEAD
for path,row in frontier['current_source'].items():assert H(git('show',HEAD+':'+path))==row['sha256']
rows=[]
def row(requirement,verdict,proof,limitation=None):rows.append(dict(requirement=requirement,verdict=verdict,evidence=proof,limitation=limitation))
row('Current repository/canonical and one owned checkout', 'VERIFIED',dict(canonical=HEAD,clean_worktree=True,repository='abhedwig-cell/SWAP5'))
row('Practical release: representative existing projects need no project-specific software', 'PROVED_WITH_ADMITTED_SCOPE',receipt['accepted_core'],'Three independent named applications; arbitrary new inputs are not automatically qualified.')
row('Grassgrowth, Hupsel, SaltFarm full periods', 'PRESERVED_QUALIFIED',dict(applications=receipt['accepted_core']['applications'],original_qualification=receipt['original_qualification']))
row('Active drainage/groundwater, soil heat, crop and relevant solute transport', 'PRESERVED_QUALIFIED',receipt['accepted_core']['active_processes'],'Activity in named applications is not exhaustive combination closure.')
row('Independent water and relevant CDE conservation', 'PRESERVED_QUALIFIED_DAILY_CRITERIA',receipt['acceptance'],dict(stronger_cumulative_criterion_pass=receipt['cumulative_contract_review']['stronger_cumulative_criterion_pass']))
row('Complete configured discrete convergence', 'PRESERVED_CONFIGURED_CRITERIA',dict(authority=PREFIX+'RELEASE06_DISCRETE_CONVERGENCE_SOURCE_AUDIT_V1.json',acceptance=receipt['acceptance']['configured_discrete_convergence']),'Independent recomputation of every nodal residual for all practical full periods is not established by configured solver diagnostics.')
row('Exact native cold restart and original output', 'PRESERVED_QUALIFIED',receipt['acceptance']['restart'])
row('Outer rollback, discard/replay and disk recovery', 'PRESERVED_QUALIFIED',receipt['acceptance']['rollback'],'Does not establish all legacy private inner substep state.')
row('Windows/Ubuntu O0/O2 qualification', 'PRESERVED_WITH_PROVIDER_SCOPE',receipt['original_qualification'],'Immutable original provider remains O2; generated donor/kernel have actual per-context O0/O2 identities.')
row('Reproducible installation and public commands', 'EXACT_SOURCE_PACKAGE_VERIFIED',dict(distribution=distribution,actual_member_Git_reads=len(package_rows),user_guide='docs/science/RELEASE06_PRACTICAL_USER_ROUTE.md'),'This is the actual admitted RELEASE06 package, not a silently rebuilt current-head package with new universal claims.')
row('Exact supported functions and parked/excluded lists', 'PRESENT_WITH_EXPLICIT_SCOPE',dict(catalog=PREFIX+'RELEASE06_SCOPE_CATALOG_V1.json',generic_scope=scope['generic_scope'],parked=scope['parked'],excluded=scope['excluded']))
row('Small architecture corrections preserve established invariants', 'PRESERVED_WITH_RECORDED_LIMITS',architecture,'A whole-repository unified physical-solver architecture is not proved by the accepted small adapter review.')
row('Existing fixed RC3 retained', 'PRESERVED_BY_CURRENT_DEPENDENCY_CLOSURE',receipt['acceptance']['RC3'])
row('Actual canonical admission and source/CI custody', 'VERIFIED_WITH_ACTUAL_ACTORS',dict(code=scientific['actual_code'],metadata=scientific['actual_metadata'],source_controls=545,metadata_controls=10))
row('Independent local and complete declared warm energy', 'QUALIFIED_BOUNDED_MODEL',dict(profiles=6,normal_prefixes=3544,caller_control_prefixes=2778,maximum_J_cm2=scientific['maximum_prefix_energy_residual_J_cm2'],gate_J_cm2='1e-9'),'Does not include original frozen-material latent inventory or whole crop chemical energy.')
row('Actual private B1 rollback', 'PRESERVED_QUALIFIED_BOUNDED_OWNER',scientific['original_private_B1_rollback'],'Universal private water/crop heap rollback remains unproved.')
row('Full model-wide energy balance', 'NOT_QUALIFIED_BLOCKED_PHYSICAL_CONTRACT',frontier['action_selection'],'Independent phase stocks/law/ports and full crop material/reaction owners are absent; extra arbitrary synthetic cases cannot certify authentic original physics.')
row('Correct B1 where independently demonstrated necessary', 'NO_NEW_DEFAULT_CORRECTION_JUSTIFIED',dict(current_source_frontier=frontier['status'],five_relevant_sources_literal=True),'Absence of full-model inventories is not evidence that the accepted sensible-heat arithmetic is numerically defective.')
row('Complete historically supported functional inventory', 'INCOMPLETE_NOT_PROVED',dict(catalog_units=63,reader_sites=983,guard_sites=368,direct_call_sites=2322,valid_configuration_denominator_complete=False,gap_functional_completeness=gap['functional_completeness']),'The current historical catalog explicitly disclaims completeness; practical release completion cannot be used as proof of this broader goal.')
row('Compact remaining historical programme', 'PRESENT_UNFINISHED',status['remaining_historical_program'],'Parked specialties and original unknown/censored/negative/reference-defect roles stay unchanged.')
row('General scientific equivalence', 'NOT_QUALIFIED',status['release_judgements']['SCIENTIFIC_EQUIVALENCE'])
row('SWTILL1 with SWBOTB9 and active macro excluded', 'PRESERVED',dict(scope_exclusions=scope['excluded'],actual_or_negative_excluded_pair_model_selections=0,macro_changes_selected=False))
row('Reuse unchanged scientific proof and avoid Cartesian campaigning', 'PRESERVED',dict(model_executions_this_audit=0,compiler_executions_this_audit=0,new_physical_units_selected=0))
row('Final general release/tag', 'NOT_CLAIMED_BY_THIS_SCIENTIFIC_WORK',dict(practical_admission=receipt['pr_url'],current_optional_energy_admission='https://github.com/abhedwig-cell/SWAP5/pull/2116'),'No final universal release/tag is inferred from narrower canonical qualifications.')
q=dict(schema='SCIENCE126_FULL_GOAL_REQUIREMENT_COMPLETION_AUDIT_V1',actual_canonical=HEAD,
 objective_preserved='Historically supported functional SWAP4.3.1 migration without active macropores; practical RELEASE06 priorities and later full-energy/local-residual/internal-rollback requests remain distinct.',
 previous_goal_turn_classification='PROGRESS: actual SCIENCE124 canonical code/metadata admission, original-byte custody and clean Git restoration completed.',
 current_turn_classification='NO_MODEL_OR_IMPLEMENTATION_PROGRESS: requirement audit confirms the existing full historical/scientific impasse; no new scientific qualification is claimed.',
 requirements=rows,source_evidence=evidence,source_package_actual_member_Git_proof=package_rows,
 practical_release_judgments=status['release_judgements'],completion_claim=False,goal_status_remains_active=True,
 blocking_condition='Broader original historical/scientific completion lacks a complete accepted functional-domain proof and independently specified original full-material phase/crop energy state, laws and ports. No accepted authentic-source identity may be invented. Practical supported routes remain qualified.',
 safe_action_review=dict(repeat_completed_periods='NOT_SELECTED_UNCHANGED',retune_B1_without_defect='NOT_SELECTED_NO_CAUSAL_DEFECT',
 invent_original_phase_or_crop_data='REFUSED_FALSE_IDENTITY',new_arbitrary_synthetic_variant='DOES_NOT_DISCHARGE_ORIGINAL_COMPLETION_REQUIREMENTS',
 excluded_pair='NO_MODEL_OR_NEGATIVE_SELECTION_ALLOWED',promote_global_from_warm_subset='REFUSED_SCOPE_MISMATCH'),
 whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,
 excluded_pair_actual_or_negative_model_selections=0,root_task_finished=False)
(W/'GOAL_COMPLETION_AUDIT126_V1.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps(dict(actual_canonical=HEAD,requirements=len(rows),package_members_checked_against_actual_Git=len(package_rows),original_source_units_checked=63,completion_claim=False,goal_status='active',models=0,compilers=0)))
