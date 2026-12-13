import json,pathlib,subprocess,sys
R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');W=pathlib.Path(__file__).parent
def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
META='59e9e83ef5241d30a95d8469245cd4911225e83b';ref='refs/heads/codex/nomacro-science109-numeric-diagnostic-source';assert g('rev-parse','HEAD').decode().strip()==META and not g('status','--porcelain') and not g('for-each-ref','--format=%(refname)',ref)
pin=json.loads((W/'UNCHANGED108_METADATA_CUSTODY_V1.json').read_bytes());names=['diagnostic.py','numeric_diagnosis.py','CONTRACT.md','NUMERIC_DIAGNOSTIC_CONTRACT.md','UNCHANGED108_METADATA_CUSTODY_V1.json','RETAIN_NUMERIC_DIAGNOSTIC_SOURCE109.py','DIAGNOSIS109_V1.json','DIAGNOSTIC_SOURCE109_CUSTODY_V1.json'];rows=[];bodies={}
for n in names:
 b=(W/n).read_bytes();oid=g('hash-object','-w','--stdin',body=b).decode().strip();rows.append('100644 blob '+oid+'\t'+n+'\n');bodies[n]=b
tree=g('mktree',body=''.join(sorted(rows)).encode()).decode().strip();commit=g('commit-tree',tree,'-p',META,'-p',pin['data'],body=b'Persist read-only exact-word cross-profile diagnosis recipe before execution; no physical changes or scientific promotion\n').decode().strip();g('update-ref',ref,commit,'0'*40)
for n,b in bodies.items():assert g('show',commit+':'+n)==b
receipt=dict(data=commit,ref=ref,actual_application_authority='7b7142b61829361e268054a0b7ff600204cd9996',actual_metadata_authority=META,exact_recipe_bytes_read_back=True,scientific_qualification=False,model_executions=0,compiler_executions=0);(W/'NUMERIC_DIAGNOSTIC_SOURCE109_CUSTODY_V2.json').write_text(json.dumps(receipt,indent=2)+'\n');g('push','origin',ref);print(json.dumps(receipt))
