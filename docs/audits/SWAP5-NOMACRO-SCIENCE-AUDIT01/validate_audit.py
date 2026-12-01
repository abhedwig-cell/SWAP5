"""Dossier integrity/scope validation, explicitly not a scientific PASS gate."""
import ast,csv,hashlib,json,subprocess,zipfile
from pathlib import Path
R=Path(__file__).resolve().parent;E=R/'evidence';repo=R.parents[2]
def load(n):return json.loads((E/n).read_text())
def main():
 required=['AUDIT_SCOPE_AND_BASELINE.md','ORIGINAL_FUNCTIONAL_DENOMINATOR.csv','NUMERICAL_VERIFICATION_PLAN_AND_RESULTS.md','SCIENTIFIC_REFERENCE_AND_DEFECT_MATRIX.md','ARCHITECTURE_AND_RELEASE_REVIEW.md','INDEPENDENT_FINDINGS.md','FINAL_DECISION.md']
 assert all((R/p).is_file() and (R/p).stat().st_size>100 for p in required)
 for p in R.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
 claimed=list(csv.DictReader((R/'CLAIM_EVIDENCE_MATRIX.csv').open()));assert all(r['status'] in ['PASS','FAIL','NOT_TESTED','INCONCLUSIVE'] for r in claimed)
 index=load('RAW_AUDIT_OUTPUTS.index.json');raw=E/index['archive'];assert hashlib.sha256(raw.read_bytes()).hexdigest()==index['sha256']
 with zipfile.ZipFile(raw) as z:
  assert set(z.namelist())==set(index['members'])
  for name,item in index['members'].items():assert hashlib.sha256(z.read(name)).hexdigest()==item['sha256']
 restart=load('restart_results.json');assert len(restart)==18
 assert all(r['revision_excluded_fields_exact'] and r['terminal_result_end_control_vs_resume_equal'] and r['terminal_macro_bin_control_vs_resume_equal'] for r in restart)
 clean=load('fresh_rc3_independent_results.json');assert [r['records'] for r in clean]==[1827,1096,1461]
 assert all(r['daily_guards_pass'] and r['physical_and_diagnostic_fields_except_instance_revision_exact'] for r in clean)
 refinement=load('refinement_independent_balances.json');assert sum(x['complete'] for x in refinement)==15
 norms=load('refinement_norms.json');assert len(norms)==6 and all(x['status']=='EXECUTED' for x in norms)
 assert not next(x for x in norms if x['project']=='grass' and x['family']=='space')['all_screens_pass']
 assert not next(x for x in norms if x['project']=='hupsel' and x['family']=='space')['all_screens_pass']
 observed=load('richards-observer-v6/RESULT.json')['results'];assert sum(x['successful_solver_steps'] for x in observed)==473 and sum(x['node_equations'] for x in observed)==48133
 assert all(x['printed_data_exact'] and x['whole_source_inverse'] for x in observed)
 matrix=load('matrix-audit-v3/RESULT.json')['results'];assert len(matrix)==16
 assert sum(x.get('predeclared_screens_pass') is False for x in matrix)==4
 # Every tracked or untracked change must remain in the isolated audit namespace.
 changed=subprocess.check_output(['git','-C',str(repo),'diff','--name-only','306589fea3353cde0fe61d04d018d3bf93cef759']).decode().splitlines()
 untracked=subprocess.check_output(['git','-C',str(repo),'ls-files','--others','--exclude-standard']).decode().splitlines()
 assert all(p.startswith('docs/audits/SWAP5-NOMACRO-SCIENCE-AUDIT01/') for p in changed+untracked)
 result=dict(dossier_integrity='PASS',scientific_certification='NOT_GRANTED',required_outputs=len(required),claims=len(claimed),raw_members_verified=len(index['members']),raw_sha256=index['sha256'],production_diff_files=0,negative_refinement_and_matrix_results_preserved=True)
 (E/'DOSSIER_VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
