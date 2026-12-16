"""Preserve original four HTTP ZIPs and independent read methods/reports once."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.source import check,git
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode()
SCI='2213abea6633fb591f7e2745def1695195586879';READER='95a3d6ffd41095155c3939327af74de41db8aa5f';LOCAL='8ee6479d10769a9e5e603472ea85518816da8d7e';PRODUCTS='82da218d35e73b9cc868963f9138d8999d715588'
def retain(audit):
 scope=check();api=json.loads((audit/'native-main/API.json').read_bytes());assert api['source']==SCI and api['run']==48386455981 and len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success'for j in api['jobs']);members={'native-main/API.json':ENC(api)};contexts=set();proofs=[]
 for row in api['artifacts']:
  aid=str(row['id']);b=(audit/'native-main'/(aid+'.zip')).read_bytes();assert H(b)==row['digest'].split(':')[1]and len(b)==row['size_in_bytes'];members['native-main/'+aid+'.zip']=b
  report=json.loads((audit/'http-read-v2'/aid/'RESULT.json').read_bytes());assert report['original_scientific_source']==SCI and report['actual_reader_source']==READER and report['original_HTTP_sha256']==H(b)and report['no_downloaded_binary_executed'];contexts.add((report['compiler_sha256'],report['optimization']));proofs.append(report)
  for series in ['http-read-main','http-read-v2']:
   folder=audit/series/aid
   for p in folder.rglob('*'):
    if p.is_file()and'native'not in p.relative_to(folder).parts:members[series+'/'+aid+'/'+p.relative_to(folder).as_posix()]=p.read_bytes()
  for tag in ['HTTP_READ_','HTTP_READ_V2_']:
   for ext in ['stdout','stderr']:
    p=audit/(tag+aid+'.'+ext);members['original-reader-logs/'+p.name]=p.read_bytes()
 assert len(contexts)==4
 for folder in ['tests/nomacro_energy48','app/soil_energy48','integration/nomacro-energy48']:
  for p in(ROOT/folder).glob('*'):
   if p.is_file():members['method-and-contract/'+p.relative_to(ROOT).as_posix()]=p.read_bytes()
 members['method-and-contract/.github/workflows/nomacro-energy48.yml']=(ROOT/'.github/workflows/nomacro-energy48.yml').read_bytes();members['actual-commit/'+SCI+'.commit']=git('cat-file','commit',SCI);members['actual-commit/'+READER+'.commit']=git('cat-file','commit',READER)
 manifest=dict(schema='SWAP5_ENERGY48_ORIGINAL_FOUR_NATIVE_RAW_V1',actual_storage_source=scope['actual_source'],original_scientific_source=SCI,original_scientific_run=48386455981,actual_independent_reader=READER,local_shared_owner_data=LOCAL,accepted_original_native_products=PRODUCTS,contexts=sorted(contexts),failure_and_negative_roles_unchanged=True,first_read_failure='Only the final persisted-report comparison refused integer-versus-JSON-string dictionary keys. Original physics and fresh reports passed; all first-attempt bytes retained. Corrected comparison changes JSON representation only.',compiler_executions=0,model_executions=0,original_periods_repeated=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',files={n:dict(bytes=len(b),sha256=H(b))for n,b in members.items()});members['MANIFEST.json']=ENC(manifest);buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=buf.getvalue();assert len(body)<95*1024**2;path='integration/nomacro-energy48/RAW/ENERGY48_NATIVE_RAW_V1.zip';ref='refs/heads/codex/nomacro-energy48-native-data';first=put_files(scope['actual_source'],{path:body},ref,'Preserve original four native terminal-phase bare owner HTTP and independent scientific evidence');tree=git('rev-parse',first+'^{tree}').decode().strip();data=git('commit-tree',tree,'-p',scope['actual_source'],'-p',LOCAL,'-p',PRODUCTS,'-m','Pin complete original shared-origin local and native evidence ancestry').decode().strip();git('update-ref',ref,data,first);actual=git('cat-file','blob',data+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual))as z:
  assert z.testzip()is None
  for n,pin in manifest['files'].items():b=z.read(n);assert len(b)==pin['bytes']and H(b)==pin['sha256']
  for row in api['artifacts']:
   b=z.read('native-main/'+str(row['id'])+'.zip');assert H(b)==row['digest'].split(':')[1]
   with zipfile.ZipFile(io.BytesIO(b))as original:
    assert original.testzip()is None;inventory=json.loads(z.read('http-read-v2/'+str(row['id'])+'/ORIGINAL_HTTP_MEMBER_INVENTORY.json'))
    for name,pin in inventory.items():v=original.read(name);assert len(v)==pin['bytes']and H(v)==pin['sha256']
 result=dict(data_commit=data,path=path,sha256=H(actual),bytes=len(actual),actual_storage_source=scope['actual_source'],original_scientific_source=SCI,actual_independent_reader=READER,original_HTTPs=len(api['artifacts']),all_actual_Git_CRC_member_hashes_and_all_original_HTTP_members_verified=True,local_shared_owner_data=LOCAL,accepted_original_native_products=PRODUCTS,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);(audit/'NATIVE_RAW_CUSTODY_RESULT.json').write_bytes(ENC(result));print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);a=p.parse_args();retain(a.audit)
