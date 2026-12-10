"""Read original HTTP native artifacts independently; never execute their binaries."""
import argparse,hashlib,io,json,pathlib,sys,zlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50 import source,reference,read_owned_producer_v2 as read_owned,read_application_primary_v2 as read_application,qualify_native_primary_v2 as qualify_application
from tests.nomacro_energy50.zip_tree import ZipTree
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode()
SCI='52d36011d2e02e8df514588732efc8d50a383f73';RUN=48440871947;PRODUCTS='53e0f6b2f871a3cdbf2961ebefab2ea743e64009'
def same_report(actual,original,ignore):
 a={k:v for k,v in actual.items()if k not in ignore};b={k:v for k,v in original.items()if k not in ignore}
 assert json.loads(json.dumps(a))==json.loads(json.dumps(b)),('Independent original report disagreement',a.get('status'))
def read(artifact,output,prior_read=None):
 scope=source.check();api=json.loads((artifact.parent/'API.json').read_bytes());aid=int(artifact.stem);meta=next(r for r in api['artifacts']if r['id']==aid);assert api['source']==SCI and api['run']==RUN and len(api['jobs'])==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in api['jobs']);assert meta['workflow_run']['head_sha']==SCI and meta['workflow_run']['id']==RUN
 h=hashlib.sha256();n=0
 with artifact.open('rb')as f:
  for b in iter(lambda:f.read(8*1024**2),b''):h.update(b);n+=len(b)
 assert h.hexdigest()==meta['digest'][7:]and n==meta['size_in_bytes'];output.mkdir(exist_ok=False);inventory={}
 (output/'BEFORE_READ.json').write_bytes(ENC(dict(actual_reader_source=scope['actual_source'],original_scientific_source=SCI,original_HTTP_id=aid,original_HTTP_sha256=h.hexdigest(),original_bytes=n,downloaded_binary_executions=0)))
 original_archive=zipfile.ZipFile(artifact);native=ZipTree(original_archive)
 with zipfile.ZipFile(artifact)as z:
  for info in z.infolist():
   if info.is_dir():continue
   rel=pathlib.PurePosixPath(info.filename);assert not rel.is_absolute()and'..'not in rel.parts and'\\'not in info.filename and':'not in info.filename and info.external_attr>>16&0o170000!=0o120000
   assert info.filename not in inventory;sha=hashlib.sha256();crc=0;size=0
   with z.open(info)as f:
    for b in iter(lambda:f.read(8*1024**2),b''):sha.update(b);crc=zlib.crc32(b,crc);size+=len(b)
   assert size==info.file_size and crc==info.CRC;inventory[info.filename]=dict(bytes=size,sha256=sha.hexdigest(),original_CRC32=crc)
 (output/'ORIGINAL_HTTP_MEMBER_INVENTORY.json').write_bytes(ENC(inventory));original=json.loads((native/'RESULT.json').read_bytes());assert original['actual_source']==SCI and original['status']=='CURRENT_NATIVE50_CONSERVATIVE_PRIMARY_PHASE_MASS_COMPONENT_OWNER_ACTUAL_ORIGINAL_WATER_FULL_ENERGY_COLD_AND_REAL_REFUSAL_PASS_BOUNDED';assert original['compile_link_executions']==14 and original['original_numerical_compiles']==original['original_periods_repeated']==0
 sourceproof=json.loads((native/'SOURCE.json').read_bytes());assert sourceproof['actual_source']==SCI and sourceproof['actual_tree']==source.git('rev-parse',SCI+'^{tree}').decode().strip()
 index=json.loads(source.git('cat-file','blob',PRODUCTS+':integration/nomacro-energy49/RETAINED/NATIVE_PRODUCTS_V1.json'));viewrow=next(r for r in index['product_views']if r['compiler_sha256']==original['compiler_sha256']and r['optimization']==original['optimization']);body=source.git('cat-file','blob',PRODUCTS+':'+viewrow['path']);assert H(body)==viewrow['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip()is None;view=json.loads(z.read('PRODUCT_VIEW.json'));accepted_app=json.loads(z.read('application/BUILD.json'))
 physics=json.loads((native/'physics/BUILD.json').read_bytes());app=json.loads((native/'application-build/BUILD.json').read_bytes());assert physics['original_product_view']==view and app['original_BUILD']==accepted_app
 for bm,folder,calls in [(physics,native/'physics/shared',8),(app,native/'application-build',6)]:
  assert bm['actual_source']==SCI and bm['compiler_sha256']==original['compiler_sha256']and bm['optimization']==original['optimization']and bm['compiler_executions']==calls and len(bm['invocations'])==calls and all(r['returncode']==0 for r in bm['invocations'])
  for name,pin in bm['objects'].items():assert H((folder/name).read_bytes())==pin
  for unit,pin in bm['sources'].items():
   b=source.git('cat-file','blob',SCI+':'+unit);assert pin in[H(b),H(b.replace(b'\n',b'\r\n'))]
   assert source.git('cat-file','blob','HEAD:'+unit)==b,('Changed affected qualification source',unit)
 interface_products=[]
 for name,pin in app['retained_interfaces'].items():
  actual=(native/'application-build'/name).read_bytes();sha=H(actual)
  if sha==pin:role='RETAINED_BEFORE_COMPILE_AND_FINAL_BYTES_EXACT'
  else:
   assert name=='mod_energy14_original_temperature.mod';assert pin==H(z.read('application/'+name));role='DECLARED_RETAINED_BEFORE_COMPILE_THEN_PRODUCED_BY_CURRENT_ORIGINAL_TEMPERATURE_CALLER'
   assert b'module mod_energy14_original_temperature'in(native/'application-build/original_temperature50v2.f90').read_bytes().lower()
  interface_products.append(dict(name=name,original_before_compile_sha256=pin,actual_final_sha256=sha,role=role))
 new_mods=[p for p in(native/'application-build').glob('*.mod')if p.name not in app['retained_interfaces']];assert[n.name for n in new_mods]==['mod_primary_phase_energy50_v2.mod']
 for p in new_mods:interface_products.append(dict(name=p.name,actual_final_sha256=H(p.read_bytes()),role='ACTUALLY_PRODUCED_BY_CURRENT_RUNTIME_UNIT'))
 for name,row in physics['retained_products'].items():
  actual=(native/'physics/shared'/name).read_bytes();assert H(actual)==row['sha256']
  if 'original_application_member'in row:assert actual==z.read('application/'+row['original_application_member']);actor=row['original_application_source']
  else:assert name in['words48.o','observer.o'];member='words48.o'if name=='words48.o'else'observer43.o';assert actual==z.read('support48/'+member);actor=row['actual_original_compilation_source']
  assert source.git('cat-file','blob',actor+':'+row['unit'])==source.git('cat-file','blob',SCI+':'+row['unit'])
 for name in['persistent50.o','owner50v2.o','phase_codec50.o','codec50v2.o','words48.o','observer.o']:assert(native/'application-build'/name).read_bytes()==(native/'physics/owned'/name).read_bytes()
 for name,pin in app['generated'].items():assert H((native/'application-build'/name).read_bytes())==pin
 for name in app['runtime_sources']:
  b=source.git('cat-file','blob',SCI+':'+name);assert app['runtime_sources'][name]in[H(b),H(b.replace(b'\n',b'\r\n'))];assert b==source.git('cat-file','blob','HEAD:'+name)
 for label,filename in [('component','persistent50'),('owned','owner50-v2')]:
  folder=native/'physics'/label;bm=json.loads((folder/'BUILD.json').read_bytes());assert bm['actual_source']==SCI
  for name,pin in bm['objects'].items():assert H((folder/name).read_bytes())==pin
  exe=folder/(filename+('.exe'if original['compiler_sha256'].startswith('863582')else''));assert H(exe.read_bytes())==bm['executable_sha256']
 for name,pin in accepted_app['objects'].items():
  if name in{'runtime47.o','macropore.o','swap.o','swap_main.o','original_temperature47.o'}:continue
  assert (native/'application-build'/name).read_bytes()==z.read('application/'+name)
 for name,old in [('words48.o','words48.o'),('observer.o','observer43.o')]:assert(native/'physics/shared'/name).read_bytes()==z.read('support48/'+old)
 if prior_read is None:component=reference.read(native/'component',output/'FRESH_COMPONENT_INDEPENDENT.json')
 else:
  prior=json.loads((prior_read/'BEFORE_READ.json').read_bytes());assert prior['original_scientific_source']==SCI and prior['original_HTTP_id']==aid and prior['original_HTTP_sha256']==meta['digest'][7:]
  assert json.loads((prior_read/'ORIGINAL_HTTP_MEMBER_INVENTORY.json').read_bytes())==inventory
  component=json.loads((prior_read/'FRESH_COMPONENT_INDEPENDENT.json').read_bytes());actor=component['actual_reader_source'];assert actor==prior['actual_reader_source']
  for unit in['tests/nomacro_energy50/reference.py','tests/nomacro_energy50/CASES_PROSPECTIVE_V1.json','tests/nomacro_energy33/reference.py','tests/nomacro_energy42/reference.py','tests/nomacro_energy48/reference.py']:assert source.git('cat-file','blob',actor+':'+unit)==source.git('cat-file','blob','HEAD:'+unit)
  (output/'FRESH_COMPONENT_INDEPENDENT.json').write_bytes((prior_read/'FRESH_COMPONENT_INDEPENDENT.json').read_bytes())
 same_report(component,json.loads((native/'COMPONENT_INDEPENDENT.json').read_bytes()),{'actual_reader_source'})
 owned=read_owned.read(native/'owned',output/'FRESH_OWNED_INDEPENDENT.json');same_report(owned,json.loads((native/'OWNED_INDEPENDENT.json').read_bytes()),{'actual_reader_source'})
 energy=read_application.inspect(native/'full',output/'FRESH_FULL_INDEPENDENT.json');same_report(energy,json.loads((native/'FULL_INDEPENDENT.json').read_bytes()),{'actual_reader_source','read_seconds','parent_witness_path'})
 cold=qualify_application.qualify(native/'full',native/'cold',output/'FRESH_FULL_INDEPENDENT.json',output/'FRESH_FULL_COLD_REFUSAL.json');same_report(cold,json.loads((native/'FULL_COLD_REFUSAL.json').read_bytes()),{'actual_reader_source','original_hot_independent_reader','hot_independent_report_sha256'})
 assert (output/'FRESH_FULL_INDEPENDENT_PARENT_WITNESS.jsonl').read_bytes()==(native/'FULL_INDEPENDENT_PARENT_WITNESS.jsonl').read_bytes()
 assert source.git('rev-parse','HEAD').decode().strip()==scope['actual_source'];result=dict(status='ORIGINAL_NATIVE_HTTP_ALL_CRC_SHA_CURRENT_COMPILER_PRODUCTS_AND_FRESH_100_DIGIT_COMPONENT_OWNER_ACTUAL_WATER_FULL_ENERGY_COLD_REFUSAL_PASS',actual_reader_source=scope['actual_source'],original_scientific_source=SCI,original_run=RUN,original_HTTP_artifact=aid,original_HTTP_sha256=meta['digest'][7:],original_HTTP_bytes=meta['size_in_bytes'],original_regular_members=len(inventory),compiler_sha256=original['compiler_sha256'],optimization=original['optimization'],actual_compile_link_executions=14,original_numerical_compiles=0,original_periods_repeated=0,all_original_compiler_products_and_source_bytes_verified=True,all_original_CRC32_and_member_SHA256_verified=True,fresh_component=component,actual_component_reader=component['actual_reader_source'],original_completed_component_read_reused=prior_read is not None,fresh_owner=owned,fresh_actual_water_energy=energy,fresh_full_native_cold_refusal=cold,complete_original_phase_caches_preserved=True,fresh_final_owned_cold_words_verified=True,original_HTTP_read_directly_without_bulk_extraction=True,actual_final_interface_product_classification=interface_products,original_retained_interface_pins_are_explicit_before_compile_snapshot=True,original_independent_parent_witness_bytes_exact=True,downloaded_binary_executions=0,compiler_calls=0,model_calls=0,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0);(output/'RESULT.json').write_bytes(ENC(result));print({k:v for k,v in result.items()if not k.startswith('fresh_')and k!='actual_final_interface_product_classification'});original_archive.close();return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--artifact',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--prior-read',type=pathlib.Path);a=p.parse_args();read(a.artifact,a.output,a.prior_read)
