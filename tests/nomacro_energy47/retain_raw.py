"""Stream once-central Energy47 original proof; verify actual Git recoveries."""
import argparse,collections,hashlib,io,json,pathlib,subprocess,sys,time,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy13.retain_raw import put_files
from tests.nomacro_energy45.retain_raw import external
from tests.nomacro_energy47.source import check
SCI='b0723e759cd7ce0b08be4061aa015a1caace2ab3';READER='fd1deb0f9c8a97f6a398607c6dfa2745b85bc2f5';RUN=48339394624;PARENT='8b5b47a43e295f2da100ad7eca6fcc3d0de2f700';PREFIX='integration/nomacro-energy47/RAW/'
EXTERNAL={k:dict(ref=r,path=f'integration/nomacro-energy{n}/RAW/ENERGY{n}_HISTORY_RAW_V1.zip.parts.json',sha256=s) for k,n,r,s in [('E43_HISTORY',43,'3996f1865117766ff2d76e780257305257b1abbb','e1a6048cc4038969878913d7e98263fb1cb2cf7fe1e51abe7f20fa839b4909e2'),('E45_HISTORY',45,'9dd0cd23cf90d73781babdc4c97607f5c39ec5d4','3140710a352819ce0a2d7b3618e789ece6def665fb30cc0943281223c3b6f33e'),('E46_HISTORY',46,'eb9567d4239ab544c697599d85f87dfe25511716','bedd9ab0fd65696a5db2114a251a058dcfe1c7b251fb9955f50ed17f4617c6dc')]}
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode();CHUNK=8*1024**2

def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def digest(source):
 h=hashlib.sha256();size=0
 for b in iter(lambda:source.read(CHUNK),b''):h.update(b);size+=len(b)
 return dict(bytes=size,sha256=h.hexdigest())
def filepin(path):
 with path.open('rb') as f:return digest(f)
def memberpin(z,n):
 with z.open(n) as f:return digest(f)
def pack(path,sources,extra):
 mf=dict(**extra,files={})
 with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as z:
  for name,source in sorted(sources.items()):
   info=zipfile.ZipInfo(name);info.compress_type=zipfile.ZIP_STORED if name.startswith('native-main/') and name.endswith('.zip') else zipfile.ZIP_DEFLATED;info._compresslevel=9
   h=hashlib.sha256();count=0
   with (io.BytesIO(source) if isinstance(source,bytes) else source.open('rb')) as f,z.open(info,'w',force_zip64=True) as out:
    for b in iter(lambda:f.read(CHUNK),b''):out.write(b);h.update(b);count+=len(b)
   mf['files'][name]=dict(bytes=count,sha256=h.hexdigest())
  z.writestr('MANIFEST.json',ENC(mf))
 return mf

def commit_capsule(parent,path,kind,actor):
 stem=PREFIX+'ENERGY47_'+kind+'_RAW_V1.zip';parts=[];files={}
 with path.open('rb') as f:
  for i,b in enumerate(iter(lambda:f.read(CHUNK),b''),1):
   name=stem+'.part'+str(i).zfill(3);files[name]=b;parts.append(dict(path=name,bytes=len(b),sha256=H(b)))
 index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',**filepin(path),parts=parts);files[stem+'.parts.json']=ENC(index)
 stage=put_files(parent,files,'refs/heads/codex/nomacro-energy47-'+kind.lower()+'-staging','Retain Energy47 exact original '+kind+' scientific roles and source identity')
 parents=list(dict.fromkeys([parent,SCI,READER,actor,*[s['ref'] for s in EXTERNAL.values()]]));args=['commit-tree',git('rev-parse',stage+'^{tree}').decode().strip()]
 for ref in parents:args+=['-p',ref]
 commit=git(*args,'-m','Preserve actual Energy47 '+kind+' source compiler evidence roles without scientific promotion').decode().strip()
 # Each source part is read from the new actual Git tree before constructing
 # a recovery ZIP; never substitute the pre-commit local capsule here.
 actual=path.with_name('ACTUAL_GIT_'+kind+'.zip');h=hashlib.sha256();count=0
 with actual.open('xb') as out:
  for q in parts:
   b=git('cat-file','blob',commit+':'+q['path']);assert len(b)==q['bytes'] and H(b)==q['sha256'];out.write(b);h.update(b);count+=len(b)
 assert count==index['bytes'] and h.hexdigest()==index['sha256'];return commit,index,actual

def retain(audit,roots_file,packdir):
 scope=check();actor=scope['actual_source'];start=time.monotonic();packdir.mkdir(exist_ok=False);progress=packdir/'PROGRESS.json'
 def note(stage,**extra):
  value=dict(stage=stage,elapsed_seconds=time.monotonic()-start,**extra);progress.write_bytes(ENC(value));print(value,flush=True)
 roots=[pathlib.Path(q['path']).resolve() for q in json.loads(roots_file.read_bytes())];assert audit.resolve() in roots and len(roots)==len(set(roots)) and all(not packdir.resolve().is_relative_to(q) for q in roots)
 api=json.loads((audit/'main/API.json').read_bytes());assert api['source']==SCI and api['run']==RUN and len(api['jobs'])==len(api['artifacts'])==4 and all(q['conclusion']=='success' for q in api['jobs']);readroots={16303657026:audit/'read-main-v1/16303657026'};readroots.update({q['artifact']['id']:pathlib.Path(q['output']) for q in json.loads((audit/'NATIVE_HTTP_READ_ALLOCATIONS_V1.json').read_bytes())});sources={'main/API.json':audit/'main/API.json'};nested={};containers={};contexts=set()
 for q in api['artifacts']:
  aid=q['id'];p=audit/f'native-main/{aid}.zip';assert filepin(p)==dict(bytes=q['size_in_bytes'],sha256=q['digest'][7:]);container=f'native-main/{aid}.zip';sources[container]=p;z=zipfile.ZipFile(p);containers[container]=z;root=readroots[aid];result=json.loads((root/'RESULT.json').read_bytes());assert result['actual_reader_source']==READER and result['original_scientific_source']==SCI and result['original_HTTP_sha256']==q['digest'][7:];contexts.add((result['compiler_sha256'],result['optimization']))
  inventory=json.loads((root/'ORIGINAL_HTTP_MEMBER_INVENTORY.json').read_bytes());assert set(inventory)=={x.filename for x in z.infolist() if not x.is_dir()}
  for n,pin in inventory.items():
   info=z.getinfo(n);assert info.file_size==pin['bytes'] and info.CRC==pin['original_CRC32'];nested.setdefault(pin['sha256'],[]).append(dict(kind='nested_current_HTTP',container=container,member=n,bytes=pin['bytes']))
  for p in root.rglob('*.json'):
   if 'native' in p.relative_to(root).parts:continue
   sources[f'read-main/{aid}/'+p.relative_to(root).as_posix()]=p
 assert len(contexts)==4
 for directory,prefix in [('tests/nomacro_energy47','method'),('integration/nomacro-energy47','contract'),('app/soil_energy47','source/app/soil_energy47')]:
  for p in (ROOT/directory).iterdir():
   if p.is_file():sources[prefix+'/'+p.name]=p
 for name in ['src/process/mod_bare_atmosphere_soil45.f90','src/process/mod_bare_surface_energy15.f90','src/process/mod_soil_energy08.f90','src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_atmosphere_phase_soil39.f90','app/soil_energy08/packet.f90','app/soil_energy08/protocol.py','tests/nomacro_energy46/reference.py','tests/nomacro_energy45/reference.py','tests/nomacro_energy39/reference.py','reference/soil-energy08/oracle.py']:
  p=ROOT/name;assert p.read_bytes().replace(b'\r\n',b'\n')==git('cat-file','blob',SCI+':'+name);sources['source/'+name]=p
 note('PACK_CURRENT_ORIGINAL_HTTP_AND_INDEPENDENT_PROOF',original_native_contexts=4)
 current=packdir/'ENERGY47_CURRENT_RAW_V1.zip';cm=pack(current,sources,dict(schema='SWAP5_ENERGY47_ACTUAL_WATER_WARM_BARE_FULL_ENERGY_ORIGINAL_NATIVE_HTTP_V1',scientific_source=SCI,scientific_run=RUN,independent_reader=READER,actual_storage_source=actor,bounded_warm_bare_only=True,actual_native_contexts=4,compile_link_invocations_per_context=15,original_failure_roles_not_promoted=True,old_original_periods_executed=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0));direct={q['sha256']:dict(kind='current_member',member=n,bytes=q['bytes']) for n,q in cm['files'].items()}
 archives={k:external(s) for k,s in EXTERNAL.items()};ext={}
 for key,z in archives.items():
  for n,q in json.loads(z.read('MANIFEST.json'))['files'].items():ext.setdefault(q['sha256'],dict(kind='accepted_external_member',archive=key,member=n,bytes=q['bytes']))
 inventory={};payload={};rootmap={};count=0
 for index,root in enumerate(roots):
  label='audit' if root==audit.resolve() else root.name;assert label not in rootmap;rootmap[label]=str(root)
  for p in sorted(root.rglob('*')):
   if not p.is_file() or p.name in ['RETAIN_RAW47.stdout','RETAIN_RAW47.stderr','RAW_CUSTODY_RESULT.json']:continue
   assert '__pycache__' not in p.parts and not p.is_symlink();key=label+'/'+p.relative_to(root).as_posix();pin=filepin(p);sha=pin['sha256'];where=direct.get(sha)
   if where is None:where=next((q for q in nested.get(sha,[]) if q['bytes']==pin['bytes']),None)
   if where is None:where=ext.get(sha)
   if where is None:
    member='payload/'+sha;payload.setdefault(member,p);where=dict(kind='payload',member=member,bytes=pin['bytes'])
   assert where['bytes']==pin['bytes'];inventory[key]=dict(**pin,storage=where);count+=1
   if count%250==0:note('HASH_ORIGINAL_LOCAL_ROLES',files=count,logical_bytes=sum(q['bytes'] for q in inventory.values()),unique_payloads=len(payload))
 payload['ORIGINAL_FILE_INVENTORY.json']=ENC(inventory);payload['ORIGINAL_ROOTS.json']=ENC(rootmap);history=packdir/'ENERGY47_HISTORY_RAW_V1.zip';note('PACK_HISTORY_UNIQUE_LOCAL_AND_FAILURE_BYTES',original_paths=len(inventory),unique_payload_members=len(payload)-2)
 hm=pack(history,payload,dict(schema='SWAP5_ENERGY47_ALL_ORIGINAL_LOCAL_FAILURE_AND_INPUT_ROLES_EXACT_RECOVERY_V1',actual_storage_source=actor,current_zip_sha256=filepin(current)['sha256'],accepted_external_archives=EXTERNAL,original_paths=len(inventory),negative_compile_energy_origin_calendar_and_source_roles_unchanged=True,old_identity_changed=False))
 note('COMMIT_AND_READ_REAL_GIT_CURRENT',bytes=filepin(current)['bytes']);ccommit,cindex,actual_current=commit_capsule(PARENT,current,'CURRENT',actor);note('COMMIT_AND_READ_REAL_GIT_HISTORY',bytes=filepin(history)['bytes']);hcommit,hindex,actual_history=commit_capsule(ccommit,history,'HISTORY',actor)
 actual={'CURRENT':zipfile.ZipFile(actual_current),'HISTORY':zipfile.ZipFile(actual_history)}
 verified={}
 for kind,mf in [('CURRENT',cm),('HISTORY',hm)]:
  for n,pin in mf['files'].items():
   value=memberpin(actual[kind],n);assert value==pin,(kind,n);verified[kind,n]=value
 # Recover every distinct logical body from the actual newly read Git ZIPs
 # (and accepted immutable old archives). Each source is streamed through SHA.
 unique={}
 for n,pin in inventory.items():unique.setdefault((pin['sha256'],pin['bytes']),pin['storage'])
 grouped=collections.defaultdict(list)
 for pin,where in unique.items():grouped[where['kind']].append((pin,where))
 for (sha,size),where in grouped['current_member']:assert verified['CURRENT',where['member']]==dict(bytes=size,sha256=sha)
 for (sha,size),where in grouped['payload']:assert verified['HISTORY',where['member']]==dict(bytes=size,sha256=sha)
 for (sha,size),where in grouped['accepted_external_member']:assert memberpin(archives[where['archive']],where['member'])==dict(bytes=size,sha256=sha)
 by_container=collections.defaultdict(list)
 for pin,where in grouped['nested_current_HTTP']:by_container[where['container']].append((pin,where))
 for container in containers:
  items=by_container.get(container,[])
  aid=pathlib.PurePosixPath(container).stem;local=packdir/('ACTUAL_GIT_HTTP_'+aid+'.zip');h=hashlib.sha256();size=0
  with actual['CURRENT'].open(container) as f,local.open('xb') as out:
   for b in iter(lambda:f.read(CHUNK),b''):out.write(b);h.update(b);size+=len(b)
  assert dict(bytes=size,sha256=h.hexdigest())==cm['files'][container]
  with zipfile.ZipFile(local) as z:
   # Every original HTTP member was covered by its original extraction index;
   # recover all of them from actual Git, including files absent locally.
   expected=json.loads((readroots[int(aid)]/'ORIGINAL_HTTP_MEMBER_INVENTORY.json').read_bytes())
   for n,pin in expected.items():assert memberpin(z,n)=={k:pin[k] for k in ['bytes','sha256']},(container,n)
   for (sha,size),where in items:assert expected[where['member']]['sha256']==sha and expected[where['member']]['bytes']==size
  note('ACTUAL_GIT_ORIGINAL_HTTP_MEMBERS_VERIFIED',artifact_id=aid,members=len(expected))
 assert all(pin['storage']['kind'] in grouped for pin in inventory.values());git('update-ref','refs/heads/codex/nomacro-energy47-data01',hcommit,'0'*40)
 result=dict(data_commit=hcommit,current_data_commit=ccommit,indexes=dict(CURRENT=cindex,HISTORY=hindex),original_local_paths=len(inventory),original_local_bytes=sum(q['bytes'] for q in inventory.values()),unique_original_bodies=len(unique),recovery_counts=dict(collections.Counter(q['storage']['kind'] for q in inventory.values())),all_actual_Git_zip_parts_CRC_member_hashes_and_original_recoveries_verified=True,actual_storage_source=actor,scientific_source=SCI,actual_reader_source=READER,elapsed_seconds=time.monotonic()-start,old_original_periods_executed=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0);(audit/'RAW_CUSTODY_RESULT.json').write_bytes(ENC(result));(packdir/'CUSTODY_RESULT.json').write_bytes(ENC(result));print(json.dumps(result),flush=True);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--roots',type=pathlib.Path,required=True);p.add_argument('--pack',type=pathlib.Path,required=True);a=p.parse_args();retain(a.audit.resolve(),a.roots.resolve(),a.pack.resolve())
