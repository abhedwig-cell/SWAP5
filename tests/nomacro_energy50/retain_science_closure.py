"""Compact actual native custody and immutable semantic source dependencies."""
import argparse,hashlib,io,json,pathlib,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check,git,tree,BASE
from tests.nomacro_energy50.retain_native import SCI,RUN,READERS,VERSIONS,LOCAL
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda v:(json.dumps(v,indent=2)+chr(10)).encode()

def retain(audit,raw_pack,output):
 scope=check();output.mkdir(exist_ok=False);custody=json.loads((audit/'NATIVE_RAW_CUSTODY_RESULT.json').read_bytes());raw=custody['data_commit'];path=custody['index_path'];index_body=git('cat-file','blob',raw+':'+path);index=json.loads(index_body);assert index['sha256']==custody['zip_sha256']and index['bytes']==custody['zip_bytes']and custody['all_actual_Git_outer_and_original_nested_HTTP_CRC_and_member_SHA_verified'];rawtree=tree(raw)
 parts={p['path']:dict(git_entry=rawtree[p['path']],bytes=p['bytes'],sha256=p['sha256'])for p in index['parts']};assert len(parts)==custody['parts']and all(p['git_entry'].split()[:2]==['100644','blob']for p in parts.values())
 with zipfile.ZipFile(raw_pack/'ACTUAL_GIT_NATIVE.zip')as z:mf=json.loads(z.read('MANIFEST.json'))
 assert mf['original_scientific_source']==SCI and mf['original_scientific_run']==RUN and mf['actual_independent_readers']=={str(k):v for k,v in READERS.items()}
 old=tree(BASE);science=tree(SCI);current=tree('HEAD');deps={}
 for name,row in science.items():
  if name in old or name.startswith('integration/nomacro-energy50/'):continue
  if name=='tests/nomacro_energy50/retain_primary_v2.py':continue # Operational capture only; never executed as a numerical reader/model.
  assert name.startswith(('tests/nomacro_energy50/','app/soil_energy50/'))or name in['src/process/mod_persistent_phase_soil50.f90','.github/workflows/nomacro-energy50.yml']
  assert current[name]==row;deps[name]=dict(git_entry=row,original_actor=SCI)
 for name,actor in [('tests/nomacro_energy50/zip_tree.py','33536d82a44602aca79387e5d0e4be3f155d3c53'),('tests/nomacro_energy50/read_http.py','7c1c7f41f852255cc2276f9cb93327d9fbd93055'),('tests/nomacro_energy50/read_owned_producer_v2.py','7c1c7f41f852255cc2276f9cb93327d9fbd93055'),('tests/nomacro_energy50/PRODUCER_READER_DERIVATION_V1.json','7c1c7f41f852255cc2276f9cb93327d9fbd93055')]:
  row=tree(actor)[name];assert current[name]==row;deps[name]=dict(git_entry=row,original_actor=actor)
 api=json.loads((audit/'API.json').read_bytes());assert api['source']==SCI and api['run']==RUN and len(api['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in api['jobs'])
 files={'RAW_CUSTODY_RESULT.json':ENC(custody),'RAW_MANIFEST.json':ENC(mf),'RAW_PART_GIT_IDENTITIES.json':ENC(parts),'raw-index/NATIVE.json':index_body,'SCIENTIFIC_DEPENDENCIES.json':ENC(deps),'native-main/API.json':ENC(api),'LOCAL_RAW_CUSTODY_RESULT.json':(audit/'LOCAL_RAW_CUSTODY_RESULT.json').read_bytes()};reports=[]
 for row in api['artifacts']:
  aid=row['id'];root=audit/f'read-{aid}-v{VERSIONS[aid]}';body=(root/'RESULT.json').read_bytes();r=json.loads(body);assert r['actual_reader_source']==READERS[aid]and r['original_scientific_source']==SCI and r['original_HTTP_artifact']==aid and r['original_HTTP_sha256']==row['digest'][7:];assert r['all_original_compiler_products_and_source_bytes_verified']and r['all_original_CRC32_and_member_SHA256_verified']and r['original_independent_parent_witness_bytes_exact']
  files[f'http-read/{aid}/RESULT.json']=body;files[f'http-read/{aid}/ORIGINAL_HTTP_MEMBER_INVENTORY.json']=(root/'ORIGINAL_HTTP_MEMBER_INVENTORY.json').read_bytes();reports.append(dict(artifact=aid,reader=READERS[aid],report_sha256=H(body)))
 for actor in sorted(set(READERS.values())):
  for name in ['tests/nomacro_energy50/read_http.py','tests/nomacro_energy50/zip_tree.py']:
   files['executed-reader/'+actor+'/'+name]=git('cat-file','blob',actor+':'+name)
 closure=dict(schema='SWAP5_ENERGY50_PRIMARY_MASS_NATIVE_SCIENCE_CLOSURE_V1',scientific_source=SCI,original_run=RUN,original_HTTP_readers=READERS,raw_data_commit=raw,raw_data_tree=git('rev-parse',raw+'^{tree}').decode().strip(),raw_parts=len(parts),raw_index=dict(path=path,git_entry=rawtree[path],bytes=len(index_body),sha256=H(index_body),zip_sha256=index['sha256'],zip_bytes=index['bytes']),actual_raw_storage_source=custody['actual_storage_source'],all_raw_bytes_parts_outer_and_original_nested_HTTP_CRC_and_member_SHA_previously_verified=True,local_original_application_data=LOCAL,original_read_reports=reports,semantic_source_dependencies=len(deps),old_producer_binding_refusal_preserved=True,original_B1_and_default_literal=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_calls=0,model_calls=0,excluded_pair_actual_selections=0)
 files['CLOSURE.json']=ENC(closure);mf2=dict(schema='SWAP5_ENERGY50_COMPACT_SCIENCE_CLOSURE_V1',actual_storage_source=scope['actual_source'],files={n:dict(bytes=len(b),sha256=H(b))for n,b in files.items()});files['MANIFEST.json']=ENC(mf2);buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for n,b in sorted(files.items()):z.writestr(n,b)
 body=buf.getvalue();path='integration/nomacro-energy50/AUDIT/ENERGY50_SCIENCE_CLOSURE_V1.zip';ref='refs/heads/codex/nomacro-energy50-science-closure-data';first=put_files(scope['actual_source'],{path:body},ref,'Retain actual primary mass native energy qualification custody without model replay');args=['commit-tree',git('rev-parse',first+'^{tree}').decode().strip(),'-p',scope['actual_source'],'-p',raw];data=git(*args,'-m','Pin complete genuine native primary mass scientific closure and semantic source identities').decode().strip();git('update-ref',ref,data,first);actual=git('cat-file','blob',data+':'+path);assert actual==body;z=zipfile.ZipFile(io.BytesIO(actual));assert z.testzip()is None
 for name,b in files.items():assert z.read(name)==b
 result=dict(data_commit=data,path=path,bytes=len(actual),sha256=H(actual),actual_storage_source=scope['actual_source'],raw_data=raw,raw_parts=len(parts),all_actual_compact_Git_CRC_and_member_SHA_verified=True,semantic_source_dependencies=len(deps),original_HTTP_readers=READERS,all_original_scientific_and_first_refusal_roles_unchanged=True,compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(audit/'SCIENCE_CLOSURE_CUSTODY_RESULT.json').write_bytes(ENC(result));print(result);return result

if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in['audit','raw-pack','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();retain(a.audit,a.raw_pack,a.output)
