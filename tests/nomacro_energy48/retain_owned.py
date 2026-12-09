"""Preserve complete original local owner/codecs and honest refusal history once."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.source import check,git
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode()
OLD='107c7ab3b048ae9fb51b8f8049f4e3d78b1e4ed6';OLDPATH='integration/nomacro-energy48/RAW/ENERGY48_COMPONENT_LOCAL_RAW_V1.zip'
def retain(work,audit):
 scope=check();body=git('cat-file','blob',OLD+':'+OLDPATH);assert H(body)=='2993b74bb739054f7ae0e7fec4a8e732e0f730088e0347675a30a99bb95c15f9';old=zipfile.ZipFile(io.BytesIO(body));assert old.testzip()is None;oldpaths=json.loads(old.read('ORIGINAL_PATHS.json'));specs=[('energy48-shared-owner-O0-v1','CURRENT_SHARED_ORIGIN_OWNER_COMPILE_NO_MODEL')]+[(f'energy48-phase-cache-O0-v{i}','CACHE_COMPILE_LAYOUT_REFUSAL_HISTORY'if i<3 else'CURRENT_TWO_AND_THREE_PHASE_CACHE_COMPILE')for i in [1,2,3]]+[(f'energy48-owned-probe-O0-v{i}','ORIGINAL_LAYOUT_REFUSAL_NO_QUALIFICATION'if i<3 else'CURRENT_OWNED_DRIVER_LINKED')for i in [1,2,3]]+[('energy48-terminal-phase-interface-contract-v1','LOCAL_EXACT_CACHES_FRESH_WORKER_FULL_ENERGY_REFUSAL_AND_RETRY')];paths={};bodies={};members={};roots={}
 for name,role in specs:
  folder=work/name;assert folder.is_dir()and folder.resolve().is_relative_to(work.resolve());roots[name]=dict(original_root=str(folder),role=role)
  for p in folder.rglob('*'):
   if not p.is_file():continue
   assert not p.is_symlink()and'__pycache__'not in p.parts
   if p.name.startswith(('E47_COMPLETED_SOURCE_','RELEASED_COMPONENT_BUILDS_')):continue
   key=name+'/'+p.relative_to(folder).as_posix();b=p.read_bytes();sha=H(b);pin=oldpaths.get(key)
   if pin and pin['bytes']==len(b)and pin['sha256']==sha:
    assert old.read(pin['member'])==b;storage=dict(kind='accepted_original_component',data=OLD,path=OLDPATH,member=pin['member'])
   else:bodies.setdefault(sha,b);assert bodies[sha]==b;storage=dict(kind='payload',member='payload/'+sha)
   paths[key]=dict(bytes=len(b),sha256=sha,original_role=role,storage=storage)
 for name,_ in specs[:-1]:
  bm=json.loads((work/name/'build/BUILD.json').read_bytes());actor=bm['actual_source'];units=bm.get('sources',{})
  if 'source'in bm:units={bm['source']:bm['source_sha256']}
  for unit,pin in units.items():
   b=git('cat-file','blob',actor+':'+unit)
   if H(b)!=pin:b=b.replace(b'\n',b'\r\n')
   assert H(b)==pin;members['compiler-source/'+actor+'/'+unit]=b
  members['actual-commit/'+actor+'.commit']=git('cat-file','commit',actor)
 members.update({'payload/'+sha:b for sha,b in bodies.items()});members['ORIGINAL_PATHS.json']=ENC(paths);members['ORIGINAL_ROOTS.json']=ENC(roots)
 for folder in ['tests/nomacro_energy48','app/soil_energy48','integration/nomacro-energy48']:
  for p in (ROOT/folder).glob('*'):
   if p.is_file():members['method-and-contract/'+p.relative_to(ROOT).as_posix()]=p.read_bytes()
 proof=json.loads((audit/'OWNED_INDEPENDENT_O0_V1.json').read_bytes());assert proof['genuine_post_acceptance_refusal']and proof['fresh_worker_complete_words_exact']and proof['new_bare_parents']==100;manifest=dict(schema='SWAP5_ENERGY48_ORIGINAL_LOCAL_SHARED_OWNER_RAW_V1',actual_storage_source=scope['actual_source'],original_shared_owner_build=proof['actual_build_source'],original_shared_owner_execution=proof['actual_execution_source'],original_independent_reader=proof['actual_reader_source'],prior_original_component_data=OLD,original_paths=len(paths),original_bytes=sum(p['bytes']for p in paths.values()),new_distinct_bodies=len(bodies),failure_and_negative_roles_unchanged=True,local_O0_shared_owner_only=True,native4_and_actual_original_water_transition_not_qualified=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',files={n:dict(bytes=len(b),sha256=H(b))for n,b in members.items()});members['MANIFEST.json']=ENC(manifest);buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=buf.getvalue();assert len(body)<95*1024**2;path='integration/nomacro-energy48/RAW/ENERGY48_OWNED_LOCAL_RAW_V1.zip';ref='refs/heads/codex/nomacro-energy48-owned-local-data';first=put_files(scope['actual_source'],{path:body},ref,'Preserve original shared-origin local full energy cold codec and refusal history');tree=git('rev-parse',first+'^{tree}').decode().strip();data=git('commit-tree',tree,'-p',scope['actual_source'],'-p',OLD,'-m','Pin complete original shared-origin and component local evidence ancestry').decode().strip();git('update-ref',ref,data,first);actual=git('cat-file','blob',data+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual))as z:
  assert z.testzip()is None
  for n,pin in manifest['files'].items():b=z.read(n);assert len(b)==pin['bytes']and H(b)==pin['sha256']
  for key,pin in paths.items():
   s=pin['storage'];b=(old if s['kind']=='accepted_original_component'else z).read(s['member']);assert len(b)==pin['bytes']and H(b)==pin['sha256'];name,rel=key.split('/',1);assert(work/name/rel).read_bytes()==b
 result=dict(data_commit=data,path=path,sha256=H(actual),bytes=len(actual),actual_storage_source=scope['actual_source'],original_paths=len(paths),original_bytes=manifest['original_bytes'],new_distinct_bodies=len(bodies),prior_component_data=OLD,all_actual_Git_CRC_member_hashes_and_original_path_recoveries_verified=True,scope='Original local O0 owner only; native4 and original-water transition not promoted',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);(audit/'OWNED_RAW_CUSTODY_RESULT.json').write_bytes(ENC(result));print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=pathlib.Path,required=True);p.add_argument('--audit',type=pathlib.Path,required=True);a=p.parse_args();retain(a.work,a.audit)
