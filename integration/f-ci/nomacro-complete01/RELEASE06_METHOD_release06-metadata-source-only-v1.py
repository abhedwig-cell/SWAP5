"""Check real metadata postimages against the already qualified canonical code."""
import argparse,hashlib,json,subprocess
from pathlib import Path
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');M='c63ba7cda085a0e7d16fb6c720bab01fd19bfa18';P='integration/f-ci/nomacro-complete01/'
ALLOWED={P+n for n in ['RELEASE06_STATUS.json','RELEASE06_CANONICAL_ADMISSION_RECEIPT_V1.json','RELEASE06_RECOVERY.md']}
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--ref',required=True);parser.add_argument('--report',type=Path,required=True);args=parser.parse_args()
 actual=git('rev-parse',args.ref+'^{commit}').decode().strip();git('merge-base','--is-ancestor',M,actual)
 assert not git('for-each-ref','--format=%(refname)','refs/replace')
 changed=set(git('diff','--name-only',M,actual).decode().splitlines());assert changed==ALLOWED,changed
 assert git('rev-parse',actual+':src')==git('rev-parse',M+':src')
 bodies={p:git('cat-file','blob',actual+':'+p) for p in ALLOWED}
 receipt=json.loads(bodies[P+'RELEASE06_CANONICAL_ADMISSION_RECEIPT_V1.json']);status=json.loads(bodies[P+'RELEASE06_STATUS.json'])
 assert receipt['actual_canonical_merge']==M and receipt['canonical_admitted'] is True
 assert receipt['release_judgements']==status['release_judgements']==dict(TECHNICAL_RELEASE_READY=True,PRACTICAL_FUNCTIONAL_COMPLETE=True,HISTORICAL_COMPATIBILITY_COMPLETE=False,SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
 assert receipt['excluded_tillage_bottom9_model_and_negative_selections']==0
 assert len(receipt['final_pr_workflows'])==17 and len(receipt['canonical_workflows'])==7
 assert all(r['status']=='completed' and r['conclusion']=='success' for r in receipt['final_pr_workflows']+receipt['canonical_workflows'])
 if actual==git('rev-parse','HEAD').decode().strip():
  assert not git('status','--porcelain=v1','--untracked-files=all')
  for path,body in bodies.items():assert (R/path).read_bytes().replace(b'\r\n',b'\n')==body
 q=dict(status='ACTUAL_METADATA_POSTIMAGE_ONLY_ALL_QUALIFIED_CODE_AND_EVIDENCE_EXACT',actual_commit=actual,actual_tree=git('rev-parse',actual+'^{tree}').decode().strip(),qualified_runtime_canonical_merge=M,changed_paths=sorted(changed),metadata_sha256={p:hashlib.sha256(b).hexdigest() for p,b in bodies.items()},all_nonmetadata_tracked_files_exact=True,all_production_SRC_app_public_tools_workflows_old_source_owners_and_scientific_evidence_exact=True,source_or_HEAD_projected=False,model_executions=0,compiler_executions=0,physical_test_selection='NOT_SELECTED_IMPACT: only the three explicitly permitted final metadata records changed; genuine canonical code/science proof belongs to M',release_judgements=receipt['release_judgements'])
 args.report.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8',newline='\n');print(json.dumps(q))
if __name__=='__main__':main()
