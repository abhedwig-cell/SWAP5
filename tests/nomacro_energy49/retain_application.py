"""Stream original local actual-water evidence once; retain accepted byte references."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,time,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49.source import check,git
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode();CHUNK=8*1024**2
OLD='de2bff043e9c79d2c7f8a5c6cfd61cfc013e44af';OLDPATH='integration/nomacro-energy49/RAW/ENERGY49_OWNED_LOCAL_RAW_V1.zip';COMP='a65613919a727a18f2cee17b8d5d5722ec18ff6a';COMPPATH='integration/nomacro-energy49/RAW/ENERGY49_COMPONENT_LOCAL_RAW_V1.zip';NATIVE='53e0f6b2f871a3cdbf2961ebefab2ea743e64009'
def digest(stream):
 h=hashlib.sha256();n=0
 for b in iter(lambda:stream.read(CHUNK),b''):h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
def filepin(p):
 with p.open('rb')as f:return digest(f)
def retain(work,audit,pack):
 scope=check();pack.mkdir(exist_ok=False);start=time.monotonic()
 def note(stage,**extra):
  r=dict(stage=stage,elapsed_seconds=time.monotonic()-start,**extra);(pack/'PROGRESS.json').write_bytes(ENC(r));print(r,flush=True)
 oldbody=git('cat-file','blob',OLD+':'+OLDPATH);assert H(oldbody)=='05698a8ac2858751a1917cbbe7e53d10b594da9b85b896fc22cac445df4556d7';old=zipfile.ZipFile(io.BytesIO(oldbody));assert old.testzip()is None
 cb=git('cat-file','blob',COMP+':'+COMPPATH);assert H(cb)=='27e71ab095eaba1c9801a52644ada1d2432c04f5273790661cb255a7223957d6';comp=zipfile.ZipFile(io.BytesIO(cb));assert comp.testzip()is None
 archives={(OLD,OLDPATH):old,(COMP,COMPPATH):comp};external={};oldpaths=json.loads(old.read('ORIGINAL_PATHS.json'))
 for key,pin in oldpaths.items():
  s=pin['storage']
  if s['kind']=='payload':loc=dict(data=OLD,path=OLDPATH,member=s['member'])
  else:assert s['kind']=='accepted_original_component';loc=dict(data=s['data'],path=s['path'],member=s['member'])
  z=archives[loc['data'],loc['path']]
  with z.open(loc['member'])as f:assert digest(f)==dict(bytes=pin['bytes'],sha256=pin['sha256'])
  external.setdefault((pin['bytes'],pin['sha256']),dict(kind='accepted_original_zip_member',**loc))
 index=json.loads(git('cat-file','blob',NATIVE+':integration/nomacro-energy49/RETAINED/NATIVE_PRODUCTS_V1.json'))
 for view in index['product_views']:
  b=git('cat-file','blob',NATIVE+':'+view['path']);assert H(b)==view['sha256'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip()is None;archives[NATIVE,view['path']]=z;manifest=json.loads(z.read('PRODUCT_VIEW.json'))
  for member,pin in manifest['files'].items():
   body=z.read(member);assert len(body)==pin['bytes']and H(body)==pin['sha256'];external.setdefault((len(body),H(body)),dict(kind='accepted_original_zip_member',data=NATIVE,path=view['path'],member=member))
 specs=[(f'energy49-original-water-internal-liquid-O0-v{i}','PRECOMPILE_SOURCE_OR_INTERFACE_REFUSAL_NO_MODEL'if i<3 else'NEW_OBSERVER_COMPILE_REFUSAL_NO_MODEL'if i==3 else'CURRENT_AFFECTED_ORIGINAL_WATER_RUNTIME_AND_101_OBJECT_CLOSURE')for i in [1,2,3,4]]+[(audit.name,'ORIGINAL_ACTUAL_INTERNAL_PHASE_WATER_FULL_ENERGY_COLD_REFUSAL_AND_INDEPENDENT_PROOF')]
 roots={};paths={};payload={};sources={}
 for name,role in specs:
  folder=work/name;assert folder.is_dir()and folder.resolve().is_relative_to(work.resolve())and not pack.resolve().is_relative_to(folder.resolve());roots[name]=dict(original_root=str(folder),role=role)
  for p in folder.rglob('*'):
   if not p.is_file():continue
   assert not p.is_symlink()and'__pycache__'not in p.parts;pin=filepin(p);identity=pin['bytes'],pin['sha256'];storage=external.get(identity)
   if storage is None:payload.setdefault(pin['sha256'],p);storage=dict(kind='payload',member='payload/'+pin['sha256'])
   paths[name+'/'+p.relative_to(folder).as_posix()]=dict(**pin,original_role=role,storage=storage)
  bmfile=folder/'build/BUILD.json'
  if bmfile.exists():
   bm=json.loads(bmfile.read_bytes());actor=bm['actual_source'];sources['actual-commit/'+actor+'.commit']=git('cat-file','commit',actor)
   for unit,pin in bm.get('sources',{}).items():
    b=git('cat-file','blob',actor+':'+unit)
    if H(b)!=pin:b=b.replace(b'\n',b'\r\n')
    assert H(b)==pin;sources['compiler-source/'+actor+'/'+unit]=b
 note('ORIGINAL_PATHS_HASHED_AND_ACCEPTED_PREDECESSOR_MEMBERS_VERIFIED',original_paths=len(paths),new_distinct_bodies=len(payload),logical_bytes=sum(p['bytes']for p in paths.values()))
 for folder in ['tests/nomacro_energy49','app/soil_energy49','integration/nomacro-energy49']:
  for p in (ROOT/folder).glob('*'):
   if p.is_file():sources['method-and-contract/'+p.relative_to(ROOT).as_posix()]=p.read_bytes()
 hot=json.loads((audit/'APPLICATION_INDEPENDENT_O0_V1.json').read_bytes());cold=json.loads((audit/'APPLICATION_COLD_INDEPENDENT_O0_V1.json').read_bytes());join=json.loads((audit/'APPLICATION_FULL_COLD_REFUSAL_O0_V1.json').read_bytes());assert hot['thermal_steps']==839 and cold['thermal_steps']==326 and join['cold_parent_physical_records_exact']==16510
 for actor,units in [(hot['actual_execution_source'],['tests/nomacro_energy49/application.py']),(hot['actual_reader_source'],['tests/nomacro_energy49/read_application.py','tests/nomacro_energy49/native_words.py','tests/nomacro_energy49/read_bare_parents.py']),(join['actual_reader_source'],['tests/nomacro_energy49/qualify_application.py'])]:
  sources['actual-commit/'+actor+'.commit']=git('cat-file','commit',actor)
  for unit in units:sources['executed-source/'+actor+'/'+unit]=git('cat-file','blob',actor+':'+unit)
 sources['ORIGINAL_PATHS.json']=ENC(paths);sources['ORIGINAL_ROOTS.json']=ENC(roots);allmembers={**sources,**{'payload/'+sha:p for sha,p in payload.items()}};zip_path=pack/'ENERGY49_APPLICATION_LOCAL_RAW_V1.zip';mf=dict(schema='SWAP5_ENERGY49_ORIGINAL_LOCAL_INTERNAL_LIQUID_SOIL_APPLICATION_RAW_V1',actual_storage_source=scope['actual_source'],actual_application_build=hot['actual_build_source'],actual_application_execution=hot['actual_execution_source'],actual_hot_independent_reader=hot['actual_reader_source'],actual_cold_independent_reader=cold['actual_reader_source'],actual_full_cold_byte_reader=join['actual_reader_source'],original_paths=len(paths),original_bytes=sum(p['bytes']for p in paths.values()),new_distinct_bodies=len(payload),original_failure_and_negative_roles_unchanged=True,local_O0_actual_water_only=True,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',files={})
 with zipfile.ZipFile(zip_path,'x',zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True)as z:
  for name,p in sorted(allmembers.items()):
   if isinstance(p,bytes):z.writestr(name,p);mf['files'][name]=dict(bytes=len(p),sha256=H(p))
   else:z.write(p,name);mf['files'][name]=filepin(p)
  z.writestr('MANIFEST.json',ENC(mf))
 note('STREAMED_COMPLETE_ORIGINAL_RAW_ZIP',**filepin(zip_path));stem='integration/nomacro-energy49/RAW/ENERGY49_APPLICATION_LOCAL_RAW_V1.zip';members={};parts=[]
 with zip_path.open('rb')as f:
  for i,b in enumerate(iter(lambda:f.read(CHUNK),b''),1):
   path=stem+'.part'+str(i).zfill(3);members[path]=b;parts.append(dict(path=path,bytes=len(b),sha256=H(b)))
 index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',**filepin(zip_path),parts=parts);members[stem+'.parts.json']=ENC(index);ref='refs/heads/codex/nomacro-energy49-application-local-data';first=put_files(scope['actual_source'],members,ref,'Preserve original actual-water internal energy cold refusal and true local failure evidence');tree=git('rev-parse',first+'^{tree}').decode().strip();data=git('commit-tree',tree,'-p',scope['actual_source'],'-p',OLD,'-p',COMP,'-p',NATIVE,'-m','Pin complete original local receiver application inputs raw compiler products and genuine roles').decode().strip();git('update-ref',ref,data,first)
 actual=pack/'ACTUAL_GIT_LOCAL_APPLICATION.zip'
 with actual.open('xb')as out:
  for row in parts:
   b=git('cat-file','blob',data+':'+row['path']);assert len(b)==row['bytes']and H(b)==row['sha256'];out.write(b)
 assert filepin(actual)==dict(bytes=index['bytes'],sha256=index['sha256'])
 with zipfile.ZipFile(actual)as z:
  assert z.testzip()is None
  for name,pin in mf['files'].items():
   with z.open(name)as f:assert digest(f)==pin
  for key,pin in paths.items():
   storage=pin['storage'];container=z if storage['kind']=='payload'else archives[storage['data'],storage['path']]
   with container.open(storage['member'])as f:assert digest(f)==dict(bytes=pin['bytes'],sha256=pin['sha256'])
   assert filepin(work/key)==dict(bytes=pin['bytes'],sha256=pin['sha256'])
 assert source_head()==scope['actual_source'];result=dict(data_commit=data,ref=ref,index_path=stem+'.parts.json',zip_sha256=index['sha256'],zip_bytes=index['bytes'],parts=len(parts),original_paths=len(paths),original_bytes=mf['original_bytes'],new_distinct_bodies=len(payload),all_actual_Git_CRC_member_hashes_original_path_recoveries_and_current_bytes_verified=True,actual_storage_source=scope['actual_source'],compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(audit/'APPLICATION_RAW_CUSTODY_RESULT.json').write_bytes(ENC(result));note('EXACT_ACTUAL_GIT_AND_EVERY_ORIGINAL_PATH_RECOVERY_VERIFIED',**result);return result
def source_head():return git('rev-parse','HEAD').decode().strip()
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['work','audit','pack']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();retain(a.work,a.audit,a.pack)
