"""Read current source to resolve full-energy eligibility, never rerun sealed owners."""
import copy,io,json,pathlib,subprocess,sys,zipfile
R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science114.audit import findings,PATHS,MEMBERS,ARCHIVE,ARCHIVE_SHA,BASE
W=pathlib.Path(__file__).parent
head=git('rev-parse','HEAD').decode().strip();assert head=='d56aaaaf513f9dc060477ff4697043370e2e30f0' and not git('status','--porcelain')
raw=git('show',head+':'+ARCHIVE);assert H(raw)==ARCHIVE_SHA
with zipfile.ZipFile(io.BytesIO(raw)) as z:original={p:z.read(p) for p in MEMBERS}
assert {p:H(b) for p,b in original.items()}==MEMBERS
current={p:git('show',head+':'+p) for p in PATHS}
result=findings(original,current)
source={p:dict(current_blob=git('rev-parse',head+':'+p).decode().strip(),sha256=H(b),literal_to_original_frontier_audit=git('show',BASE+':'+p)==b) for p,b in current.items()}
assert all(v['literal_to_original_frontier_audit'] for v in source.values())
assert result['RFCP_is_independently_owned_ice_inventory'] is False
assert result['original_inspected_numeric_B1_explicit_latent_term'] is False
assert result['current_explicit_warm_bridge_refuses_active_RFCP'] is True
controls=[]
def reject(name,orig,now):
 try:findings(orig,now)
 except AssertionError:controls.append(dict(name=name,refused=True))
 else:raise AssertionError('False frontier promotion accepted: '+name)
altered=dict(original);altered['SWAP/frozencond.f90']=altered['SWAP/frozencond.f90'].replace(b'(tsoil(node)-tfrostend)/(tfroststa-tfrostend)',b'0.5d0')
assert altered!=original;reject('RFCP reduction is not an observed phase inventory',altered,current)
altered=dict(current);altered[PATHS[0]]=altered[PATHS[0]].replace(b'any(rfcp(1:numnod)/=1d0)',b'.false.')
assert altered!=current;reject('warm route cannot bypass phase refusal',original,altered)
altered=dict(current);altered[PATHS[3]]=altered[PATHS[3]].replace(b'whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.',b'whole_crop_energy_complete=.true.,full_swap_energy_complete=.true.')
assert altered!=current;reject('finite interception is not whole crop completeness',original,altered)
frontier=json.loads(git('show',head+':integration/nomacro-science114/ENERGY_FRONTIER_V1.json'))
q=dict(schema='SCIENCE125_CURRENT_ORIGINAL_FULL_ENERGY_FRONTIER_AND_NEXT_SELECTION_V1',
 status='CURRENT_MISSING_FULL_MATERIAL_CONTRACT_CONFIRMED_NO_NEW_DEFAULT_B1_DEFECT_DEMONSTRATED',
 actual_reader_source=head,original_archive=dict(path=ARCHIVE,sha256=H(raw),blob=git('rev-parse',head+':'+ARCHIVE).decode().strip()),
 original_members=MEMBERS,current_source=source,pure_source_findings=result,semantic_counterfactuals=controls,
 already_qualified_science124_code='bb7b3943d56b60273e2f53298b20b4fc1188b342',
 already_qualified_science124_final_recovery='6c5f623336f2b6b71ed6995f4e0d0017dcc87882',
 full_energy_obligations=frontier,
 action_selection=[
 dict(action='Repeat completed warm energy periods or internal B1 rollback',selection='NOT_SELECTED_UNCHANGED',reason='Actual retained contracts and code-source preservation already qualify those scopes.'),
 dict(action='Patch default B1 heat arithmetic',selection='NOT_SELECTED_NO_DEMONSTRATED_DEFECT',reason='The scoped current source and independent warm residual proof do not establish an incorrect default equation under its declared sensible-heat contract.'),
 dict(action='Promote original frozen-material total energy',selection='BLOCKED_PHYSICAL_STATE_AND_CONSTITUTIVE_CONTRACT',reason='Original inspected numeric B1 has no independent ice stock or latent term. RFCP is a hydraulic reduction diagnostic. Independent liquid/ice inventories, phase law on actual pressure domain, hydraulic phase ports, calorics and transactional/native owners are required.'),
 dict(action='Promote whole crop and chemical energy',selection='BLOCKED_ADDITIONAL_MATERIAL_AND_REACTION_OWNERS',reason='Current finite interception deliberately does not own all tissue temperatures/capacities/biomass, chemical reference energies and actual assimilation, respiration, harvest, litter, root and residue enthalpy transfers.'),
 dict(action='Invent authentic field coefficients or infer ice from RFCP',selection='REFUSED_INVALID_SCIENTIFIC_CLAIM',reason='The user permits manufactured values for verification; this cannot turn them into original observed material identity or close absent physical state/ports.'),
 dict(action='Start another synthetic phase variant solely for global equivalence',selection='NOT_SELECTED_NO_NEW_HISTORICAL_INFORMATION',reason='Separate explicit phase57 and caloric13 contracts already exist. Another arbitrary manufactured variant cannot discharge the original-material inventory and coupling obligations.'),
 dict(action='Enable SWTILL1/SWBOTB9 or select it as negative case',selection='EXCLUDED_BY_USER',reason='Explicit exclusion persists; no model selection is allowed.'),
 ],
 production_default_B1_patch_selected=False,source_only_reader_not_a_scientific_PASS=True,old_closed_owners_executed=False,
 compiler_executions=0,model_executions=0,excluded_pair_actual_or_negative_model_selections=0,
 whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,original_frozen_material_full_energy_qualified=False,
 historical_scientific_equivalence='NOT_QUALIFIED',root_task_active=True)
(W/'CURRENT_FULL_ENERGY_FRONTIER125_V1.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps(dict(status=q['status'],actual_reader_source=head,current_relevant_sources_literal=len(source),semantic_controls=len(controls),models=0,compilers=0,whole_SWAP_energy_qualified=False)))
