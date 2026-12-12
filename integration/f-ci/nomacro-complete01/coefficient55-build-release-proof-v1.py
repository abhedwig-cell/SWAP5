"""Prove central original bytes before releasing closed owned build copies."""
from pathlib import Path
import collections,hashlib,io,json,subprocess,zipfile
E=Path(__file__).parent;W=E.parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
C='56da8e6afb7a6e8bb5e918606585b798d8d30d1e';TASK='01a1e8b4-228b-75f1-8ac4-b07ca1e15713'
H=lambda b:hashlib.sha256(b).hexdigest()
g=lambda *a,**kw:subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*a],cwd=R,**kw)
P='integration/f-ci/nomacro-complete01/'
assert g('rev-parse','HEAD').decode().strip()==C and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
inventory=json.loads(g('show',C+':'+P+'COEFFICIENT55_QUALIFIED_RAW_INVENTORY_V1.json'))
manifests={};lookup={}
for stem,pin in inventory['archives'].items():
 if 'UBUNTU' in stem:continue
 raw=g('show',C+':'+P+stem+'.json');assert H(raw)==pin['manifest_sha256']
 record=json.loads(raw);assert record['sha256']==pin['archive_sha256']
 manifests[stem]=record
 for name,item in record['members'].items():lookup.setdefault(item['sha256'],[]).append((stem,name,item['bytes']))
state=json.loads(Path('C:/Users/Veldh012/.codex/storage/swap5/state.json').read_bytes())
names=['c55f0v2','c55f2v1','c55wb0v1','c55wb2v1','c55p0v2','c55p2v2','c55a0v1','c55a2v1']
records=[];needed=collections.defaultdict(dict)
for name in names:
 path=W/name;resource=next(v for v in state['resources'].values() if Path(v['path'])==path and v['task']==TASK)
 assert resource['kind']=='build' and resource['source_ref'] and resource['recipe'] and resource['released'] is None
 assert subprocess.run(['git','merge-base','--is-ancestor',resource['source_ref'],C],cwd=R).returncode==0
 item=dict(path=str(path),source_ref=resource['source_ref'],recipe=resource['recipe'],compiler_products=[],retained_scientific_or_generated_bytes=[],unmatched=[])
 for p in path.rglob('*'):
  if not p.is_file():continue
  rel=p.relative_to(path).as_posix()
  if p.suffix.lower() in ('.o','.mod','.a'):
   item['compiler_products'].append(rel);continue
  raw=p.read_bytes();sha=H(raw);matches=lookup.get(sha,[])
  if not matches:item['unmatched'].append(dict(path=rel,bytes=len(raw),sha256=sha));continue
  stem,member,size=matches[0];assert size==len(raw)
  needed[stem][member]=sha
  item['retained_scientific_or_generated_bytes'].append(dict(path=rel,bytes=len(raw),sha256=sha,archive=stem,original_member=member))
 item['eligible_for_owned_release']=not item['unmatched']
 records.append(item)
actual=[]
for stem,members in needed.items():
 record=manifests[stem];parts=[]
 for part in record['parts']:
  raw=g('show',C+':'+P+part['file']);assert len(raw)==part['bytes'] and H(raw)==part['sha256'];parts.append(raw)
 raw=b''.join(parts);assert len(raw)==record['bytes'] and H(raw)==record['sha256']
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  for member,sha in members.items():assert H(z.read(member))==sha
 actual.append(dict(archive=stem,archive_sha256=H(raw),original_members_actually_read_and_matched=len(members)))
assert g('rev-parse','HEAD').decode().strip()==C and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
q=dict(status='CLOSED_BUILD_REPRODUCIBLE_COMPILER_PRODUCTS_AND_ACTUAL_CENTRAL_ARCHIVE_MEMBER_PROOF',actual_candidate=C,central_data='57f3e661ac4f074dcf5973d07ae341ef6e1f2278',task=TASK,resources=records,actual_Git_archives_read=actual,unique_scientific_source_input_or_raw_deleted=False,release_performed=False,models_or_compilers_executed=0)
out=E/'COEFFICIENT55_CLOSED_BUILD_RELEASE_PROOF_V1.json'
with out.open('x',encoding='utf8') as f:json.dump(q,f,indent=2);f.write('\n')
for v in records:print(Path(v['path']).name,v['eligible_for_owned_release'],len(v['retained_scientific_or_generated_bytes']),len(v['compiler_products']),len(v['unmatched']),flush=True)
