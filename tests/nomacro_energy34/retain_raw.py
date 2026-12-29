"""Once-central original E34 native/decoder HTTP and exact local failure history."""
import argparse,collections,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(ROOT))
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='d3371a24dfde57df504fb4dd2d59c27bc7093b07'
CONSUMER='481e756931bc84b2adaf46dd0f1ffbc3c8b04ae1'
READER_V1='9a1a5ce66c3ef91784a87a01dd2d41b126e6851c'
READER='e4c8f44fb466a1730a77dfc7b3b84c1e1e099648'
RESTORE_READER='7e0b3571806b2ddaa78ac3f65c33f54d76e3a37c'
PARENT='a825720a19cc01414928f238fff8d27b9f6a5ebd'
PREFIX='integration/nomacro-energy34/RAW/'
EXTERNAL={
 'E30_HISTORY':dict(ref='4a87cfc693bb52cedcae80e21161a3cc117ccfbe',path='integration/nomacro-energy30/RAW/ENERGY30_HISTORY_RAW_V1.zip.parts.json',sha256='45d9a94ce3790ed57a4780c730b099c3823a1edbb69081dd2f755c05e13df312'),
 'E33_CURRENT':dict(ref='9d0b55807653867ade6559c19c6e2e88c7bcea40',path='integration/nomacro-energy33/RAW/ENERGY33_CURRENT_RAW_V1.zip.parts.json',sha256='0881b9ec1a2283954a33e915ebee583ecddb5d806333d397f7b55a18b1360fda'),
 'E33_HISTORY':dict(ref='9d0b55807653867ade6559c19c6e2e88c7bcea40',path='integration/nomacro-energy33/RAW/ENERGY33_HISTORY_RAW_V1.zip.parts.json',sha256='0af8ba7c6cfd1e06452e85ffae0d4180b26a30e63e5281f3bfb206f405089664')}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def enc(v):return (json.dumps(v,indent=2)+'\n').encode()
def packed(members,extra):
 mf=dict(**extra,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())});members=dict(members,**{'MANIFEST.json':enc(mf)});buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 return buf.getvalue(),mf
def external(spec):
 index=json.loads(git('cat-file','blob',spec['ref']+':'+spec['path']));assert index['sha256']==spec['sha256'];parts=[]
 for q in index['parts']:
  b=git('cat-file','blob',spec['ref']+':'+q['path']);assert len(b)==q['bytes'] and H(b)==q['sha256'];parts.append(b)
 b=b''.join(parts);assert len(b)==index['bytes'] and H(b)==spec['sha256'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 return z
def retain(audit,local):
 assert not git('status','--porcelain=v1','--untracked-files=all')
 members={};nested={};containers={};contexts={}
 for role,apiname,http,stem,source,run in [('main','SCI_NATIVE_API.json','http','inspection-',SCI,48218157890),('restore','RESTORE_NATIVE_API.json','http-restore','restore-inspection-',CONSUMER,48219511728)]:
  api=json.loads((audit/apiname).read_bytes());assert api['source']==source and api['run']==run and len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs']);members[role+'/API.json']=enc(api);contexts[role]=set()
  for q in api['artifacts']:
   aid=str(q['id']);b=(audit/http/(aid+'.zip')).read_bytes();assert H(b)==q['digest'].split(':')[1] and len(b)==q['size_in_bytes'];container='native-'+role+'/'+aid+'.zip';members[container]=b;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;containers[container]=z
   for n in z.namelist():
    if not n.endswith('/'):nested.setdefault(H(z.read(n)),[]).append((container,n))
   versions=['v1','v2'] if role=='main' else ['v1']
   for version in versions:
    folder=audit/(stem+aid+'-'+version);r=json.loads((folder/'RESULT.json').read_bytes())
    if role=='main':
     assert r['actual_scientific_source']==SCI and r['actual_reader_source']==(READER_V1 if version=='v1' else READER)
     if version=='v2':assert r['fresh_primary_reference_qualifications']==1 and r['exact_step_phase_packet_day_trace_and_full_native_proof_reused_suffixes']==5
    else:assert r['actual_consumer_source']==CONSUMER and r['actual_reader_source']==RESTORE_READER and r['actual_refusals']==13
    contexts[role].add((r['compiler_sha256'],r['optimization']))
    members['read-'+role+'/'+aid+'/'+version+'/RESULT.json']=(folder/'RESULT.json').read_bytes()
    for p in (folder/'independent').glob('*.json'):members['read-'+role+'/'+aid+'/'+version+'/independent/'+p.name]=p.read_bytes()
  assert len(contexts[role])==4
 for p in audit.glob('RESTORE_G0_*'):
  if p.is_file():members['original-tooling-failure/'+p.name]=p.read_bytes()
 for folder,prefix in [('tests/nomacro_energy34','method'),('integration/nomacro-energy34','contract')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[prefix+'/'+p.name]=p.read_bytes()
 for p in ['app/soil_energy34/runtime.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','tests/nomacro_energy34/observer.f90','reference/soil-energy08/oracle.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy30/read_application.py']:
  b=(ROOT/p).read_bytes();assert b.replace(b'\r\n',b'\n')==git('cat-file','blob',SCI+':'+p);members['source/'+p]=b
 current,cm=packed(members,dict(schema='SWAP5_ENERGY34_ACTUAL_OPEN_PHASE_APPLICATION_AND_ZERO_DAY_NATIVE_CUSTODY_V1',main_scientific_source=SCI,main_scientific_run=48218157890,decoder_consumer_source=CONSUMER,decoder_consumer_run=48219511728,original_primary_reader_V1=READER_V1,primary_reader_V2_exact_suffix_reuse=READER,decoder_reader=RESTORE_READER,actual_storage_source=git('rev-parse','HEAD').decode().strip(),original_tooling_failure_source='f2579a5977200886fffb173c8a82aad63c91fe4a',original_tooling_failure_run=48219356657,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0))
 archives={key:external(s) for key,s in EXTERNAL.items()};external_locations={}
 for key,z in archives.items():
  for n in z.namelist():
   if not n.endswith('/'):external_locations.setdefault(H(z.read(n)),[]).append((key,n))
 direct={H(b):(n,b) for n,b in members.items()};inventory={};payload={}
 for label,folder in [('audit',audit)]+[(p.name,p) for p in local]:
  for p in sorted(folder.rglob('*')):
   if not p.is_file():continue
   assert '__pycache__' not in p.parts
   n=label+'/'+p.relative_to(folder).as_posix();b=p.read_bytes();sha=H(b);where=None
   if sha in direct and direct[sha][1]==b:where=dict(kind='current_member',member=direct[sha][0])
   if where is None:
    for container,member in nested.get(sha,[]):
     if containers[container].read(member)==b:where=dict(kind='nested_current_HTTP',container=container,member=member);break
   if where is None:
    for key,member in external_locations.get(sha,[]):
     if archives[key].read(member)==b:where=dict(kind='accepted_external_member',archive=key,member=member);break
   if where is None:
    member='payload/'+sha;payload.setdefault(member,b);assert payload[member]==b;where=dict(kind='payload',member=member)
   inventory[n]=dict(bytes=len(b),sha256=sha,storage=where)
 payload['ORIGINAL_FILE_INVENTORY.json']=enc(inventory)
 history,hm=packed(payload,dict(schema='SWAP5_ENERGY34_ALL_ACTUAL_LOCAL_SUCCESS_REFUSAL_AND_TOOLING_ROLES_EXACT_RECOVERY_V1',actual_storage_source=git('rev-parse','HEAD').decode().strip(),original_paths=len(inventory),negative_and_failure_roles_retained=True,old_identity_changed=False,current_zip_sha256=H(current),accepted_external_archives=EXTERNAL))
 files={};indexes={}
 for kind,b in [('CURRENT',current),('HISTORY',history)]:
  stem=PREFIX+'ENERGY34_'+kind+'_RAW_V1.zip';parts=[]
  for i,offset in enumerate(range(0,len(b),8*1024**2),1):
   p=stem+'.part'+str(i).zfill(3);piece=b[offset:offset+8*1024**2];files[p]=piece;parts.append(dict(path=p,bytes=len(piece),sha256=H(piece)))
  index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',bytes=len(b),sha256=H(b),parts=parts);files[stem+'.parts.json']=enc(index);indexes[kind]=index
 stage=put_files(PARENT,files,'refs/heads/codex/nomacro-energy34-native-staging','Preserve actual open-phase full energy native HTTP and original failure roles once centrally')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',PARENT,'-p',git('rev-parse','HEAD').decode().strip(),'-m','Retain Energy34 actual native original compiler objects full energy rollback and decoder custody').decode().strip();actual={}
 for kind,index in indexes.items():
  b=b''.join(git('cat-file','blob',commit+':'+p['path']) for p in index['parts']);assert H(b)==index['sha256'] and len(b)==index['bytes'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None
  for n,q in (cm if kind=='CURRENT' else hm)['files'].items():v=z.read(n);assert len(v)==q['bytes'] and H(v)==q['sha256']
  actual[kind]=z
 containers={};archives={key:external(s) for key,s in EXTERNAL.items()}
 for n,q in inventory.items():
  s=q['storage']
  if s['kind']=='payload':b=actual['HISTORY'].read(s['member'])
  elif s['kind']=='current_member':b=actual['CURRENT'].read(s['member'])
  elif s['kind']=='accepted_external_member':b=archives[s['archive']].read(s['member'])
  else:
   if s['container'] not in containers:containers[s['container']]=zipfile.ZipFile(io.BytesIO(actual['CURRENT'].read(s['container'])))
   b=containers[s['container']].read(s['member'])
  assert len(b)==q['bytes'] and H(b)==q['sha256'],n
 git('update-ref','refs/heads/codex/nomacro-energy34-data01',commit,'0'*40)
 result=dict(data_commit=commit,indexes=indexes,original_local_paths=len(inventory),original_local_bytes=sum(q['bytes'] for q in inventory.values()),unique_local_bodies=len(payload)-1,recovery_counts=dict(collections.Counter(q['storage']['kind'] for q in inventory.values())),all_actual_Git_bytes_and_original_recoveries_verified=True,old_model_periods_repeated=0)
 (audit/'RAW_CUSTODY_RESULT.json').write_bytes(enc(result));print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--local-build',type=pathlib.Path,required=True,action='append');a=p.parse_args();retain(a.audit,a.local_build)
