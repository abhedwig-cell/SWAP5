"""Read actual Fortran providers/imports and immutable branch differences."""
import argparse,hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CANONICAL='5b28544af10acfa9f23a49ccc7fb0140bef78821'
HISTORICAL='e7e8463b2a78147197d310425b16430a214b0c7b'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def sources(ref):
 names=[p for p in git('ls-tree','-r','--name-only',ref,'--','src').decode().splitlines()if p.lower().endswith('.f90')]
 p=subprocess.run(['git','cat-file','--batch'],cwd=ROOT,input=b''.join((ref+':'+n+'\n').encode()for n in names),capture_output=True,check=True)
 offset=0;result={}
 for name in names:
  end=p.stdout.index(b'\n',offset);header=p.stdout[offset:end].split();assert len(header)==3 and header[1]==b'blob'
  length=int(header[2]);body=p.stdout[end+1:end+1+length];offset=end+length+2
  text=body.decode(errors='replace');modules=re.findall(r'^\s*module\s+(?!procedure\b|function\b|subroutine\b)([a-z]\w*)',text,re.I|re.M)
  uses=re.findall(r'^\s*use\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?([a-z]\w*)',text,re.I|re.M)
  result[name]=dict(oid=header[0].decode(),sha256=hashlib.sha256(body).hexdigest(),bytes=length,modules=sorted(set(x.lower()for x in modules)),uses=sorted(set(x.lower()for x in uses)))
 assert offset==len(p.stdout)
 return result
def classify():
 now,old=sources(CANONICAL),sources(HISTORICAL);providers={m:p for p,q in now.items()for m in q['modules']};old_names={m for q in old.values()for m in q['modules']};old_only=old_names-set(providers)
 roots=['mod_fmr_production_application_bootstrap','mod_macropore_hydraulic_wall_rates','mod_fmr_macropore_core_profile'];reachable=set()
 def visit(path):
  if path in reachable:return
  reachable.add(path)
  for module in now[path]['uses']:
   if module in providers:visit(providers[module])
 for root in roots:visit(providers[root])
 hidden={p:sorted(set(now[p]['uses'])&old_only)for p in reachable if set(now[p]['uses'])&old_only};assert not hidden,hidden
 qualified=set(json.loads(git('show',CANONICAL+':integration/macro-core-priority04/STATUS.json'))['production_delta']);rows=[]
 for path in sorted(set(now)|set(old)):
  a,b=now.get(path),old.get(path)
  if a and b and a['oid']==b['oid']:continue
  if path in qualified and '/process/macropore/'in path:group='A_qualified_process';reason='Current admitted implementation, included in actual macro production dependency surface; retain canonical rather than extract the old version.'
  elif path in qualified:group='B_shared_interface';reason='Current admitted state/adapter/solver/runtime boundary; preserve canonical ABI and native schema, not the historical branch implementation.'
  elif b and not a and set(b['modules'])<=old_only:group='C_unselected_research';reason='Historical-only provider, not imported by the qualified current production closure; preserve as separately identified research evidence, no extraction.'
  else:group='D_superseded_or_other';reason='Different historical implementation or unrelated source; no admission inferred from filename/history and no wholesale branch merge.'
  rows.append(dict(path=path,classification=group,reason=reason,current=a,historical=b,current_public_dependency=path in reachable,action='KEEP_CURRENT_NO_BRANCH_EXTRACTION'))
 return dict(canonical=CANONICAL,historical_macro_branch=HISTORICAL,current_source_tree=git('rev-parse',CANONICAL+':src').decode().strip(),historical_source_tree=git('rev-parse',HISTORICAL+':src').decode().strip(),qualified_public_roots=roots,actual_current_reachable_source_files=sorted(reachable),historical_only_modules=sorted(old_only),hidden_historical_only_imports=hidden,classification_counts={g:sum(x['classification']==g for x in rows)for g in sorted(set(x['classification']for x in rows))},changed_sources=rows,source_graph_is_not_scientific_inheritance_authority=True,whole_macro_branch_merge_selected=False)
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();d=classify();a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d['classification_counts']),len(d['actual_current_reachable_source_files']))
if __name__=='__main__':main()
