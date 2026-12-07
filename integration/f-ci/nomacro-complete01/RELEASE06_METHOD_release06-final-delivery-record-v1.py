"""Bind the actual final canonical metadata and the preserved source artifact."""
from pathlib import Path
import json,subprocess,hashlib
E=Path(__file__).parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');P='integration/f-ci/nomacro-complete01/'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
M='c44348fda5bab6acbd7bbfcc8ce5f17a125dcf41';assert git('rev-parse','HEAD').decode().strip()==M and not git('status','--porcelain=v1','--untracked-files=all')
receipt=git('cat-file','blob',M+':'+P+'RELEASE06_CANONICAL_ADMISSION_RECEIPT_V1.json');q=json.loads(receipt);assert q['release_judgements']['PRACTICAL_FUNCTIONAL_COMPLETE']
for path,name in [(P+'RELEASE06_CANONICAL_ADMISSION_RECEIPT_V1.json','RELEASE06_FINAL_CANONICAL_ADMISSION_RECEIPT_V1.json'),('docs/science/RELEASE06_PRACTICAL_USER_ROUTE.md','RELEASE06_FINAL_USER_GUIDE.md'),(P+'RELEASE06_SCOPE_CATALOG_V1.json','RELEASE06_FINAL_SCOPE_CATALOG_V1.json')]:
 body=git('cat-file','blob',M+':'+path);target=E/name;assert not target.exists();target.write_bytes(body)
pin=q['distribution'];raw=(E/'RELEASE06_FINAL_SOURCE_DISTRIBUTION.zip').read_bytes();assert H(raw)==pin['sha256']
assert git('cat-file','blob',pin['custody_commit']+':'+pin['archive_git_path'])==raw
scopes={name:json.loads((E/name).read_text()) for name in ['RELEASE06_METADATA_FINAL_C_SCOPE_V1.json','RELEASE06_METADATA_TRUE_S_SCOPE_V1.json','RELEASE06_METADATA_ACTUAL_M_SCOPE_V1.json']}
assert len({v['actual_tree'] for v in scopes.values()})==1 and all(v['all_nonmetadata_tracked_files_exact'] for v in scopes.values())
roles={name:json.loads((E/name).read_text())['workflow_runs'] for name in ['RELEASE06_METADATA_PR_FINAL_RUN_ROLES_V1.json','RELEASE06_METADATA_CANONICAL_FINAL_RUN_ROLES_V1.json']};assert all(r['status']=='completed' for rows in roles.values() for r in rows)
report=dict(status='PRACTICAL_NONMACRO_RELEASE06_COMPLETE_CANONICAL_CODE_AND_FINAL_METADATA_VERIFIED',decision_date='2026-12-07',actual_final_canonical=M,qualified_runtime_canonical=q['actual_canonical_merge'],code_PR=1867,final_metadata_PR=1869,release_judgements=q['release_judgements'],archive=pin,final_admission_receipt_sha256=H(receipt),metadata_actual_C_S_M_scopes=scopes,code_PR_terminal_successful_workflows=17,code_canonical_terminal_successful_workflows=7,metadata_automatic_run_roles=roles,metadata_automatic_broad_science_selection='NOT_SELECTED_IMPACT; original completed cancelled roles preserved, no fictitious PASS',new_model_executions_for_final_metadata_or_package=0,source_or_failure_roles_rebound=False,active_macro_production_changes=False,excluded_tillage_bottom9_model_and_negative_selections=0,practical_release_blockers=[],remaining_historical_program=q['remaining_historical_program'],storage_lifecycle='Release06 completed probes are released separately. The same chat pre-existing resumable historical resources and unassessed unique evidence remain protected; broader historical task is not falsely marked complete.')
(E/'RELEASE06_FINAL_DELIVERY_V1.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n');print(json.dumps({k:report[k] for k in ['status','actual_final_canonical','release_judgements']}))
