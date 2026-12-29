"""Preserve actual RC1 original HTTP source reports; no fabricated C execution."""
import hashlib,io,json,pathlib,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy13.retain_raw import put_files
from tests.nomacro_energy47.current_scope import git
H=lambda b:hashlib.sha256(b).hexdigest()
P='3f34757c7009657a755dd26308cf2104c28be655';C='380bc3cd1e3ac040c0a3ec3a06fb2ad5532fe9db';S='e9c2cb77ddbabb9fee23c05fe777c8f1990facf4';M='458cfb47f9f6216e896d106b9de1db6ba011d61e'
def retain(directory):
 members={p.name:p.read_bytes() for p in directory.iterdir() if p.name in ['ACTUAL_API.json','ACTUAL_S.json','ACTUAL_M.json','S_ORIGINAL_HTTP.zip','M_ORIGINAL_HTTP.zip']};assert len(members)==5
 api=json.loads(members['ACTUAL_API.json']);assert api['pr']['merged'] and api['pr']['merge_commit_sha']==M and len(api['pr_runs'])==26 and len(api['canonical_runs'])==8
 assert all(r['status']=='completed' and r['conclusion']=='success' for r in api['pr_runs']+api['canonical_runs'])
 reports=[]
 for k,a in [('C',C),('S',S),('M',M)]:
  members[k+'.commit']=git('cat-file','commit',a);assert git('rev-parse',a+'^{tree}').decode().strip()=='dad987f0122ae25cbe8779afa33852e993bbfbc2'
  if k=='C':continue
  assert git('show','-s','--format=%P',a).decode().split()==[P,C]
  q=json.loads(members['ACTUAL_'+k+'.json']);assert q['actual_head']==q['source']['actual_head']==a
  z=zipfile.ZipFile(io.BytesIO(members[k+'_ORIGINAL_HTTP.zip']));assert z.testzip() is None and json.loads(z.read('modular-feedback/release-consolidation01.json'))==q
  q['actual_head']=q['source']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';reports.append(q)
 assert reports[0]==reports[1]
 mf=dict(schema='SWAP5_ENERGY47_ACTUAL_RC1_SOURCE_PREDECESSOR_V1',P=P,C=C,S=S,M=M,tree='dad987f0122ae25cbe8779afa33852e993bbfbc2',actual_C_tree_only_no_fabricated_C_execution_report=True,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in members.items()});members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in members.items():z.writestr(n,b)
 body=buf.getvalue();path='integration/nomacro-energy47/AUDIT/ACTUAL_RC1_PREDECESSOR_SOURCE_V1.zip';data=put_files('9626dbf9f641d8d0aef1f91c911c526cf464983b',{path:body},'refs/heads/codex/nomacro-energy47-rc1-predecessor-data','Preserve actual original RC1 S/M HTTP reports and actual C/S/M trees')
 actual=git('cat-file','blob',data+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,p in mf['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 result=dict(data=data,path=path,sha256=H(body),bytes=len(body),actual_C_tree_only_no_fabricated_C_execution_report=True,compiler_executions=0,model_executions=0);(directory/'CUSTODY_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':retain(pathlib.Path(sys.argv[1]))
