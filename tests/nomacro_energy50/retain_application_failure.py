"""Preserve complete actual V1 initialization/prefix/refusal evidence before V2."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check,git
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda v:(json.dumps(v,indent=2)+chr(10)).encode()
PRIOR=[('b4e79b45b7c513e1c2118a2250715ae2780bc5e2','integration/nomacro-energy50/RAW/ENERGY50_LOCAL_COMPONENT_OWNER_RAW_V1.zip','d6dfea21507d231091833770ded09d70a3e057c638e957e864c2b21eced28dc5'),('de2bff043e9c79d2c7f8a5c6cfd61cfc013e44af','integration/nomacro-energy49/RAW/ENERGY49_OWNED_LOCAL_RAW_V1.zip','05698a8ac2858751a1917cbbe7e53d10b594da9b85b896fc22cac445df4556d7')]
def retain(work,evidence):
 scope=check();failure=json.loads((evidence/'ORIGIN_MASS_FAILURE_100DIGIT_V1.json').read_bytes());assert failure['accepted_steps']==50 and failure['failed_step']==51 and failure['actual_owner_status']==5026
 known={};archives=[]
 for data,path,sha in PRIOR:
  b=git('cat-file','blob',data+':'+path);assert H(b)==sha;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip()is None;archives.append(z);m=json.loads(z.read('MANIFEST.json'))
  for name,pin in m['files'].items():
   b=z.read(name);assert H(b)==pin['sha256']and len(b)==pin['bytes'];known.setdefault(pin['sha256'],(z,dict(kind='accepted_original_Git_archive_member',data=data,path=path,archive_sha256=sha,member=name)))
 roots=[evidence,*[work/n for n in ['energy50-original-water-persistent-O0-v1','energy50-original-water-persistent-O0-v2']]];members={};paths={};total=0
 for folder in roots:
  assert folder.is_dir()and not folder.is_symlink()and folder.parent==work
  for p in sorted(folder.rglob('*')):
   if not p.is_file():continue
   assert not p.is_symlink()and '__pycache__'not in p.parts
   b=p.read_bytes();sha=H(b);label=folder.name+'/'+p.relative_to(folder).as_posix();total+=len(b)
   if sha in known:z,storage=known[sha];assert z.read(storage['member'])==b
   else:
    name='payload/'+sha
    if name in members:assert members[name]==b
    members[name]=b;storage=dict(kind='payload',member=name)
   paths[label]=dict(bytes=len(b),sha256=sha,physical_source=str(p),storage=storage)
 for folder in ['tests/nomacro_energy50','app/soil_energy50','integration/nomacro-energy50']:
  for p in sorted((ROOT/folder).rglob('*')):
   if p.is_file():members['method/'+p.relative_to(ROOT).as_posix()]=p.read_bytes()
 p='src/process/mod_persistent_phase_soil50.f90';members['method/'+p]=git('cat-file','blob','HEAD:'+p)
 for actor in [scope['actual_source'],'cf2c47819447b929ab77dcf6f3866ae68d8557c7','90bc5c7d2bfdbe857329e8ae2d7c3537d87540b6','4d083104d7e847fdf3f803a41549db4f3b724a59']:members['actual-commit/'+actor+'.commit']=git('cat-file','commit',actor)
 members['ORIGINAL_PATHS.json']=ENC(paths)
 manifest=dict(schema='SWAP5_ENERGY50_COMPLETE_ORIGINAL_APPLICATION_V1_FAILURE_RAW_V1',actual_storage_source=scope['actual_source'],original_actual_compilation_source='cf2c47819447b929ab77dcf6f3866ae68d8557c7',actual_real_input_typing_binding_source='4d083104d7e847fdf3f803a41549db4f3b724a59',native_role='GENUINE_UNQUALIFIED_50_STEP_PREFIX_AND_ORIGIN_MASS_REFUSAL_AT_STEP51',actual_original_complete_days_accepted=0,original_phase_and_soil_parent_bytes_and_source_and_inputs_retained=True,original_paths=len(paths),original_bytes=total,new_distinct_bodies=sum(n.startswith('payload/')for n in members),all_original_failure_and_negative_roles_unchanged=True,independent_mass_failure=failure,accepted_prior_raw_data=[p[0]for p in PRIOR],whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',files={n:dict(bytes=len(b),sha256=H(b))for n,b in members.items()})
 members['MANIFEST.json']=ENC(manifest);buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=buf.getvalue();assert len(body)<95*1024**2
 path='integration/nomacro-energy50/RAW/ENERGY50_APPLICATION_V1_FAILURE_RAW_V1.zip';ref='refs/heads/codex/nomacro-energy50-application-v1-data';first=put_files(scope['actual_source'],{path:body},ref,'Preserve complete actual persistent-phase V1 initialization and physical origin-refusal evidence')
 tree=git('rev-parse',first+'^{tree}').decode().strip();args=['commit-tree',tree]
 for p in [scope['actual_source'],*[p[0]for p in PRIOR]]:args+=['-p',p]
 data=git(*args,'-m','Pin complete E50 V1 failure-prefix raw and accepted original compiler science ancestry').decode().strip();git('update-ref',ref,data,first);actual=git('cat-file','blob',data+':'+path);assert actual==body;z=zipfile.ZipFile(io.BytesIO(actual));assert z.testzip()is None
 for n,pin in manifest['files'].items():b=z.read(n);assert len(b)==pin['bytes']and H(b)==pin['sha256']
 for row in paths.values():
  st=row['storage'];b=z.read(st['member'])if st['kind']=='payload'else known[row['sha256']][0].read(st['member']);assert H(b)==row['sha256']and len(b)==row['bytes']and pathlib.Path(row['physical_source']).read_bytes()==b
 result=dict(data_commit=data,path=path,bytes=len(actual),sha256=H(actual),actual_storage_source=scope['actual_source'],original_paths=len(paths),original_bytes=total,new_distinct_bodies=manifest['new_distinct_bodies'],all_actual_Git_CRC_and_member_SHA_verified=True,every_original_path_restored_and_compared_with_actual_bytes=True,accepted_prior_Git_archive_members_read_and_verified=True,native_role=manifest['native_role'],actual_original_B1_numerical_defect_established=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_calls=0,model_calls=0,excluded_pair_actual_selections=0)
 (evidence/'APPLICATION_V1_FAILURE_RAW_CUSTODY_V1.json').write_bytes(ENC(result));print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=pathlib.Path,required=True);p.add_argument('--evidence',type=pathlib.Path,required=True);a=p.parse_args();retain(a.work,a.evidence)
