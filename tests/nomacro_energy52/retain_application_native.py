"""One exact original native52 HTTP/raw copy with genuine source and reader actors."""
import argparse,hashlib,io,json,os,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda o:(json.dumps(o,indent=2)+'\n').encode()
from tests.nomacro_energy52.close_application_native import SCI,READER
BASE='integration/nomacro-energy52/RAW/ENERGY52_APPLICATION_NATIVE_RAW_V1.zip';REF='refs/heads/codex/nomacro-energy52-application-native-data'

def retain(http,output):
 scope=check();actor=scope['actual_source'];assert not output.exists();output.mkdir();api=json.loads((http/'API.json').read_bytes());closure=json.loads((http/'APPLICATION_NATIVE4_CLOSURE_V1.json').read_bytes());assert closure['scientific_actor']==SCI and closure['actual_independent_reader']==READER and closure['native_four_contexts_qualified']and closure['actual_original_water_coupling_qualified']
 inventory={};payload={};original={};actors={actor,SCI,READER,closure['actual_closure_source'],'0e53873598f3fdd66efa94f908f71d08424129ae','b020eeae86c54185ccd01031b129c2ef24bba1ea','015e2210caa66943902d6f4527eda64d9e759acc','06ca21e6279092c55aa0e3b7690be01d2e8fa919','53e0f6b2f871a3cdbf2961ebefab2ea743e64009','86a32800548082f0a815d072ce83fcea112724d5','160a830cf0269b14c107c4cc74ab8a54f31a838e','0780aef07e753c6e8842e704bc211f3ea39bf921'}
 def add(name,b):
  sha=H(b);inventory[name]=dict(bytes=len(b),sha256=sha,member='payload/'+sha);payload.setdefault(sha,b)
 for row in api['artifacts']:
  aid=row['id'];name=str(aid)+'.zip';body=(http/name).read_bytes();assert len(body)==row['size_in_bytes']and'sha256:'+H(body)==row['digest'];original['original-http/'+name]=body
 for p in sorted(http.rglob('*')):
  if p.is_file()and p.name not in{str(r['id'])+'.zip'for r in api['artifacts']}:add('native-http-audit/'+p.relative_to(http).as_posix(),p.read_bytes())
 for path in git('ls-tree','-r','--name-only','HEAD','src/process/mod_terminal_explicit_soil52.f90','app/soil_energy52','tests/nomacro_energy52','integration/nomacro-energy52','.github/workflows/nomacro-energy52.yml').decode().splitlines():add('actual-source/'+path,git('cat-file','blob','HEAD:'+path))
 for a in sorted(actors):add('actual-actors/'+a+'.commit',git('cat-file','commit',a))
 mf=dict(schema='E52_ORIGINAL_NATIVE_APPLICATION_HTTP_AND_FRESH_FIFTEEN_PRIMARY_FULL_ENERGY_RAW_V1',actual_storage_source=actor,source_scope=scope,scientific_actor=SCI,scientific_run=48485194124,actual_independent_reader=READER,local_application_data='160a830cf0269b14c107c4cc74ab8a54f31a838e',local_component_data='b020eeae86c54185ccd01031b129c2ef24bba1ea',local_owned_data='015e2210caa66943902d6f4527eda64d9e759acc',original_HTTP={n:dict(bytes=len(b),sha256=H(b))for n,b in original.items()},original_paths=inventory,actual_source_actors=sorted(actors),all_first_HTTP_source_location_refusals_preserved=True,actual_original_water_coupling_qualified=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0)
 archive=output/'ENERGY52_APPLICATION_NATIVE_RAW_V1.zip'
 with zipfile.ZipFile(archive,'w')as z:
  for name,body in sorted(original.items()):z.writestr(name,body,compress_type=zipfile.ZIP_STORED)
  for sha,b in sorted(payload.items()):z.writestr('payload/'+sha,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
  z.writestr('MANIFEST.json',ENC(mf),compress_type=zipfile.ZIP_DEFLATED)
 body=archive.read_bytes();files={};parts=[]
 for n,start in enumerate(range(0,len(body),8*1024**2)):
  part=body[start:start+8*1024**2];name=BASE+f'.part{n:03d}';files[name]=part;parts.append(dict(path=name,bytes=len(part),sha256=H(part)))
 index=dict(schema='E52_EXACT_NATIVE_RAW_PARTSET_V1',bytes=len(body),sha256=H(body),parts=parts);files[BASE+'.parts.json']=ENC(index)
 env={**os.environ,'GIT_INDEX_FILE':str(output/'git-index')}
 def command(*a,input=None):return subprocess.check_output(['git',*a],cwd=ROOT,env=env,input=input)
 command('read-tree','--empty')
 for name,b in sorted(files.items()):
  oid=command('hash-object','-w','--stdin',input=b).decode().strip();command('update-index','--add','--cacheinfo','100644,'+oid+','+name)
 tree=command('write-tree').decode().strip();parents=[]
 for a in sorted(actors):parents+=['-p',a]
 data=command('commit-tree',tree,*parents,input=b'Retain exact original native52 actual-water HTTP and genuine full exterior fifteen-primary cold and refusal proofs\n').decode().strip()
 actual=[]
 for p in parts:
  b=git('cat-file','blob',data+':'+p['path']);assert len(b)==p['bytes']and H(b)==p['sha256'];actual.append(b)
 actual=b''.join(actual);assert actual==body and json.loads(git('cat-file','blob',data+':'+BASE+'.parts.json'))==index
 with zipfile.ZipFile(io.BytesIO(actual))as z:
  assert z.testzip()is None and json.loads(z.read('MANIFEST.json'))==mf
  for name,pin in inventory.items():b=z.read(pin['member']);assert len(b)==pin['bytes']and H(b)==pin['sha256']
  for row in api['artifacts']:
   aid=row['id'];b=z.read('original-http/'+str(aid)+'.zip');assert b==original['original-http/'+str(aid)+'.zip'];members=json.loads((http/f'read-{aid}-v2/MEMBERS.json').read_bytes())
   with zipfile.ZipFile(io.BytesIO(b))as original_zip:
    assert original_zip.testzip()is None
    for name,pin in members.items():p=original_zip.read(name);assert len(p)==pin['bytes']and H(p)==pin['sha256']
 for p in http.rglob('*'):
  if p.is_file()and p.name not in{str(r['id'])+'.zip'for r in api['artifacts']}:assert H(p.read_bytes())==inventory['native-http-audit/'+p.relative_to(http).as_posix()]['sha256']
 assert git('rev-parse','HEAD').decode().strip()==actor;command('update-ref',REF,data)
 result=dict(status='ALL_ACTUAL_GIT_PARTS_OUTER_AND_ORIGINAL_HTTP_CRC_AND_MEMBER_SHA_READ_BACK',data_commit=data,ref=REF,index_path=BASE+'.parts.json',bytes=len(body),sha256=H(body),parts=len(parts),original_HTTP_archives=4,original_paths=len(inventory),actual_storage_source=actor,scientific_actor=SCI,actual_independent_reader=READER,all_actual_original_HTTP_members_crc_sha_read_back=True,all_source_and_first_failure_roles_preserved=True,actual_original_water_coupling_qualified=True,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'CUSTODY.json').write_bytes(ENC(result));print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--http',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();retain(a.http,a.output)
