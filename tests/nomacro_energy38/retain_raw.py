"""Once-central original E34 native/decoder HTTP and exact local failure history."""
import argparse,collections,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(ROOT))
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='9f4f521a3401c293fa628b4737f5ae4cff9042a5'
CONSUMER='7a3b81cb383d28a2ad0e873c6febaa3fe5a9c82f'
READER_V1='9a1a5ce66c3ef91784a87a01dd2d41b126e6851c'
READER='f338d4fe21a5f1db4a6df9f28ab61ca717f4cee7'
RESTORE_READER='7e0b3571806b2ddaa78ac3f65c33f54d76e3a37c'
PARENT='99ca882e0e677788db7f3ece054789fa600499a4'
PREFIX='integration/nomacro-energy38/RAW/'
EXTERNAL={
 'E37_CURRENT':dict(ref='99ca882e0e677788db7f3ece054789fa600499a4',path='integration/nomacro-energy37/RAW/ENERGY37_CURRENT_RAW_V1.zip.parts.json',sha256='7fd100781903acbf542efed961a0b8c93e8240a0abeab4d61f2d0f3bd486af1b'),
 'E37_HISTORY':dict(ref='99ca882e0e677788db7f3ece054789fa600499a4',path='integration/nomacro-energy37/RAW/ENERGY37_HISTORY_RAW_V1.zip.parts.json',sha256='e29668bfa5ba4ee7e0a1a1dbdf2933a2578843f63e8241048ec5201e7e28c706'),
 'E36_CURRENT':dict(ref='a4e794773eb567c034d9104002d11fa5e3c3eedd',path='integration/nomacro-energy36/RAW/ENERGY36_CURRENT_RAW_V1.zip.parts.json',sha256='04f12db7949a2f44d06e9854109e3bb8c4f71371670241e12829248c78ace144'),
 'E36_HISTORY':dict(ref='a4e794773eb567c034d9104002d11fa5e3c3eedd',path='integration/nomacro-energy36/RAW/ENERGY36_HISTORY_RAW_V1.zip.parts.json',sha256='5506e73da40755ea7c6acb1cc0e4f000d27f836e3578d695c6f6531e09708085'),
 'E35_CURRENT':dict(ref='c2c51bec1d96ca8ea4df6ac0d01d1f4571e7829d',path='integration/nomacro-energy35/RAW/ENERGY35_CURRENT_RAW_V1.zip.parts.json',sha256='dbe9eb3a8cd0674a7430275bfa0a13b239c07abb06e37e164c32e4a18a6b1b72'),
 'E35_HISTORY':dict(ref='c2c51bec1d96ca8ea4df6ac0d01d1f4571e7829d',path='integration/nomacro-energy35/RAW/ENERGY35_HISTORY_RAW_V1.zip.parts.json',sha256='cf669005281d7ab2b93a388d0e3f7a2e7e184a8847d8908012878b2ad6a5b283'),
 'E32_CURRENT':dict(ref='014b0fdc99f22d20bd1f3a9a62a8becd686647ea',path='integration/nomacro-energy32/RAW/ENERGY32_CURRENT_RAW_V1.zip.parts.json',sha256='517ce57dc70db313a7d51a5e5b1de02abd416e3f31da5f6620a27393cf8bffbb'),
 'E32_HISTORY':dict(ref='014b0fdc99f22d20bd1f3a9a62a8becd686647ea',path='integration/nomacro-energy32/RAW/ENERGY32_HISTORY_RAW_V1.zip.parts.json',sha256='913a534f678011068430bf5e6d26990174c793fc55c5cd102087b0d6977269de'),
 'E34_CURRENT':dict(ref='9e75b04eb5dc7dbec03b2077ffe04108169cbbf6',path='integration/nomacro-energy34/RAW/ENERGY34_CURRENT_RAW_V1.zip.parts.json',sha256='fb2445b89230aa24c29ab637b5193ab6620be86dc9e6469361d497b021578c92'),
 'E34_HISTORY':dict(ref='9e75b04eb5dc7dbec03b2077ffe04108169cbbf6',path='integration/nomacro-energy34/RAW/ENERGY34_HISTORY_RAW_V1.zip.parts.json',sha256='f50de3d0edd5f63ee88ece18f2b10060864c4c87c4a3e536fbe4bac312f594b2'),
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
 api=json.loads((audit/'SCI_NATIVE_API.json').read_bytes());assert api['source']==SCI and api['run']==48242636766 and len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs']);members['main/API.json']=enc(api)
 for q in api['artifacts']:
  aid=str(q['id']);b=(audit/'http'/(aid+'.zip')).read_bytes();assert H(b)==q['digest'].split(':')[1] and len(b)==q['size_in_bytes'];container='native-main/'+aid+'.zip';members[container]=b;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;containers[container]=z
  for n in z.namelist():
   if not n.endswith('/'):nested.setdefault(H(z.read(n)),[]).append((container,n))
  folder=audit/('inspection-'+aid+'-v2');r=json.loads((folder/'RESULT.json').read_bytes());assert r['actual_reader_source']==READER and r['original_scientific_source']==SCI
  contexts[aid]=(r['compiler_sha256'],r['optimization']);members['read-main/'+aid+'/RESULT.json']=(folder/'RESULT.json').read_bytes()
  for p in [folder/'FRESH_INDEPENDENT.json']:members['read-main/'+aid+'/independent/'+p.name]=p.read_bytes()
 assert len(set(contexts.values()))==4
 for p in audit.glob('BUILD_PREFLIGHT*.json'):
  if p.is_file():members['original-local-roles/'+p.name]=p.read_bytes()
 for name in ['CONTRACT_PROSPECTIVE.md','PROSPECTIVE_IDENTITY.json','BUILD_PREFLIGHT_REFUSAL_V1.json','INDEPENDENT_READER_REFUSAL_V1.json','HTTP_READER_REPORT_CORRECTION_V1.json']:
  members['original-local-roles/'+name]=(audit/name).read_bytes()
 for folder,prefix in [('tests/nomacro_energy38','method'),('integration/nomacro-energy38','contract')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[prefix+'/'+p.name]=p.read_bytes()
 for p in ['app/soil_energy37/runtime.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','src/process/mod_phase_soil_contact32.f90','tests/nomacro_energy38/test_helpers.f90','reference/soil-energy08/oracle.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy30/read_application.py']:
  b=(ROOT/p).read_bytes();assert b.replace(b'\r\n',b'\n')==git('cat-file','blob',SCI+':'+p);members['source/'+p]=b
 current,cm=packed(members,dict(schema='SWAP5_ENERGY38_ORIGINAL_NATIVE_RESOLVED_PHASE_SOIL_CONTACT_SUBLIMATION_BOTTOM_FULL_ENERGY_V1',main_scientific_source=SCI,main_scientific_run=48242636766,independent_reader=READER,original_main_job_roles_preserved=True,original_local_reader_reporting_refusal_and_source_only_preflight_roles_preserved=True,original_primary_periods_repeated=0,actual_three_TEST_compile_link_commands_and_89_original_application_objects_preserved=True,actual_storage_source=git('rev-parse','HEAD').decode().strip(),whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0))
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
 history,hm=packed(payload,dict(schema='SWAP5_ENERGY38_ALL_ACTUAL_LOCAL_SUCCESS_REFUSAL_AND_TOOLING_ROLES_EXACT_RECOVERY_V1',actual_storage_source=git('rev-parse','HEAD').decode().strip(),original_paths=len(inventory),negative_and_failure_roles_retained=True,old_identity_changed=False,current_zip_sha256=H(current),accepted_external_archives=EXTERNAL))
 files={};indexes={}
 for kind,b in [('CURRENT',current),('HISTORY',history)]:
  stem=PREFIX+'ENERGY38_'+kind+'_RAW_V1.zip';parts=[]
  for i,offset in enumerate(range(0,len(b),8*1024**2),1):
   p=stem+'.part'+str(i).zfill(3);piece=b[offset:offset+8*1024**2];files[p]=piece;parts.append(dict(path=p,bytes=len(piece),sha256=H(piece)))
  index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',bytes=len(b),sha256=H(b),parts=parts);files[stem+'.parts.json']=enc(index);indexes[kind]=index
 stage=put_files(PARENT,files,'refs/heads/codex/nomacro-energy38-native-staging','Preserve actual open-phase full energy native HTTP and original failure roles once centrally')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',PARENT,'-p',git('rev-parse','HEAD').decode().strip(),'-m','Retain Energy38 actual native original compiler objects full energy rollback and decoder custody').decode().strip();actual={}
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
 git('update-ref','refs/heads/codex/nomacro-energy38-data01',commit,'0'*40)
 result=dict(data_commit=commit,indexes=indexes,original_local_paths=len(inventory),original_local_bytes=sum(q['bytes'] for q in inventory.values()),unique_local_bodies=len(payload)-1,recovery_counts=dict(collections.Counter(q['storage']['kind'] for q in inventory.values())),all_actual_Git_bytes_and_original_recoveries_verified=True,old_model_periods_repeated=0)
 (audit/'RAW_CUSTODY_RESULT.json').write_bytes(enc(result));print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--local-build',type=pathlib.Path,required=True,action='append');a=p.parse_args();retain(a.audit,a.local_build)
