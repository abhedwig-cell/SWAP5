"""Retain original HTTP once and exact deduplicated local outcomes/negatives."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='fd1cb3b01c0b754f25a10cc3c88e151b490b3db8'
PARENT='f6d174c3e48b6c2690e636b896ae6ec854ed9912'
PREFIX='integration/nomacro-energy32/RAW/'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def enc(v):return (json.dumps(v,indent=2)+'\n').encode()
def packed(members,extra):
 manifest=dict(**extra,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())});members=dict(members,**{'MANIFEST.json':enc(manifest)})
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 return out.getvalue(),manifest
def retain(audit,local_builds):
 assert not git('status','--porcelain=v1','--untracked-files=all')
 api=json.loads((audit/'SCI_NATIVE_API.json').read_bytes());assert api['source']==SCI and api['run']==48206286840
 assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
 members={'API.json':enc(api)};contexts=set();nested={};containers=[]
 for q in api['artifacts']:
  aid=str(q['id']);body=(audit/'http'/(aid+'.zip')).read_bytes();assert H(body)==q['digest'].split(':')[1] and len(body)==q['size_in_bytes']
  container='native/'+aid+'.zip';members[container]=body
  z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;containers.append(z)
  for n in z.namelist():
   if not n.endswith('/'):nested.setdefault(H(z.read(n)),[]).append((z,n,dict(kind='nested_current_HTTP',container=container,member=n)))
  folder=audit/('inspection-'+aid+'-v1');r=json.loads((folder/'RESULT.json').read_bytes());assert r['status']=='ORIGINAL_NATIVE_HTTP_ACTUAL_JOINT_SOIL_PHASE_PARENT_AND_WHOLE_PREFIX_FRESH_PROCESS_RESTORE_RETRY_CUSTODY_PASS' and r['actual_scientific_source']==SCI
  contexts.add((r['compiler_sha256'],r['optimization']))
  for p in folder.glob('*.json'):members['read/'+aid+'/'+p.name]=p.read_bytes()
 assert len(contexts)==4
 for folder,prefix in [('tests/nomacro_energy32','method'),('integration/nomacro-energy32','contract')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[prefix+'/'+p.name]=p.read_bytes()
 from tests.nomacro_energy32.run import SOURCES
 for name in SOURCES+['reference/soil-energy08/oracle.py']:members['source/'+name]=(ROOT/name).read_bytes()
 current,cm=packed(members,dict(schema='SWAP5_ENERGY32_CURRENT_ORIGINAL_HTTP_V1',scientific_source=SCI,scientific_run=api['run'],actual_storage_source=git('rev-parse','HEAD').decode().strip(),original_independent_reader_source='5c6c8a4633fc7bf5599c3d1c40745c20ea66ea41',whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0))
 payload={};inventory={};direct={H(b):(n,b) for n,b in members.items()}
 for label,folder in [('audit',audit)]+[('local-'+p.name,p) for p in local_builds]:
  for p in sorted(folder.rglob('*')):
   if not p.is_file():continue
   assert '__pycache__' not in p.parts
   name=label+'/'+p.relative_to(folder).as_posix();b=p.read_bytes();sha=H(b);where=None
   if sha in direct and direct[sha][1]==b:where=dict(kind='current_member',member=direct[sha][0])
   if where is None:
    for z,n,descriptor in nested.get(sha,[]):
     if z.read(n)==b:where=descriptor;break
   if where is None:
    n='payload/'+sha
    if n in payload:assert payload[n]==b
    else:payload[n]=b
    where=dict(kind='payload',member=n)
   inventory[name]=dict(bytes=len(b),sha256=sha,storage=where)
 payload['ORIGINAL_FILE_INVENTORY.json']=enc(inventory)
 history,hm=packed(payload,dict(schema='SWAP5_ENERGY32_EXACT_LOCAL_HISTORY_V1',actual_storage_source=git('rev-parse','HEAD').decode().strip(),original_paths=len(inventory),negative_roles_retained=True,old_identity_rewritten=False,current_zip_sha256=H(current)))
 files={};indexes={}
 for kind,body in [('CURRENT',current),('HISTORY',history)]:
  stem=PREFIX+'ENERGY32_'+kind+'_RAW_V1.zip';parts=[]
  for i,offset in enumerate(range(0,len(body),8*1024**2),1):
   p=stem+'.part'+str(i).zfill(3);piece=body[offset:offset+8*1024**2];files[p]=piece;parts.append(dict(path=p,bytes=len(piece),sha256=H(piece)))
  index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',bytes=len(body),sha256=H(body),parts=parts);files[stem+'.parts.json']=enc(index);indexes[kind]=index
 stage=put_files(PARENT,files,'refs/heads/codex/nomacro-energy32-native-staging','Preserve exact native contact energy and original local negative roles')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',PARENT,'-p',git('rev-parse','HEAD').decode().strip(),'-m','Retain Energy32 original native HTTP and exact local recovery inventory').decode().strip()
 archives={}
 for kind,index in indexes.items():
  body=b''.join(git('cat-file','blob',commit+':'+p['path']) for p in index['parts']);assert H(body)==index['sha256'] and len(body)==index['bytes']
  z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
  for n,q in (cm if kind=='CURRENT' else hm)['files'].items():b=z.read(n);assert len(b)==q['bytes'] and H(b)==q['sha256']
  archives[kind]=z
 recovered_containers={}
 for name,q in inventory.items():
  s=q['storage']
  if s['kind']=='payload':b=archives['HISTORY'].read(s['member'])
  elif s['kind']=='current_member':b=archives['CURRENT'].read(s['member'])
  else:
   if s['container'] not in recovered_containers:recovered_containers[s['container']]=zipfile.ZipFile(io.BytesIO(archives['CURRENT'].read(s['container'])))
   b=recovered_containers[s['container']].read(s['member'])
  assert H(b)==q['sha256'] and len(b)==q['bytes'],name
 git('update-ref','refs/heads/codex/nomacro-energy32-data01',commit,'0'*40)
 result=dict(data_commit=commit,indexes=indexes,original_local_paths=len(inventory),original_local_bytes=sum(q['bytes'] for q in inventory.values()),unique_local_bodies=len(payload)-1,all_actual_Git_bytes_and_original_recoveries_verified=True,old_model_periods_repeated=0)
 (audit/'RAW_CUSTODY_RESULT.json').write_bytes(enc(result));print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--local-build',type=pathlib.Path,required=True,action='append');a=p.parse_args();retain(a.audit,a.local_build)
