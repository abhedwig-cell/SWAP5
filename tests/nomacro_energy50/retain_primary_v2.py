"""Stream complete V2 original local evidence, preserving accepted byte references."""
import argparse,concurrent.futures,hashlib,io,json,pathlib,subprocess,sys,time,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check,git
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda v:(json.dumps(v,indent=2)+chr(10)).encode();CHUNK=8*1024**2
PRIOR=[('048ea9c3af837e8d90c80fdb974caae07a22c895','integration/nomacro-energy50/RAW/ENERGY50_APPLICATION_V1_FAILURE_RAW_V1.zip','6d7c96d0c55c7701d285aced492796a51cda8cfb92c3ef0684742c58f2531abf'),('b4e79b45b7c513e1c2118a2250715ae2780bc5e2','integration/nomacro-energy50/RAW/ENERGY50_LOCAL_COMPONENT_OWNER_RAW_V1.zip','d6dfea21507d231091833770ded09d70a3e057c638e957e864c2b21eced28dc5'),('de2bff043e9c79d2c7f8a5c6cfd61cfc013e44af','integration/nomacro-energy49/RAW/ENERGY49_OWNED_LOCAL_RAW_V1.zip','05698a8ac2858751a1917cbbe7e53d10b594da9b85b896fc22cac445df4556d7')]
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
 hot=json.loads((audit/'APPLICATION_PRIMARY_V2_100DIGIT_O0_V1.json').read_bytes());cold=json.loads((audit/'APPLICATION_PRIMARY_V2_FULL_COLD_REFUSAL_O0_V1.json').read_bytes());pure=json.loads((audit/'OWNED_PRIMARY_V2_100DIGIT_O0_V1.json').read_bytes())
 assert hot['status']=='INDEPENDENT_100_DIGIT_ACTUAL_ORIGINAL_WATER_PRIMARY_PHASE_MASS_V2_ALL_CELLS_PARENTS_FULL_ORIGIN_AND_NATIVE_PASS'and cold['status']=='ACTUAL_ORIGINAL_WATER_PRIMARY_MASS_V2_HOT_COLD_ALL_NATIVE_STEP_CACHE_AND_PARENT_BYTES_EXACT'
 assert cold['hot_independent_report_sha256']==filepin(audit/'APPLICATION_PRIMARY_V2_100DIGIT_O0_V1.json')['sha256']
 archives={};external={}
 for data,path,sha in PRIOR:
  body=git('cat-file','blob',data+':'+path);assert H(body)==sha;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip()is None;archives[data,path]=z;mf=json.loads(z.read('MANIFEST.json'))
  for member,pin in mf['files'].items():
   with z.open(member)as f:assert digest(f)==pin
   external.setdefault((pin['bytes'],pin['sha256']),dict(kind='accepted_original_zip_member',data=data,path=path,archive_sha256=sha,member=member))
 specs=[(audit.name,'ALL_ORIGINAL_V1_FAILURES_AND_V2_PRIMARY_MASS_ACTUAL_HOT_COLD_REFUSAL_AND_INDEPENDENT_PROOF'),('energy50-primary-mass-v2-owned-O0-v1','ACTUAL_V2_PURE_OWNER_COMPILER_OBJECT_AND_NATIVE_CODEC_PRODUCTS'),('energy50-primary-mass-v2-original-water-O0-v1','ACTUAL_V2_ORIGINAL_WATER_COMPILER_OBJECT_EXE_INPUT_PRODUCTS'),('energy50-original-water-persistent-O0-v2','UNCHANGED_ACCEPTED_V1_TYPED_SOURCE_AND_COMPILER_PROVIDER')]
 roots={};paths={};payload={};sources={}
 for name,role in specs:
  folder=work/name;assert folder.is_dir()and folder.resolve().is_relative_to(work.resolve())and not pack.resolve().is_relative_to(folder.resolve());roots[name]=dict(original_root=str(folder),role=role)
  files=[p for p in folder.rglob('*')if p.is_file()]
  def capture(p):
   assert not p.is_symlink()and'__pycache__'not in p.parts
   return p,filepin(p)
  with concurrent.futures.ThreadPoolExecutor(max_workers=8)as pool:
   for p,pin in pool.map(capture,files):
    storage=external.get((pin['bytes'],pin['sha256']))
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
 for folder in ['tests/nomacro_energy50','app/soil_energy50','integration/nomacro-energy50']:
  for p in(ROOT/folder).glob('*'):
   if p.is_file():sources['method-and-contract/'+p.relative_to(ROOT).as_posix()]=p.read_bytes()
 actor_units=[(hot['actual_execution_source'],['tests/nomacro_energy50/application_primary_v2.py']),(hot['actual_reader_source'],['tests/nomacro_energy50/read_application_primary_v2.py','tests/nomacro_energy50/primary_v2_arithmetic.py','tests/nomacro_energy50/primary_v2_native.py','tests/nomacro_energy50/native_words_primary_v2.py']),(cold['actual_reader_source'],['tests/nomacro_energy50/qualify_native_primary_v2.py'])]
 for actor,units in actor_units:
  sources['actual-commit/'+actor+'.commit']=git('cat-file','commit',actor)
  for unit in units:sources['executed-source/'+actor+'/'+unit]=git('cat-file','blob',actor+':'+unit)
 sources['ORIGINAL_PATHS.json']=ENC(paths);sources['ORIGINAL_ROOTS.json']=ENC(roots);allmembers={**sources,**{'payload/'+sha:p for sha,p in payload.items()}};zip_path=pack/'ENERGY50_PRIMARY_MASS_V2_LOCAL_RAW_V1.zip'
 mf=dict(schema='SWAP5_ENERGY50_COMPLETE_ORIGINAL_PRIMARY_PHASE_MASS_V2_LOCAL_RAW_V1',actual_storage_source=scope['actual_source'],actual_application_build=hot['actual_build_source'],actual_application_execution=hot['actual_execution_source'],actual_hot_independent_reader=hot['actual_reader_source'],actual_full_cold_byte_reader=cold['actual_reader_source'],original_paths=len(paths),original_bytes=sum(p['bytes']for p in paths.values()),new_distinct_bodies=len(payload),all_original_failure_and_negative_roles_unchanged=True,local_O0_actual_water_only=True,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',files={})
 with zipfile.ZipFile(zip_path,'x',zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True)as z:
  items=sorted(allmembers.items())
  def load(item):
   name,p=item;b=p if isinstance(p,bytes)else p.read_bytes();pin=dict(bytes=len(b),sha256=H(b))
   if name.startswith('payload/'):assert pin['sha256']==name.split('/')[1]
   return name,b,pin
  with concurrent.futures.ThreadPoolExecutor(max_workers=8)as pool:
   for offset in range(0,len(items),32):
    for name,b,pin in pool.map(load,items[offset:offset+32]):z.writestr(name,b);mf['files'][name]=pin
  z.writestr('MANIFEST.json',ENC(mf))
 note('STREAMED_COMPLETE_ORIGINAL_RAW_ZIP',**filepin(zip_path));stem='integration/nomacro-energy50/RAW/ENERGY50_PRIMARY_MASS_V2_LOCAL_RAW_V1.zip';members={};parts=[]
 with zip_path.open('rb')as f:
  for i,b in enumerate(iter(lambda:f.read(CHUNK),b''),1):
   path=stem+'.part'+str(i).zfill(3);members[path]=b;parts.append(dict(path=path,bytes=len(b),sha256=H(b)))
 index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',**filepin(zip_path),parts=parts);members[stem+'.parts.json']=ENC(index);ref='refs/heads/codex/nomacro-energy50-primary-v2-local-data';first=put_files(scope['actual_source'],members,ref,'Preserve complete actual E50 V2 primary mass energy native cold and refusal raw');tree=git('rev-parse',first+'^{tree}').decode().strip();args=['commit-tree',tree]
 for actor in[scope['actual_source'],*[p[0]for p in PRIOR]]:args+=['-p',actor]
 data=git(*args,'-m','Pin complete original primary mass V2 local evidence and unchanged V1 failure ancestry').decode().strip();git('update-ref',ref,data,first);actual=pack/'ACTUAL_GIT_PRIMARY_MASS_V2_LOCAL_RAW.zip'
 with actual.open('xb')as out:
  for row in parts:
   b=git('cat-file','blob',data+':'+row['path']);assert len(b)==row['bytes']and H(b)==row['sha256'];out.write(b)
 assert filepin(actual)==dict(bytes=index['bytes'],sha256=index['sha256'])
 with zipfile.ZipFile(actual)as z:
  assert set(z.namelist())==set(mf['files'])|{'MANIFEST.json'}and json.loads(z.read('MANIFEST.json'))==mf
  for name,pin in mf['files'].items():
   with z.open(name)as f:assert digest(f)==pin
  def verify_current(item):
   key,pin=item;storage=pin['storage'];wanted=dict(bytes=pin['bytes'],sha256=pin['sha256'])
   if storage['kind']=='payload':assert mf['files'][storage['member']]==wanted
   else:assert external[pin['bytes'],pin['sha256']]==storage
   assert filepin(work/key)==wanted
   return 1
  with concurrent.futures.ThreadPoolExecutor(max_workers=8)as pool:assert sum(pool.map(verify_current,paths.items()))==len(paths)
 assert git('rev-parse','HEAD').decode().strip()==scope['actual_source'];result=dict(data_commit=data,ref=ref,index_path=stem+'.parts.json',zip_sha256=index['sha256'],zip_bytes=index['bytes'],parts=len(parts),original_paths=len(paths),original_bytes=mf['original_bytes'],new_distinct_bodies=len(payload),all_actual_Git_CRC_member_hashes_original_path_recoveries_and_current_bytes_verified=True,actual_storage_source=scope['actual_source'],compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(audit/'PRIMARY_MASS_V2_LOCAL_RAW_CUSTODY_RESULT.json').write_bytes(ENC(result));note('EXACT_ACTUAL_GIT_AND_EVERY_ORIGINAL_PATH_RECOVERY_VERIFIED',**result);return result

if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in['work','audit','pack']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();retain(a.work,a.audit,a.pack)
