"""Once-central original E34 native/decoder HTTP and exact local failure history."""
import argparse,collections,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(ROOT))
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='484733dff602e88aa3e39a042c857e7d7af10c80'
READER='e24f13b0f5b393dd5ffb90b63aee8d0e1c992408'
PARENT='df383662c34e8cbcdaa2b68b5bed6387185bb9b6'
PREFIX='integration/nomacro-energy44/RAW/'
EXTERNAL={'E32_CURRENT': {'ref': '014b0fdc99f22d20bd1f3a9a62a8becd686647ea', 'path': 'integration/nomacro-energy32/RAW/ENERGY32_CURRENT_RAW_V1.zip.parts.json', 'sha256': '517ce57dc70db313a7d51a5e5b1de02abd416e3f31da5f6620a27393cf8bffbb'}, 'E32_HISTORY': {'ref': '014b0fdc99f22d20bd1f3a9a62a8becd686647ea', 'path': 'integration/nomacro-energy32/RAW/ENERGY32_HISTORY_RAW_V1.zip.parts.json', 'sha256': '913a534f678011068430bf5e6d26990174c793fc55c5cd102087b0d6977269de'}, 'E40_CURRENT': {'ref': '42b23695b8106662573893a268e2f76d9ecc7923', 'path': 'integration/nomacro-energy40/RAW/ENERGY40_CURRENT_RAW_V1.zip.parts.json', 'sha256': '0a7e098ad4e89a159531585685f53c84983254a45ce2898d6bd6959449f38a00'}, 'E40_HISTORY': {'ref': '42b23695b8106662573893a268e2f76d9ecc7923', 'path': 'integration/nomacro-energy40/RAW/ENERGY40_HISTORY_RAW_V1.zip.parts.json', 'sha256': 'c6cde01996701106f08fdaeed9f4c98ed6267a04b56ade95c99c0276dbb992a3'}, 'E39_CURRENT': {'ref': 'e24154f9aa7dae36df4e961ef21a467e2eeb4d1e', 'path': 'integration/nomacro-energy39/RAW/ENERGY39_CURRENT_RAW_V1.zip.parts.json', 'sha256': 'a39fc3e92987197aee783ce786993d4d429ccabbd330d9a50e57a76ea449393f'}, 'E39_HISTORY': {'ref': 'e24154f9aa7dae36df4e961ef21a467e2eeb4d1e', 'path': 'integration/nomacro-energy39/RAW/ENERGY39_HISTORY_RAW_V1.zip.parts.json', 'sha256': '678d079a831fef5cb6cf1468d098bcb8668ba9caa4914bfd93563874b188fb9c'}, 'E33_CURRENT': {'ref': '9d0b55807653867ade6559c19c6e2e88c7bcea40', 'path': 'integration/nomacro-energy33/RAW/ENERGY33_CURRENT_RAW_V1.zip.parts.json', 'sha256': '0881b9ec1a2283954a33e915ebee583ecddb5d806333d397f7b55a18b1360fda'}, 'E33_HISTORY': {'ref': '9d0b55807653867ade6559c19c6e2e88c7bcea40', 'path': 'integration/nomacro-energy33/RAW/ENERGY33_HISTORY_RAW_V1.zip.parts.json', 'sha256': '0af8ba7c6cfd1e06452e85ffae0d4180b26a30e63e5281f3bfb206f405089664'}, 'E42_CURRENT': {'ref': '296a2e5e2079ced7b829e68b8d7ccd0689bac9d1', 'path': 'integration/nomacro-energy42/RAW/ENERGY42_CURRENT_RAW_V1.zip.parts.json', 'sha256': '864fe72908bfb173880731aeaae8a935137d988e0a57d49786c574ae19862323'}, 'E42_HISTORY': {'ref': '296a2e5e2079ced7b829e68b8d7ccd0689bac9d1', 'path': 'integration/nomacro-energy42/RAW/ENERGY42_HISTORY_RAW_V1.zip.parts.json', 'sha256': '6095696e889017210ddd67a75c7e5a843e9e4f9385bc45a6171cd77f776a527c'}, 'E43_CURRENT': {'ref': '3996f1865117766ff2d76e780257305257b1abbb', 'path': 'integration/nomacro-energy43/RAW/ENERGY43_CURRENT_RAW_V1.zip.parts.json', 'sha256': 'dc8fc9889e6b3ae613bd77400a449649caa892cda15bb73811e3c3bb5a67e7ae'}, 'E43_HISTORY': {'ref': '3996f1865117766ff2d76e780257305257b1abbb', 'path': 'integration/nomacro-energy43/RAW/ENERGY43_HISTORY_RAW_V1.zip.parts.json', 'sha256': 'e1a6048cc4038969878913d7e98263fb1cb2cf7fe1e51abe7f20fa839b4909e2'}}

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
 api=json.loads((audit/'ORIGINAL_NATIVE_API.json').read_bytes());assert api['source']==SCI and api['run']==48282448237 and len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs']);members['main/API.json']=enc(api)
 for q in api['artifacts']:
  aid=str(q['id']);b=(audit/'http'/(aid+'.zip')).read_bytes();assert H(b)==q['digest'].split(':')[1] and len(b)==q['size_in_bytes'];container='native-main/'+aid+'.zip';members[container]=b;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;containers[container]=z
  for n in z.namelist():
   if not n.endswith('/'):nested.setdefault(H(z.read(n)),[]).append((container,n))
  folder=audit/('inspection-'+aid+'-v1');result=json.loads((folder/'RESULT.json').read_bytes());assert result['actual_reader_source']==READER and result['original_scientific_source']==SCI
  contexts[aid]=(result['compiler_sha256'],result['optimization']);members['read-main/'+aid+'/RESULT.json']=(folder/'RESULT.json').read_bytes()
  members['read-main/'+aid+'/independent/FRESH_INDEPENDENT.json']=(folder/'FRESH_INDEPENDENT.json').read_bytes()
 assert len(set(contexts.values()))==4
 for name in ['CONTRACT_PROSPECTIVE.md','DRAFT_STATIC_PREFLIGHT.json','READER_MAXIMUM_SCOPE_V1.json','RAW_RETAINER_SOURCE_PREFLIGHT_REFUSAL_V1.json']:
  members['original-local-roles/'+name]=(audit/name).read_bytes()
 for folder,prefix in [('tests/nomacro_energy44','method'),('integration/nomacro-energy44','contract')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[prefix+'/'+p.name]=p.read_bytes()
 for p in ['app/soil_energy43/runtime.f90','src/process/mod_open_atmosphere_phase_soil42.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','src/process/mod_atmosphere_phase_soil39.f90','tests/nomacro_energy43/observer.f90','tests/nomacro_energy44/driver.f90','tests/nomacro_energy44/test_helpers.f90','reference/soil-energy08/oracle.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy39/reference.py']:
  b=(ROOT/p).read_bytes();assert b.replace(b'\r\n',b'\n')==git('cat-file','blob',SCI+':'+p);members['source/'+p]=b
 current,cm=packed(members,dict(schema='SWAP5_ENERGY44_ORIGINAL_NATIVE_NONZERO_VAPOR_PENDING_MASS_ENERGY_COMPLETE_CACHE_ROLLBACK_V1',main_scientific_source=SCI,main_scientific_run=48282448237,independent_reader=READER,original_main_job_roles_preserved=True,original_local_reporting_and_source_only_preflight_roles_preserved=True,original_primary_periods_repeated=0,actual_three_TEST_compile_link_commands_and_91_retained_products_preserved=True,actual_storage_source=git('rev-parse','HEAD').decode().strip(),whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0))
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
 history,hm=packed(payload,dict(schema='SWAP5_ENERGY44_ALL_ACTUAL_LOCAL_SUCCESS_REFUSAL_AND_TOOLING_ROLES_EXACT_RECOVERY_V1',actual_storage_source=git('rev-parse','HEAD').decode().strip(),original_paths=len(inventory),negative_and_failure_roles_retained=True,old_identity_changed=False,current_zip_sha256=H(current),accepted_external_archives=EXTERNAL))
 files={};indexes={}
 for kind,b in [('CURRENT',current),('HISTORY',history)]:
  stem=PREFIX+'ENERGY44_'+kind+'_RAW_V1.zip';parts=[]
  for i,offset in enumerate(range(0,len(b),8*1024**2),1):
   p=stem+'.part'+str(i).zfill(3);piece=b[offset:offset+8*1024**2];files[p]=piece;parts.append(dict(path=p,bytes=len(piece),sha256=H(piece)))
  index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',bytes=len(b),sha256=H(b),parts=parts);files[stem+'.parts.json']=enc(index);indexes[kind]=index
 stage=put_files(PARENT,files,'refs/heads/codex/nomacro-energy44-native-staging','Preserve actual open-phase full energy native HTTP and original failure roles once centrally')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',PARENT,'-p',git('rev-parse','HEAD').decode().strip(),'-m','Retain Energy44 actual native original compiler objects full energy rollback and decoder custody').decode().strip();actual={}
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
 git('update-ref','refs/heads/codex/nomacro-energy44-data01',commit,'0'*40)
 result=dict(data_commit=commit,indexes=indexes,original_local_paths=len(inventory),original_local_bytes=sum(q['bytes'] for q in inventory.values()),unique_local_bodies=len(payload)-1,recovery_counts=dict(collections.Counter(q['storage']['kind'] for q in inventory.values())),all_actual_Git_bytes_and_original_recoveries_verified=True,old_model_periods_repeated=0)
 (audit/'RAW_CUSTODY_RESULT.json').write_bytes(enc(result));print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--local-build',type=pathlib.Path,required=True,action='append');a=p.parse_args();retain(a.audit,a.local_build)
