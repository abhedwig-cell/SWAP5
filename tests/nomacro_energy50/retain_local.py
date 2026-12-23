"""Preserve every original local component/owner byte once; reuse exact old bodies."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check,git
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda v:(json.dumps(v,indent=2)+chr(10)).encode()
OLD='de2bff043e9c79d2c7f8a5c6cfd61cfc013e44af';OLDPATH='integration/nomacro-energy49/RAW/ENERGY49_OWNED_LOCAL_RAW_V1.zip';OLDSHA='05698a8ac2858751a1917cbbe7e53d10b594da9b85b896fc22cac445df4556d7'
def retain(work,evidence):
 scope=check();original=git('cat-file','blob',OLD+':'+OLDPATH);assert H(original)==OLDSHA;prior=zipfile.ZipFile(io.BytesIO(original));assert prior.testzip()is None
 mf=json.loads(prior.read('MANIFEST.json'));known={}
 for name,pin in mf['files'].items():
  b=prior.read(name);assert len(b)==pin['bytes']and H(b)==pin['sha256'];known.setdefault(pin['sha256'],name)
 component=json.loads((evidence/'COMPONENT_100DIGIT_O0_V1.json').read_bytes());owned=json.loads((evidence/'OWNED_100DIGIT_O0_V1.json').read_bytes())
 assert component['positive_cases']==4 and component['negative_cases']==12 and owned['genuine_post_acceptance_refusal']and owned['fresh_worker_complete_words_exact']
 roots=[evidence,*[work/n for n in ['energy50-persistent-phase-probe-O0-v1','energy50-persistent-owner-cache-O0-v1','energy50-persistent-owned-probe-O0-v1']]]
 members={};paths={};total=0
 for folder in roots:
  assert folder.is_dir()and not folder.is_symlink()and folder.parent==work
  for p in sorted(folder.rglob('*')):
   if not p.is_file():continue
   assert not p.is_symlink()and '__pycache__'not in p.parts
   b=p.read_bytes();sha=H(b);label=folder.name+'/'+p.relative_to(folder).as_posix();total+=len(b)
   if sha in known:
    name=known[sha];assert prior.read(name)==b;storage=dict(kind='accepted_original_Git_archive_member',data=OLD,path=OLDPATH,archive_sha256=OLDSHA,member=name)
   else:
    name='payload/'+sha
    if name in members:assert members[name]==b
    members[name]=b;storage=dict(kind='payload',member=name)
   paths[label]=dict(bytes=len(b),sha256=sha,physical_source=str(p),storage=storage)
 for folder in ['tests/nomacro_energy50','app/soil_energy50','integration/nomacro-energy50']:
  for p in sorted((ROOT/folder).rglob('*')):
   if p.is_file():members['method/'+p.relative_to(ROOT).as_posix()]=p.read_bytes()
 name='src/process/mod_persistent_phase_soil50.f90';members['method/'+name]=git('cat-file','blob','HEAD:'+name)
 actors={scope['actual_source'],component['original_actual_build_source'],component['actual_reader_source'],owned['actual_build_source'],owned['actual_execution_source'],owned['actual_reader_source'],'3b404bdcdafda8b9beb05cfa20f08e2553d66935'}
 for actor in actors:members['actual-commit/'+actor+'.commit']=git('cat-file','commit',actor)
 members['ORIGINAL_PATHS.json']=ENC(paths)
 manifest=dict(schema='SWAP5_ENERGY50_COMPLETE_LOCAL_COMPONENT_AND_PERSISTENT_OWNER_RAW_V1',actual_storage_source=scope['actual_source'],original_component_build=component['original_actual_build_source'],original_component_reader=component['actual_reader_source'],original_owned_build=owned['actual_build_source'],original_owned_execution=owned['actual_execution_source'],original_owned_reader=owned['actual_reader_source'],accepted_prior_RAW=OLD,original_paths=len(paths),original_bytes=total,new_distinct_bodies=sum(n.startswith('payload/')for n in members),all_original_failure_and_negative_roles_unchanged=True,local_O0_component_and_persistent_owner_only=True,native4_and_original_water_runtime_not_qualified=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',files={n:dict(bytes=len(b),sha256=H(b))for n,b in members.items()})
 members['MANIFEST.json']=ENC(manifest);buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=buf.getvalue();assert len(body)<95*1024**2
 path='integration/nomacro-energy50/RAW/ENERGY50_LOCAL_COMPONENT_OWNER_RAW_V1.zip';ref='refs/heads/codex/nomacro-energy50-local-data'
 first=put_files(scope['actual_source'],{path:body},ref,'Preserve complete actual E50 component persistent-owner local compiler and scientific evidence')
 tree=git('rev-parse',first+'^{tree}').decode().strip();parents=[scope['actual_source'],OLD,'640dea047e90723e306b4fa57e95d8483dd346f6','778bf3ebbb261b39f1627a7c438cb48a2c5ff510','f9a441ce68b22d818f015d01be228c0b5db89ec1'];args=['commit-tree',tree]
 for p in parents:args+=['-p',p]
 data=git(*args,'-m','Pin complete E50 local original evidence and actual formal E49 scientific ancestry').decode().strip();git('update-ref',ref,data,first)
 actual=git('cat-file','blob',data+':'+path);assert actual==body;z=zipfile.ZipFile(io.BytesIO(actual));assert z.testzip()is None
 for n,pin in manifest['files'].items():b=z.read(n);assert len(b)==pin['bytes']and H(b)==pin['sha256']
 for label,row in paths.items():
  st=row['storage'];b=z.read(st['member'])if st['kind']=='payload'else prior.read(st['member']);assert H(b)==row['sha256']and len(b)==row['bytes']and pathlib.Path(row['physical_source']).read_bytes()==b
 result=dict(data_commit=data,path=path,bytes=len(actual),sha256=H(actual),actual_storage_source=scope['actual_source'],original_paths=len(paths),original_bytes=total,new_distinct_bodies=manifest['new_distinct_bodies'],all_actual_Git_CRC_and_member_SHA_verified=True,every_original_path_restored_and_compared_with_actual_bytes=True,accepted_prior_Git_archive_members_read_and_verified=True,actual_original_B1_numerical_defect_established=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_calls=0,model_calls=0,excluded_pair_actual_selections=0)
 (evidence/'LOCAL_RAW_CUSTODY_V1.json').write_bytes(ENC(result));print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=pathlib.Path,required=True);p.add_argument('--evidence',type=pathlib.Path,required=True);a=p.parse_args();retain(a.work,a.evidence)
