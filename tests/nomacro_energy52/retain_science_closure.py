"""Compact genuine original native evidence; retain exact raw Git identities."""
import argparse,hashlib,io,json,os,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git,tree
from tests.nomacro_energy52.close_application_native import SCI,READER,RUN
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda o:(json.dumps(o,indent=2,ensure_ascii=True)+'\n').encode()
PATH='integration/nomacro-energy52/AUDIT/ENERGY52_SCIENCE_CLOSURE_V1.zip';REF='refs/heads/codex/nomacro-energy52-science-closure-data'
def retain(http,raw_pack,output):
 scope=check();actor=scope['actual_source'];assert not output.exists();output.mkdir();files={};campaigns={};actors={actor}
 definitions=[('component-owner','0780aef07e753c6e8842e704bc211f3ea39bf921','integration/nomacro-energy52/RAW/ENERGY52_NATIVE_RAW_V1.zip.parts.json','6dd2bd710172d4166fdbb22cdc13d31d02a06ccb','48656634fc2d625158e021d9102f88470b3418ea','NATIVE4_QUALIFICATION_V1.json'),('actual-water','bbad2b6a9faa629100659407421f292c31e3dadb','integration/nomacro-energy52/RAW/ENERGY52_APPLICATION_NATIVE_RAW_V1.zip.parts.json',SCI,READER,'ACTUAL_WATER_NATIVE4_QUALIFICATION_V1.json')]
 for label,data,indexpath,science,reader,qualification in definitions:
  ib=git('cat-file','blob',data+':'+indexpath);ix=json.loads(ib);rt=tree(data);parts={p['path']:dict(git_entry=rt[p['path']],bytes=p['bytes'],sha256=p['sha256'])for p in ix['parts']}
  joined=[]
  for row in ix['parts']:
   b=git('cat-file','blob',data+':'+row['path']);assert len(b)==row['bytes']and H(b)==row['sha256'];joined.append(b)
  raw=b''.join(joined);assert len(raw)==ix['bytes']and H(raw)==ix['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'));assert mf['scientific_actor']==science and mf['actual_independent_reader']==reader
  def original_path(path):
   p=mf['original_paths']['native-http-audit/'+path];b=z.read(p['member']);assert len(b)==p['bytes']and H(b)==p['sha256'];return b
  api=original_path('API.json');a=json.loads(api);assert a['run']['head_sha']==science and a['run']['status']=='completed'and a['run']['conclusion']=='success'and len(a['jobs'])==len(a['artifacts'])==4
  prefix=label+'/';files[prefix+'API.json']=api;files[prefix+'RAW_MANIFEST.json']=ENC(mf);files[prefix+'RAW_INDEX.json']=ib;files[prefix+'RAW_PART_GIT_IDENTITIES.json']=ENC(parts);files[prefix+'QUALIFICATION.json']=(ROOT/'integration/nomacro-energy52'/qualification).read_bytes();reports=[]
  for row in a['artifacts']:
   aid=row['id'];version='v3'if label=='component-owner'else'v2';rb=original_path(f'read-{aid}-{version}/RESULT.json');r=json.loads(rb);assert r['actual_reader_source']==reader and r['original_scientific_actor']==science and r['original_archive_sha256']==row['digest'][7:]
   for name in ['RESULT.json','MEMBERS.json']:
    b=original_path(f'read-{aid}-{version}/'+name);files[prefix+f'http-read/{aid}/'+name]=b
   if label=='actual-water':
    for name in ['FULL_INDEPENDENT.json','RETAINED_SOURCE_LOCATIONS.json']:files[prefix+f'http-read/{aid}/'+name]=original_path(f'read-{aid}-{version}/'+name)
   else:
    for name in ['COMPONENT_INDEPENDENT.json','OWNED_INDEPENDENT.json']:files[prefix+f'http-read/{aid}/'+name]=original_path(f'read-{aid}-{version}/'+name)
   original=z.read('original-http/'+str(aid)+'.zip');assert len(original)==row['size_in_bytes']and'sha256:'+H(original)==row['digest']
   # The immutable raw bundle has already fully verified all original nested
   # members. Re-read all members once here, not in every future source gate.
   members=json.loads(files[prefix+f'http-read/{aid}/MEMBERS.json'])
   with zipfile.ZipFile(io.BytesIO(original))as native:
    assert native.testzip()is None
    for path,pin in members.items():b=native.read(path);assert len(b)==pin['bytes']and H(b)==pin['sha256']
   reports.append(dict(artifact_id=aid,reader=reader,report_sha256=H(rb),original_HTTP_bytes=len(original),original_HTTP_sha256=H(original)))
  custody_path='NATIVE_RAW_CUSTODY_V1.json'if label=='component-owner'else'ACTUAL_WATER_NATIVE4_CUSTODY_V1.json'
  custody=(ROOT/'integration/nomacro-energy52'/custody_path).read_bytes()
  receipt=json.loads(custody);assert receipt['actual_storage_source']==mf['actual_storage_source']and receipt['all_actual_original_HTTP_members_crc_sha_read_back']
  assert json.loads(custody)['data_commit']==data;files[prefix+'RAW_CUSTODY_RESULT.json']=custody
  campaigns[label]=dict(scientific_actor=science,original_run_id=a['run']['id'],actual_independent_reader=reader,actual_raw_storage_source=mf['actual_storage_source'],raw_data_commit=data,raw_data_tree=git('rev-parse',data+'^{tree}').decode().strip(),raw_parts=len(parts),raw_index=dict(path=indexpath,git_entry=rt[indexpath],bytes=len(ib),sha256=H(ib),zip_bytes=ix['bytes'],zip_sha256=ix['sha256']),original_read_reports=reports,all_actual_Git_raw_and_original_nested_HTTP_CRC_and_member_SHA_read_back=True)
  actors.update([data,science,reader,mf['actual_storage_source']]);z.close()
 # Pin the physical equations, controllers and independent arithmetic. Source
 # dispatch and explanatory metadata are separately validated by admission.
 paths=['src/process/mod_terminal_explicit_soil52.f90','src/process/mod_partial_phase_soil51.f90','src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','src/process/mod_atmosphere_phase_soil39.f90','src/process/mod_bare_surface_energy15.f90','src/process/mod_bare_atmosphere_soil45.f90','app/soil_energy47/owner.f90','app/soil_energy48/words.f90','tests/nomacro_energy43/observer.f90','app/soil_energy08/packet.f90','app/soil_energy08/protocol.py','reference/soil-energy08/oracle.py','tests/nomacro_energy33/reference.py','tests/nomacro_energy39/reference.py','tests/nomacro_energy45/reference.py','tests/nomacro_energy48/reference.py','tests/nomacro_energy49/native_words.py','tests/nomacro_energy48/generate_phase_codec.py','tests/nomacro_energy52/application.py','tests/nomacro_energy52/read_application.py','tests/nomacro_energy52/native_words.py','tests/nomacro_energy52/prepare_native_application.py','tests/nomacro_energy52/build_native_application.py','tests/nomacro_energy52/portable_application.py','tests/nomacro_energy52/ORIGINAL_WATER_PROSPECTIVE_V1.json','tests/nomacro_energy52/OWNED_STATE_PROSPECTIVE_V1.json','tests/nomacro_energy52/driver.f90','tests/nomacro_energy52/owner_driver.f90','tests/nomacro_energy52/reference.py','tests/nomacro_energy52/read_owned.py','app/soil_energy52/owner.f90','app/soil_energy52/codec.f90','app/soil_energy52/runtime.f90']
 current,science=tree('HEAD'),tree(SCI);deps={}
 for path in paths:assert current[path]==science[path];deps[path]=dict(git_entry=current[path],original_actor=SCI)
 method='tests/nomacro_energy52/read_application_http.py';assert current[method]==tree(READER)[method];deps[method]=dict(git_entry=current[method],original_actor=READER)
 for name in ['driver.f90','owner_driver.f90','reference.py','read_owned.py']:
  p='tests/nomacro_energy52/'+name;assert current[p]==tree(definitions[0][3])[p]
 files['SCIENTIFIC_DEPENDENCIES.json']=ENC(deps)
 summary=dict(schema='E52_COMPACT_NATIVE_COMPONENT_OWNER_AND_ACTUAL_WATER_FULL_ENERGY_SCIENCE_CLOSURE_V1',campaigns=campaigns,semantic_source_dependencies=len(deps),local_actual_water_data='160a830cf0269b14c107c4cc74ab8a54f31a838e',original_B1_and_default_literal=True,all_raw_actual_Git_and_original_nested_HTTP_CRC_member_SHA_read_back=True,bounded_actual_water_native4_qualified=True,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);files['CLOSURE.json']=ENC(summary)
 manifest=dict(schema='E52_COMPACT_SCIENCE_CUSTODY_V1',actual_storage_source=actor,files={n:dict(bytes=len(b),sha256=H(b))for n,b in files.items()});files['MANIFEST.json']=ENC(manifest);buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for name,b in sorted(files.items()):z.writestr(name,b)
 body=buf.getvalue();(output/'ENERGY52_SCIENCE_CLOSURE_V1.zip').write_bytes(body);env={**os.environ,'GIT_INDEX_FILE':str(output/'git-index')}
 def command(*a,input=None):return subprocess.check_output(['git',*a],cwd=ROOT,env=env,input=input)
 command('read-tree','--empty');oid=command('hash-object','-w','--stdin',input=body).decode().strip();command('update-index','--add','--cacheinfo','100644,'+oid+','+PATH);t=command('write-tree').decode().strip();parents=[]
 for a in sorted(actors):parents+=['-p',a]
 data=command('commit-tree',t,*parents,input=b'Retain compact actual E52 native component owner and actual water full energy custody without replay\n').decode().strip();actual=git('cat-file','blob',data+':'+PATH);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual))as z:
  assert z.testzip()is None
  for name,b in files.items():assert z.read(name)==b
 assert git('rev-parse','HEAD').decode().strip()==actor;command('update-ref',REF,data)
 result=dict(status='ALL_ACTUAL_COMPACT_GIT_CRC_MEMBER_SHA_VERIFIED',data_commit=data,ref=REF,path=PATH,sha256=H(body),bytes=len(body),actual_storage_source=actor,raw_campaigns=campaigns,semantic_source_dependencies=len(deps),whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'CUSTODY.json').write_bytes(ENC(result));print({k:v for k,v in result.items()if k!='raw_campaigns'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['http','raw-pack','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();retain(a.http,a.raw_pack,a.output)
