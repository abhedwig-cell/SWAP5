"""Read exact canonical release authorities without promoting historical results."""
import argparse,hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser();p.add_argument('--ref',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 ref=g('rev-parse',a.ref+'^{commit}').decode().strip();paths=['docs/architecture/invariants.md','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md','integration/f-ci/nomacro-complete01/GAP_MATRIX.json','integration/f-ci/nomacro-complete01/STATUS.json','integration/f-ci/nomacro-rc3-20261117/QUALIFICATION.json','docs/science/RC3_USER_GUIDE.md','tools/solute/run_water.py']
 bodies={n:g('cat-file','blob',ref+':'+n) for n in paths};rc3=json.loads(bodies[paths[6]])
 delta=g('diff','--name-only',rc3['source_commit'],ref,'--','app','src','tools/solute','reference').decode().splitlines()
 result=dict(status='CURRENT_CANONICAL_PRACTICAL_RELEASE_ASSESSMENT_INCOMPLETE',canonical=ref,authorities={n:hashlib.sha256(b).hexdigest() for n,b in bodies.items()},prior_RC3_source=rc3['source_commit'],prior_RC3_status=rc3['status'],runtime_dependency_delta_since_RC3=delta,unchanged_RC3_qualification_automatically_inherited=False,
 release_judgements={k:'NOT_YET_ESTABLISHED_ON_FINAL_CANONICAL' for k in ['TECHNICAL_RELEASE_READY','PRACTICAL_FUNCTIONAL_COMPLETE','HISTORICAL_COMPATIBILITY_COMPLETE','SCIENTIFIC_EQUIVALENCE']},
 required_applications=[dict(name=n,status='CURRENT_DEPENDENCY_BOUND_QUALIFICATION_REQUIRED') for n in ['Grassgrowth','Hupsel','SaltFarm','Independent active drainage and groundwater application','Soil heat application','Crop and constituent transport application']],
 core_scope=['Common soil hydraulics and absolute water balance','Evaporation, root uptake and crop processes','Numerical soil heat within documented physical limits','Drainage and relevant lower boundaries','Legacy input/output, restart and transactions','Relevant conservative and reactive transport'],
 parked_specialist_work=['Unfinished mean7 irrigation selector campaign','Further mean7 reactive irrigation combinations','Unneeded historical selector Cartesian coverage'],
 exclusions=['Active macropores','SWTILL1 with SWBOTB9'],
 blockers=[dict(kind='USER_INTERFACE',finding='Canonical CLI keeps custom experimental projects separate from --no-macro-release; general project usability must be established, not inferred from three registered examples'),dict(kind='MISSING_CURRENT_EVIDENCE',finding='Prior RC3 cannot be promoted across the recorded runtime delta without dependency reconciliation'),dict(kind='SCIENTIFIC_DECISION',finding='Retain Hupsel prefix failure, oxygen/reference limitations and incomplete whole heat energy; distinguish them from practical functionality')],
 architecture_review=dict(invariants=[1,2,3,7,9,13,22,23,25,26],status='CURRENT_IMPLEMENTATION_REVIEW_REQUIRED_NO_REWRITE_SELECTED'),compiler_executions=0,model_executions=0,release_promoted=False)
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(dict(canonical=ref,runtime_delta_files=len(delta),release_promoted=False)))
if __name__=='__main__':main()
