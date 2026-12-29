"""Read original HTTP native artifacts independently; never execute their binaries."""
import argparse,hashlib,io,json,pathlib,sys,zlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49 import source,reference,cache_fixture,read_owned,read_application,qualify_application
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode()
SCI='f9bdb9d8fdd18deda2f489cbde9fe2e4febd687e';RUN=48412084445;PRODUCTS='53e0f6b2f871a3cdbf2961ebefab2ea743e64009'
def same_report(actual,original,ignore):
 a={k:v for k,v in actual.items()if k not in ignore};b={k:v for k,v in original.items()if k not in ignore}
 assert json.loads(json.dumps(a))==json.loads(json.dumps(b)),('Independent original report disagreement',a.get('status'))
def read(artifact,output):
 scope=source.check();api=json.loads((artifact.parent/'API.json').read_bytes());aid=int(artifact.stem);meta=next(r for r in api['artifacts']if r['id']==aid);assert api['source']==SCI and api['run']==RUN and len(api['jobs'])==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in api['jobs']);assert meta['workflow_run']['head_sha']==SCI and meta['workflow_run']['id']==RUN
 h=hashlib.sha256();n=0
 with artifact.open('rb')as f:
  for b in iter(lambda:f.read(8*1024**2),b''):h.update(b);n+=len(b)
 assert h.hexdigest()==meta['digest'][7:]and n==meta['size_in_bytes'];output.mkdir(exist_ok=False);native=output/'native';native.mkdir();inventory={}
 (output/'BEFORE_READ.json').write_bytes(ENC(dict(actual_reader_source=scope['actual_source'],original_scientific_source=SCI,original_HTTP_id=aid,original_HTTP_sha256=h.hexdigest(),original_bytes=n,downloaded_binary_executions=0)))
 with zipfile.ZipFile(artifact)as z:
  for info in z.infolist():
   if info.is_dir():continue
   rel=pathlib.PurePosixPath(info.filename);assert not rel.is_absolute()and'..'not in rel.parts and'\\'not in info.filename and':'not in info.filename and info.external_attr>>16&0o170000!=0o120000
   p=native/rel;assert p.resolve().is_relative_to(native.resolve());p.parent.mkdir(parents=True,exist_ok=True);sha=hashlib.sha256();crc=0;size=0
   with z.open(info)as f,p.open('xb')as target:
    for b in iter(lambda:f.read(8*1024**2),b''):target.write(b);sha.update(b);crc=zlib.crc32(b,crc);size+=len(b)
   assert size==info.file_size and crc==info.CRC;inventory[info.filename]=dict(bytes=size,sha256=sha.hexdigest(),original_CRC32=crc)
 (output/'ORIGINAL_HTTP_MEMBER_INVENTORY.json').write_bytes(ENC(inventory));original=json.loads((native/'RESULT.json').read_bytes());assert original['actual_source']==SCI and original['status']=='CURRENT_NATIVE49_INTERNAL_RECEIVER_COMPONENT_OWNER_ACTUAL_ORIGINAL_WATER_FULL_ENERGY_COLD_AND_REAL_REFUSAL_PASS_BOUNDED';assert original['compile_link_executions']==14 and original['original_numerical_compiles']==original['original_periods_repeated']==0
 sourceproof=json.loads((native/'SOURCE.json').read_bytes());assert sourceproof['actual_source']==SCI and sourceproof['actual_tree']==source.git('rev-parse',SCI+'^{tree}').decode().strip()
 index=json.loads(source.git('cat-file','blob',PRODUCTS+':integration/nomacro-energy49/RETAINED/NATIVE_PRODUCTS_V1.json'));viewrow=next(r for r in index['product_views']if r['compiler_sha256']==original['compiler_sha256']and r['optimization']==original['optimization']);body=source.git('cat-file','blob',PRODUCTS+':'+viewrow['path']);assert H(body)==viewrow['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip()is None;view=json.loads(z.read('PRODUCT_VIEW.json'));accepted_app=json.loads(z.read('application/BUILD.json'))
 physics=json.loads((native/'physics/BUILD.json').read_bytes());app=json.loads((native/'application-build/BUILD.json').read_bytes());assert physics['original_product_view']==view and app['original_BUILD']==accepted_app
 for bm,folder,calls in [(physics,native/'physics/shared',8),(app,native/'application-build',6)]:
  assert bm['actual_source']==SCI and bm['compiler_sha256']==original['compiler_sha256']and bm['optimization']==original['optimization']and bm['compiler_executions']==calls and len(bm['invocations'])==calls and all(r['returncode']==0 for r in bm['invocations'])
  for name,pin in bm['objects'].items():assert H((folder/name).read_bytes())==pin
  for unit,pin in bm['sources'].items():
   b=source.git('cat-file','blob',SCI+':'+unit);assert pin in[H(b),H(b.replace(b'\n',b'\r\n'))]
   assert source.git('cat-file','blob','HEAD:'+unit)==b,('Changed affected qualification source',unit)
 for label,filename in [('component','terminal49'),('owned','owner49')]:
  folder=native/'physics'/label;bm=json.loads((folder/'BUILD.json').read_bytes());assert bm['actual_source']==SCI
  for name,pin in bm['objects'].items():assert H((folder/name).read_bytes())==pin
  exe=folder/(filename+('.exe'if original['compiler_sha256'].startswith('863582')else''));assert H(exe.read_bytes())==bm['executable_sha256']
 for name,pin in accepted_app['objects'].items():
  if name in{'runtime47.o','macropore.o','swap.o','swap_main.o','original_temperature47.o'}:continue
  assert (native/'application-build'/name).read_bytes()==z.read('application/'+name)
 for name,old in [('words48.o','words48.o'),('observer.o','observer43.o')]:assert(native/'physics/shared'/name).read_bytes()==z.read('support48/'+old)
 component=reference.read(native/'component',output/'FRESH_COMPONENT_INDEPENDENT.json');same_report(component,json.loads((native/'COMPONENT_INDEPENDENT.json').read_bytes()),{'actual_reader_source'})
 cache_fixture.fixture(native/'component',output/'FRESH_CACHE_FIXTURE')
 for case in [1,2]:
  name=f'CACHE49-{case}.bin';assert(output/'FRESH_CACHE_FIXTURE'/name).read_bytes()==(native/'cache-fixture'/name).read_bytes();assert(native/f'cache-proof/CACHE49-{case}-GNU.bin').read_bytes()==(output/f'FRESH_CACHE_FIXTURE/ORIGINAL49-{case}-GNU.bin').read_bytes()
 cacheproof=json.loads((native/'cache-proof/EXECUTION.json').read_bytes());assert cacheproof['status']=='ALL_COMPLETE_ORIGINAL_GNU_BYTES_AND_CANONICAL_WORDS_EXACT_NO_MODEL_CALLS'and cacheproof['model_calls']==0
 owned=read_owned.read(native/'owned',native/'component',output/'FRESH_CACHE_FIXTURE',output/'FRESH_OWNED_INDEPENDENT.json');same_report(owned,json.loads((native/'OWNED_INDEPENDENT.json').read_bytes()),{'actual_reader_source'})
 final=json.loads((native/'final-cold/EXECUTION.json').read_bytes());assert final['actual_source']==final['actual_build_source']==SCI and final['returncode']==0 and final['model_calls']==0 and final['status']=='FRESH_FINAL_OWNED_WORDS_EXACT_WITHOUT_MODEL_CALLS';assert(native/'final-cold/BARE_FRESH_ROUNDTRIP.bin').read_bytes()==(native/'owned/continuous/BARE_DIRECT.bin').read_bytes()
 energy=read_application.inspect(native/'full',output/'FRESH_FULL_INDEPENDENT.json');same_report(energy,json.loads((native/'FULL_INDEPENDENT.json').read_bytes()),{'actual_reader_source','read_seconds'})
 cold=qualify_application.qualify(native/'full',native/'cold',output/'FRESH_FULL_INDEPENDENT.json',output/'FRESH_FULL_COLD_REFUSAL.json');same_report(cold,json.loads((native/'FULL_COLD_REFUSAL.json').read_bytes()),{'actual_reader_source','original_hot_independent_reader','hot_independent_report_sha256'})
 assert source.git('rev-parse','HEAD').decode().strip()==scope['actual_source'];result=dict(status='ORIGINAL_NATIVE_HTTP_ALL_CRC_SHA_CURRENT_COMPILER_PRODUCTS_AND_FRESH_100_DIGIT_COMPONENT_OWNER_ACTUAL_WATER_FULL_ENERGY_COLD_REFUSAL_PASS',actual_reader_source=scope['actual_source'],original_scientific_source=SCI,original_run=RUN,original_HTTP_artifact=aid,original_HTTP_sha256=meta['digest'][7:],original_HTTP_bytes=meta['size_in_bytes'],original_regular_members=len(inventory),compiler_sha256=original['compiler_sha256'],optimization=original['optimization'],actual_compile_link_executions=14,original_numerical_compiles=0,original_periods_repeated=0,all_original_compiler_products_and_source_bytes_verified=True,all_original_CRC32_and_member_SHA256_verified=True,fresh_component=component,fresh_owner=owned,fresh_actual_water_energy=energy,fresh_full_native_cold_refusal=cold,complete_original_phase_caches_preserved=True,fresh_final_owned_cold_words_verified=True,downloaded_binary_executions=0,compiler_calls=0,model_calls=0,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0);(output/'RESULT.json').write_bytes(ENC(result));print({k:v for k,v in result.items()if not k.startswith('fresh_')});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--artifact',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.artifact,a.output)
