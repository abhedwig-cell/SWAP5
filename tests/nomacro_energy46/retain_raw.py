"""Preserve actual thermal46 HTTP and local roles once; prove every recovery."""
import argparse,collections,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy13.retain_raw import put_files
from tests.nomacro_energy45.retain_raw import packed,external
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='070057a109ee79c2a8a98cc34e103db7f87c802b';READER='9d131287c49913e0a4be1b05cdc3c83d57fd1754';PARENT='e037993cd8934d7bd15763a3ff15c79869873865';PREFIX='integration/nomacro-energy46/RAW/'
EXTERNAL={k:dict(ref='9dd0cd23cf90d73781babdc4c97607f5c39ec5d4',path='integration/nomacro-energy45/RAW/ENERGY45_'+k+'_RAW_V1.zip.parts.json',sha256=s) for k,s in [('CURRENT','9aa63f66eeb43a9564937f04db2d5ceaeee5264ab66845de6bfbbbc5d9f6f1e9'),('HISTORY','3140710a352819ce0a2d7b3618e789ece6def665fb30cc0943281223c3b6f33e')]}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def enc(v):return (json.dumps(v,indent=2)+'\n').encode()
def retain(audit,local):
 assert not git('status','--porcelain=v1','--untracked-files=all');members={};nested={};containers={};contexts={}
 api=json.loads((audit/'main/API.json').read_bytes());assert api['source']==SCI and api['run']==48311861293 and len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs']);members['main/API.json']=enc(api)
 for q in api['artifacts']:
  aid=str(q['id']);b=(audit/'native-main'/(aid+'.zip')).read_bytes();assert H(b)==q['digest'].split(':')[1] and len(b)==q['size_in_bytes'];container='native-main/'+aid+'.zip';members[container]=b;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;containers[container]=z
  for n in z.namelist():
   if not n.endswith('/'):nested.setdefault(H(z.read(n)),[]).append((container,n))
  folder=audit/'read-main-v2'/aid;result=json.loads((folder/'RESULT.json').read_bytes());assert result['actual_reader_source']==READER and result['original_scientific_source']==SCI and result['original_HTTP_sha256']==H(b);contexts[aid]=(result['compiler_sha256'],result['optimization']);members['read-main/'+aid+'/RESULT.json']=(folder/'RESULT.json').read_bytes()
 assert len(set(contexts.values()))==4
 for folder,prefix in [('tests/nomacro_energy46','method'),('integration/nomacro-energy46','contract')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[prefix+'/'+p.name]=p.read_bytes()
 units=['src/process/mod_bare_surface_energy15.f90','src/process/mod_bare_atmosphere_soil45.f90','src/process/mod_soil_energy08.f90','app/soil_energy08/packet.f90','src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_atmosphere_phase_soil39.f90','tests/nomacro_energy46/driver.f90','tests/nomacro_energy46/reference.py','tests/nomacro_energy45/reference.py','tests/nomacro_energy39/reference.py','reference/soil-energy08/oracle.py','app/soil_energy08/protocol.py']
 for p in units:
  b=(ROOT/p).read_bytes();assert b.replace(b'\r\n',b'\n')==git('cat-file','blob',SCI+':'+p);members['source/'+p]=b
 current,cm=packed(members,dict(schema='SWAP5_ENERGY46_ORIGINAL_NATIVE_FROZEN_WATER34_TRUE_FULL_ENERGY_V1',main_scientific_source=SCI,main_scientific_run=48311861293,independent_reader=READER,original_main_job_roles_preserved=True,original_E16_water_inputs_unchanged=True,original_contract_checkout_identity_reader_refusal_retained=True,actual_storage_source=git('rev-parse','HEAD').decode().strip(),old_original_periods_executed=0,new_compile_link_invocations_per_context=2,retained_numeric_products=6,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0))
 archives={key:external(s) for key,s in EXTERNAL.items()};external_locations={}
 for key,z in archives.items():
  for n in z.namelist():
   if not n.endswith('/'):external_locations.setdefault(H(z.read(n)),[]).append((key,n))
 direct={H(b):(n,b) for n,b in members.items()};inventory={};payload={}
 for label,folder in [('audit',audit)]+[(p.name,p) for p in local]:
  for p in sorted(folder.rglob('*')):
   if not p.is_file() or p.name in ['RETAIN_RAW46.stdout','RETAIN_RAW46.stderr']:continue
   assert '__pycache__' not in p.parts;n=label+'/'+p.relative_to(folder).as_posix();b=p.read_bytes();sha=H(b);where=None
   if sha in direct and direct[sha][1]==b:where=dict(kind='current_member',member=direct[sha][0])
   if where is None:
    for container,member in nested.get(sha,[]):
     if containers[container].read(member)==b:where=dict(kind='nested_current_HTTP',container=container,member=member);break
   if where is None:
    for key,member in external_locations.get(sha,[]):
     if archives[key].read(member)==b:where=dict(kind='accepted_external_member',archive=key,member=member);break
   if where is None:member='payload/'+sha;payload.setdefault(member,b);assert payload[member]==b;where=dict(kind='payload',member=member)
   inventory[n]=dict(bytes=len(b),sha256=sha,storage=where)
 payload['ORIGINAL_FILE_INVENTORY.json']=enc(inventory)
 history,hm=packed(payload,dict(schema='SWAP5_ENERGY46_ALL_ACTUAL_LOCAL_ROLES_EXACT_RECOVERY_V1',actual_storage_source=git('rev-parse','HEAD').decode().strip(),original_paths=len(inventory),negative_and_reader_failure_roles_retained=True,old_identity_changed=False,current_zip_sha256=H(current),accepted_external_archives=EXTERNAL))
 files={};indexes={}
 for kind,b in [('CURRENT',current),('HISTORY',history)]:
  stem=PREFIX+'ENERGY46_'+kind+'_RAW_V1.zip';parts=[]
  for i,offset in enumerate(range(0,len(b),8*1024**2),1):
   p=stem+'.part'+str(i).zfill(3);piece=b[offset:offset+8*1024**2];files[p]=piece;parts.append(dict(path=p,bytes=len(piece),sha256=H(piece)))
  index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',bytes=len(b),sha256=H(b),parts=parts);files[stem+'.parts.json']=enc(index);indexes[kind]=index
 stage=put_files(PARENT,files,'refs/heads/codex/nomacro-energy46-native-staging','Preserve actual thermal46 native and all original local roles once centrally')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',PARENT,'-p','3855c56fd53bc804511a314b3e849be69b36f145','-p',git('rev-parse','HEAD').decode().strip(),'-m','Retain Energy46 actual source native compiler products full energy and original water identities').decode().strip();actual={}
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
 git('update-ref','refs/heads/codex/nomacro-energy46-data01',commit,'0'*40);result=dict(data_commit=commit,indexes=indexes,original_local_paths=len(inventory),original_local_bytes=sum(q['bytes'] for q in inventory.values()),unique_local_bodies=len(payload)-1,recovery_counts=dict(collections.Counter(q['storage']['kind'] for q in inventory.values())),all_actual_Git_bytes_and_original_recoveries_verified=True,old_original_periods_executed=0);(audit/'RAW_CUSTODY_RESULT.json').write_bytes(enc(result));print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--local-build',type=pathlib.Path,required=True,action='append');a=p.parse_args();retain(a.audit,a.local_build)
