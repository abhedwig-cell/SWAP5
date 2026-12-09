"""Once-central original E45 native/independent HTTP and exact original failure/control history."""
import argparse,collections,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(ROOT))
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='bfbc097e450ef717e86bd18707116e056f74c236'
READER='6c5486d5fc6748d98bed5eb5dc0e9892304eb438'
PARENT='4dd0aa783314edd4d6dbd98e40da82c79af10689'
PREFIX='integration/nomacro-energy45/RAW/'
EXTERNAL={'E32_CURRENT': {'ref': '014b0fdc99f22d20bd1f3a9a62a8becd686647ea', 'path': 'integration/nomacro-energy32/RAW/ENERGY32_CURRENT_RAW_V1.zip.parts.json', 'sha256': '517ce57dc70db313a7d51a5e5b1de02abd416e3f31da5f6620a27393cf8bffbb'}, 'E32_HISTORY': {'ref': '014b0fdc99f22d20bd1f3a9a62a8becd686647ea', 'path': 'integration/nomacro-energy32/RAW/ENERGY32_HISTORY_RAW_V1.zip.parts.json', 'sha256': '913a534f678011068430bf5e6d26990174c793fc55c5cd102087b0d6977269de'}, 'E39_CURRENT': {'ref': 'e24154f9aa7dae36df4e961ef21a467e2eeb4d1e', 'path': 'integration/nomacro-energy39/RAW/ENERGY39_CURRENT_RAW_V1.zip.parts.json', 'sha256': 'a39fc3e92987197aee783ce786993d4d429ccabbd330d9a50e57a76ea449393f'}, 'E39_HISTORY': {'ref': 'e24154f9aa7dae36df4e961ef21a467e2eeb4d1e', 'path': 'integration/nomacro-energy39/RAW/ENERGY39_HISTORY_RAW_V1.zip.parts.json', 'sha256': '678d079a831fef5cb6cf1468d098bcb8668ba9caa4914bfd93563874b188fb9c'}}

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
 api=json.loads((audit/'ORIGINAL_NATIVE_API_V1.json').read_bytes());assert api['source']==SCI and api['run']==48296400461 and len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs']);members['main/API.json']=enc(api)
 for q in api['artifacts']:
  aid=str(q['id']);b=(audit/'http'/'main'/(aid+'.zip')).read_bytes();assert H(b)==q['digest'].split(':')[1] and len(b)==q['size_in_bytes'];container='native-main/'+aid+'.zip';members[container]=b;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;containers[container]=z
  for n in z.namelist():
   if not n.endswith('/'):nested.setdefault(H(z.read(n)),[]).append((container,n))
  folder=audit/('inspection-'+aid+'-v1');result=json.loads((folder/'RESULT.json').read_bytes());assert result['actual_reader_source']==READER and result['original_scientific_source']==SCI
  contexts[aid]=(result['compiler_sha256'],result['optimization']);members['read-main/'+aid+'/RESULT.json']=(folder/'RESULT.json').read_bytes()
 assert len(set(contexts.values()))==4
 failure=json.loads((audit/'ORIGINAL_NATIVE_FAILURE_API_V1.json').read_bytes());assert failure['source']=='5f763d58d7f74b566a2f4d1200cf031777f7ffe9' and failure['run']==48296242805 and len(failure['artifacts'])==len(failure['jobs'])==4 and all(j['conclusion']=='failure' for j in failure['jobs']);members['failure/API.json']=enc(failure)
 for q in failure['artifacts']:
  aid=str(q['id']);b=(audit/'http'/'historical-failure'/(aid+'.zip')).read_bytes();assert H(b)==q['digest'].split(':')[1] and len(b)==q['size_in_bytes'];container='native-failure/'+aid+'.zip';members[container]=b;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and not any(n.startswith(('build/','trial/')) for n in z.namelist());containers[container]=z
  for n in z.namelist():
   if not n.endswith('/'):nested.setdefault(H(z.read(n)),[]).append((container,n))
 for folder,prefix in [('tests/nomacro_energy45','method'),('integration/nomacro-energy45','contract')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[prefix+'/'+p.name]=p.read_bytes()
 for p in ['src/process/mod_bare_surface_energy15.f90', 'src/process/mod_bare_atmosphere_soil45.f90', 'src/process/mod_soil_energy08.f90', 'src/process/mod_soil_energy08_packet.f90', 'src/process/mod_linear_mixture_sensible_storage.f90', 'src/solver/mod_reference_linear_solver.f90', 'src/process/mod_atmosphere_phase_soil39.f90', 'tests/nomacro_energy45/driver.f90', 'tests/nomacro_energy45/reference.py', 'reference/soil-energy08/oracle.py', 'tests/nomacro_energy39/reference.py', 'app/soil_energy08/protocol.py']:
  b=(ROOT/p).read_bytes();assert b.replace(b'\r\n',b'\n')==git('cat-file','blob',SCI+':'+p);members['source/'+p]=b
 current,cm=packed(members,dict(schema='SWAP5_ENERGY45_ORIGINAL_NATIVE_WARM_BARE_EXPLICIT_OPTICS_ALL_ACTUAL_PARENT_FULL_EXTERNAL_ENERGY_V1',main_scientific_source=SCI,main_scientific_run=48296400461,independent_reader=READER,original_main_job_roles_preserved=True,original_local_reporting_and_source_only_preflight_roles_preserved=True,original_primary_periods_repeated=0,actual_four_new_compile_link_commands_and_four_E32_retained_products_preserved=True,original_two_invalid_positive_expectations_disclosed=True,original_failure_native_run_preserved_without_qualification=True,actual_storage_source=git('rev-parse','HEAD').decode().strip(),whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0))
 archives={key:external(s) for key,s in EXTERNAL.items()};external_locations={}
 for key,z in archives.items():
  for n in z.namelist():
   if not n.endswith('/'):external_locations.setdefault(H(z.read(n)),[]).append((key,n))
 direct={H(b):(n,b) for n,b in members.items()};inventory={};payload={}
 for label,folder in [('audit',audit)]+[(p.name,p) for p in local]:
  for p in sorted(folder.rglob('*')):
   if not p.is_file() or p.name in ['RETAIN_RAW45.stdout','RETAIN_RAW45.stderr']:continue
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
 history,hm=packed(payload,dict(schema='SWAP5_ENERGY45_ALL_ACTUAL_LOCAL_SUCCESS_REFUSAL_AND_TOOLING_ROLES_EXACT_RECOVERY_V1',actual_storage_source=git('rev-parse','HEAD').decode().strip(),original_paths=len(inventory),negative_and_failure_roles_retained=True,old_identity_changed=False,current_zip_sha256=H(current),accepted_external_archives=EXTERNAL))
 files={};indexes={}
 for kind,b in [('CURRENT',current),('HISTORY',history)]:
  stem=PREFIX+'ENERGY45_'+kind+'_RAW_V1.zip';parts=[]
  for i,offset in enumerate(range(0,len(b),8*1024**2),1):
   p=stem+'.part'+str(i).zfill(3);piece=b[offset:offset+8*1024**2];files[p]=piece;parts.append(dict(path=p,bytes=len(piece),sha256=H(piece)))
  index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',bytes=len(b),sha256=H(b),parts=parts);files[stem+'.parts.json']=enc(index);indexes[kind]=index
 stage=put_files(PARENT,files,'refs/heads/codex/nomacro-energy45-native-staging','Preserve actual open-phase full energy native HTTP and original failure roles once centrally')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',PARENT,'-p',git('rev-parse','HEAD').decode().strip(),'-m','Retain Energy45 actual native original compiler objects full bare energy and independent custody').decode().strip();actual={}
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
 git('update-ref','refs/heads/codex/nomacro-energy45-data01',commit,'0'*40)
 result=dict(data_commit=commit,indexes=indexes,original_local_paths=len(inventory),original_local_bytes=sum(q['bytes'] for q in inventory.values()),unique_local_bodies=len(payload)-1,recovery_counts=dict(collections.Counter(q['storage']['kind'] for q in inventory.values())),all_actual_Git_bytes_and_original_recoveries_verified=True,old_model_periods_repeated=0)
 (audit/'RAW_CUSTODY_RESULT.json').write_bytes(enc(result));print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--local-build',type=pathlib.Path,required=True,action='append');a=p.parse_args();retain(a.audit,a.local_build)
