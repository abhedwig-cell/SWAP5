"""Reconstruct source/guard/codec inventories and PR surfaces at a pinned ref."""
import ast,hashlib,json,re,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2];O=R/'integration/nomacro-modularity01'
PIN='33000391f7a654756ba63d07b06fd9730536bb08'
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
def save(n,q):(O/n).write_text(json.dumps(q,indent=2)+'\n')
paths=git('ls-tree','-r','--name-only',PIN).decode().splitlines()
merges=[]
for line in git('log','--first-parent','--format=%H|%cI|%s',PIN,'-80').decode().splitlines():
 sha,stamp,subject=line.split('|',2);match=re.search(r'#(\d+)',subject)
 explicit={'1fe792db48772b4598e13a98a4fd9d12f5446a96':1847,'5a81ad9260fffcb4a6636714314481a4a8f87633':1848,'306589fea3353cde0fe61d04d018d3bf93cef759':1824,'63a6b5741dbd9ddb551025f4aceedfa32794f131':1827,'ec3242c2f5b2036c6ccd20a122b6b268ccda7838':1828,'b9200802b93ff8d9bbbdf5d078c28052a11e6dff':1829}
 pr=explicit.get(sha,int(match[1]) if match else 0)
 if not 1821<=pr<=1849:continue
 changed=git('diff','--name-only',sha+'^1',sha).decode().splitlines()
 merges.append(dict(pr=pr,merge=sha,time=stamp,subject=subject,pr_identity_source='Git history reconciled with admitted records and fetched issue metadata' if sha in explicit else 'Git subject',production_paths=[p for p in changed if p.startswith(('app/','src/'))],test_paths=[p for p in changed if p.startswith('tests/')],total_changed_paths=len(changed)))
save('PR_RECONCILIATION.json',dict(pin=PIN,first_parent_records=merges,missing_PR_numbers=sorted(set(range(1821,1850))-{q['pr'] for q in merges}),note='Non-merge PRs such as the separate audit are not invented as canonical merges.'))
guards=[];codecs=[];source=[]
for p in paths:
 if not p.startswith('app/hybrid_water/') or not p.endswith('.py'):continue
 raw=git('show',PIN+':'+p);tree=ast.parse(raw);lines=raw.decode().splitlines()
 for node in ast.walk(tree):
  if isinstance(node,ast.Raise):
   guards.append(dict(path=p,line=node.lineno,expression=ast.unparse(node.exc) if node.exc else 're-raise'))
  if isinstance(node,ast.Constant) and isinstance(node.value,bytes) and re.fullmatch(b'S[W5][A-Za-z0-9_]{5,14}',node.value):
   codecs.append(dict(path=p,line=node.lineno,tag=node.value.decode()))
 source.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),lines=len(lines)))
save('GUARD_INVENTORY.json',dict(pin=PIN,scope='Every Python raise in app/hybrid_water; not every Fortran rejection. Classification reviewed separately.',count=len(guards),entries=guards))
save('CODEC_INVENTORY.json',dict(pin=PIN,scope='Literal native/schema-like tags in Python; not a count of physical state types or reachable codecs.',unique_tags=len({v['tag'] for v in codecs}),occurrences=codecs))
save('ADAPTER_SOURCE_INVENTORY.json',dict(pin=PIN,files=source,total_lines=sum(v['lines'] for v in source)))
provider=R.parent/'modularity-execution/provider/build/swap-selected'
bundle=R.parent/'modularity-O0/tillage'
names=['swap.f90','tillage.f90','headcalc.f90','soilwater.f90','rootextraction.f90','temperature.f90','drainage.f90','boundbottom.f90','boundtop.f90','MOD_meteo.f90','MOD_cropdevelopment.f90','MOD_MvG_functions.f90','solute.f90','snow.f90','frost.f90','timecontrol.f90','variables.f90','swapoutput.f90']
graph=[]
for name in names:
 p=bundle/name
 if not p.is_file():p=provider/name
 if not p.is_file():continue
 raw=p.read_bytes();text=raw.decode('cp1252')
 for i,line in enumerate(text.splitlines(),1):
  value=line.split('!',1)[0].strip()
  if re.match(r'(?i)use\s+',value) or re.match(r'(?i)call\s+',value):
   graph.append(dict(file=name,line=i,statement=value,source_sha256=hashlib.sha256(raw).hexdigest(),source_kind='actual generated production donor' if p.parent==bundle else 'immutable original provider'))
save('ACTUAL_SOURCE_EDGES.json',dict(pin=PIN,provenance='Actual compiled tillage donor and unchanged provider, SHA-bound. USE/call edges, not a complete alias/mutation proof.',edges=graph))
print(dict(prs=len(merges),guards=len(guards),codec_literal_tags=len({v['tag'] for v in codecs}),adapter_files=len(source),adapter_lines=sum(v['lines'] for v in source),source_edges=len(graph)))
