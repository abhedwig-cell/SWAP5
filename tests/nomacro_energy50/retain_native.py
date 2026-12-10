"""Preserve original four HTTP ZIPs once and every independent read witness."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,time,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check,git
from tests.nomacro_energy13.retain_raw import put_files
from tests.nomacro_energy47.retain_raw import pack as pack_zip,digest,filepin
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode();CHUNK=8*1024**2
SCI='52d36011d2e02e8df514588732efc8d50a383f73';RUN=48440871947;LOCAL='4a50ee3f850adaaf63262e2caffb024d3f2af86f';PRODUCTS='53e0f6b2f871a3cdbf2961ebefab2ea743e64009'
READERS={16353470314:'33536d82a44602aca79387e5d0e4be3f155d3c53',16351208322:'33536d82a44602aca79387e5d0e4be3f155d3c53',16351597161:'7c1c7f41f852255cc2276f9cb93327d9fbd93055',16351467420:'7c1c7f41f852255cc2276f9cb93327d9fbd93055'}
VERSIONS={16353470314:1,16351208322:1,16351597161:2,16351467420:2}
def retain(audit,output):
 scope=check();output.mkdir(exist_ok=False);start=time.monotonic()
 def note(stage,**extra):
  r=dict(stage=stage,elapsed_seconds=time.monotonic()-start,**extra);(output/'PROGRESS.json').write_bytes(ENC(r));print(r,flush=True)
 api=json.loads((audit/'API.json').read_bytes());assert api['source']==SCI and api['run']==RUN and len(api['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in api['jobs']);sources={'native-main/API.json':audit/'API.json'};contexts=set();results=[]
 for row in api['artifacts']:
  aid=row['id'];p=audit/f'{aid}.zip';assert filepin(p)==dict(bytes=row['size_in_bytes'],sha256=row['digest'][7:]);root=audit/f'read-{aid}-v{VERSIONS[aid]}';report=json.loads((root/'RESULT.json').read_bytes());assert report['actual_reader_source']==READERS[aid] and report['original_scientific_source']==SCI and report['original_HTTP_artifact']==aid and report['original_HTTP_sha256']==row['digest'][7:];assert report['status']=='ORIGINAL_NATIVE_HTTP_ALL_CRC_SHA_CURRENT_COMPILER_PRODUCTS_AND_FRESH_100_DIGIT_COMPONENT_OWNER_ACTUAL_WATER_FULL_ENERGY_COLD_REFUSAL_PASS';contexts.add((report['compiler_sha256'],report['optimization']));results.append(report);inventory=json.loads((root/'ORIGINAL_HTTP_MEMBER_INVENTORY.json').read_bytes())
  with zipfile.ZipFile(p)as z:
   assert set(inventory)=={q.filename for q in z.infolist()if not q.is_dir()}
   for name,pin in inventory.items():
    info=z.getinfo(name);assert info.file_size==pin['bytes']and info.CRC==pin['original_CRC32']
    with z.open(name)as f:assert digest(f)==dict(bytes=pin['bytes'],sha256=pin['sha256'])
  sources[f'native-main/{aid}.zip']=p;sources[f'native-main/{aid}.json']=ENC(row)
  for p in root.rglob('*'):
   if not p.is_file():continue
   rel=p.relative_to(root)
   if rel.parts[0]=='native':continue # Exact original raw bytes remain once in their HTTP ZIP.
   sources[f'http-read/{aid}/'+rel.as_posix()]=p
  if VERSIONS[aid]==2:
   refused=audit/f'read-{aid}-v1';assert refused.is_dir()and not(refused/'RESULT.json').exists()
   for p in refused.rglob('*'):
    if p.is_file():sources[f'http-read-first-producer-binding-refusal/{aid}/'+p.relative_to(refused).as_posix()]=p
 assert len(contexts)==4
 for name in['ORIGINAL_PRODUCER_CONTRACT_LINE_ENDING_REFUSAL_V1.json','LOCAL_RAW_CUSTODY_RESULT.json','ORIGINAL_FIRST_THREE_DOWNLOAD_CUSTODY.json','ORIGINAL_FOURTH_DOWNLOAD_CUSTODY.json']:
  sources['actual-original-custody/'+name]=audit/name
 for p in audit.glob('READ_*_V2.*'):sources['actual-read-stdout-stderr/'+p.name]=p
 for p in (audit/'local-custody').glob('*'):
  if p.is_file():sources['local-predecessor-custody/'+p.name]=p
 for directory in ['tests/nomacro_energy50','app/soil_energy50','integration/nomacro-energy50']:
  for p in (ROOT/directory).glob('*'):
   if p.is_file():sources['method-and-contract/'+p.relative_to(ROOT).as_posix()]=p.read_bytes()
 sources['method-and-contract/src/process/mod_persistent_phase_soil50.f90']=(ROOT/'src/process/mod_persistent_phase_soil50.f90').read_bytes()
 for actor in [SCI,*sorted(set(READERS.values())),scope['actual_source']]:sources['actual-commit/'+actor+'.commit']=git('cat-file','commit',actor)
 note('ALL_ORIGINAL_HTTP_MEMBERS_INDEPENDENTLY_RECHECKED',contexts=len(contexts),sources=len(sources));base=output/'ENERGY50_NATIVE_RAW_V1.zip';extra=dict(schema='SWAP5_ENERGY50_ORIGINAL_FOUR_NATIVE_RAW_V1',actual_storage_source=scope['actual_source'],original_scientific_source=SCI,original_scientific_run=RUN,actual_independent_readers=READERS,local_original_application_data=LOCAL,accepted_original_native_products=PRODUCTS,contexts=sorted(contexts),original_regular_members=sum(r['original_regular_members']for r in results),actual_original_water_thermal_steps=sum(r['fresh_actual_water_energy']['thermal_steps']for r in results),all_original_failure_and_negative_roles_unchanged=True,downloaded_binary_executions=0,compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')
 mf=pack_zip(base,sources,extra);note('ORIGINAL_FOUR_NATIVE_ZIPS_AND_READS_STREAMED',**filepin(base));stem='integration/nomacro-energy50/RAW/ENERGY50_NATIVE_RAW_V1.zip';members={};parts=[]
 with base.open('rb')as f:
  for i,b in enumerate(iter(lambda:f.read(CHUNK),b''),1):
   name=stem+'.part'+str(i).zfill(3);members[name]=b;parts.append(dict(path=name,bytes=len(b),sha256=H(b)))
 index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',**filepin(base),parts=parts);members[stem+'.parts.json']=ENC(index);ref='refs/heads/codex/nomacro-energy50-native-data';first=put_files(scope['actual_source'],members,ref,'Preserve original four native conservative primary mass energy cold rollback HTTP evidence once');tree=git('rev-parse',first+'^{tree}').decode().strip();parents=list(dict.fromkeys([scope['actual_source'],SCI,*sorted(set(READERS.values())),LOCAL,PRODUCTS]));args=['commit-tree',tree]
 for actor in parents:args+=['-p',actor]
 data=git(*args,'-m','Pin actual four native source compiler raw HTTP and genuine per-context independent reader identities without global scientific promotion').decode().strip();git('update-ref',ref,data,first);actual=output/'ACTUAL_GIT_NATIVE.zip'
 with actual.open('xb')as target:
  for pin in parts:
   b=git('cat-file','blob',data+':'+pin['path']);assert len(b)==pin['bytes']and H(b)==pin['sha256'];target.write(b)
 assert filepin(actual)==dict(bytes=index['bytes'],sha256=index['sha256'])
 with zipfile.ZipFile(actual)as z:
  assert z.testzip()is None
  for name,pin in mf['files'].items():
   with z.open(name)as f:assert digest(f)==pin
  for row in api['artifacts']:
   body=z.read(f"native-main/{row['id']}.zip");assert len(body)==row['size_in_bytes']and H(body)==row['digest'][7:];nested=zipfile.ZipFile(io.BytesIO(body));assert nested.testzip()is None;inventory=json.loads(z.read(f"http-read/{row['id']}/ORIGINAL_HTTP_MEMBER_INVENTORY.json"))
   for name,pin in inventory.items():
    assert nested.getinfo(name).CRC==pin['original_CRC32']
    with nested.open(name)as f:assert digest(f)==dict(bytes=pin['bytes'],sha256=pin['sha256'])
 assert git('rev-parse','HEAD').decode().strip()==scope['actual_source'];result=dict(data_commit=data,ref=ref,index_path=stem+'.parts.json',zip_sha256=index['sha256'],zip_bytes=index['bytes'],parts=len(parts),actual_storage_source=scope['actual_source'],original_scientific_source=SCI,original_run=RUN,actual_independent_readers=READERS,native_contexts=4,all_actual_Git_outer_and_original_nested_HTTP_CRC_and_member_SHA_verified=True,compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(audit/'NATIVE_RAW_CUSTODY_RESULT.json').write_bytes(ENC(result));note('ACTUAL_GIT_OUTER_AND_ALL_ORIGINAL_NESTED_HTTP_BYTES_VERIFIED',**result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();retain(a.audit,a.output)
