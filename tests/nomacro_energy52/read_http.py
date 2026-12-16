"""Fresh read of genuine E52 HTTP bytes: products, source, full arithmetic and cold."""
import argparse,copy,hashlib,io,json,pathlib,re,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
from tests.nomacro_energy52 import reference,read_owned
from tests.nomacro_energy50.zip_tree import ZipTree
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda o:(json.dumps(o,indent=2)+'\n').encode()
SCI='6dd2bd710172d4166fdbb22cdc13d31d02a06ccb';RUN=48475371107
CORE='53e0f6b2f871a3cdbf2961ebefab2ea743e64009';PARTIAL='06ca21e6279092c55aa0e3b7690be01d2e8fa919'
PINS={'windows-latest':'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','ubuntu-latest':'3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}

def same_science(fresh,original):
 a,b=[json.loads(json.dumps(v,allow_nan=False))for v in [fresh,original]];assert a.pop('actual_reader_source')and b.pop('actual_reader_source')==SCI;assert a==b,'Fresh independent arithmetic differs from actual producer witness'

def read(archive,api_path,artifact_id,output):
 scope=check();api=json.loads(api_path.read_bytes());run=api['run'];assert run['id']==RUN and run['head_sha']==SCI and run['event']=='push'and run['head_branch']=='codex/nomacro-energy52-terminal-transition'and run['status']=='completed'and run['conclusion']=='success'
 assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in api['jobs'])
 row=next(a for a in api['artifacts']if a['id']==artifact_id);assert not row['expired']and row['workflow_run']['id']==RUN and row['workflow_run']['head_sha']==SCI
 match=re.fullmatch(r'ENERGY52-(windows-latest|ubuntu-latest)-(O0|O2)',row['name']);assert match;platform,opt=match.groups();pin=PINS[platform]
 original=archive.read_bytes();assert len(original)==row['size_in_bytes']and'sha256:'+H(original)==row['digest'];output.mkdir(exist_ok=False)
 with zipfile.ZipFile(io.BytesIO(original))as z:
  infos=z.infolist();assert len({i.filename for i in infos})==len(infos);inventory={}
  for info in infos:
   p=pathlib.PurePosixPath(info.filename);assert not p.is_absolute()and'..'not in p.parts and'\\'not in info.filename and':'not in info.filename
   if not info.is_dir():body=z.read(info.filename);inventory[info.filename]=dict(bytes=len(body),sha256=H(body))
  load=lambda p:json.loads(z.read(p));tree=ZipTree(z)
  top=load('RESULT.json');assert top['actual_source']==SCI and top['compiler_sha256']==pin and top['optimization']==opt and top['compile_link_executions']==7 and top['original_numerical_compiles']==top['original_periods_repeated']==top['excluded_pair_actual_selections']==0 and not top['actual_original_water_coupling_qualified']
  source=load('SOURCE.json');assert source['actual_source']==SCI and source['baseline']=='e0536290049a9f48ed593585dab9820666b4675c'and not source['old_owner_HEAD_projected']
  snapshot=load('SOURCE_SNAPSHOT/MANIFEST.json');assert snapshot['actual_source']==SCI
  for path,e in snapshot['files'].items():
   b=z.read('SOURCE_SNAPSHOT/'+path);canonical=git('cat-file','blob',SCI+':'+path);assert len(b)==e['bytes']and H(b)==e['sha256']and H(canonical)==e['canonical_blob_sha256']and b.replace(b'\r\n',b'\n')==canonical
  for path in ['src/process/mod_terminal_explicit_soil52.f90','src/process/mod_partial_phase_soil51.f90','app/soil_energy52/owner.f90','app/soil_energy52/codec.f90','tests/nomacro_energy52/driver.f90','tests/nomacro_energy52/owner_driver.f90','tests/nomacro_energy52/reference.py','tests/nomacro_energy52/read_owned.py','reference/soil-energy08/oracle.py','tests/nomacro_energy33/reference.py','tests/nomacro_energy39/reference.py','tests/nomacro_energy42/reference.py','tests/nomacro_energy48/reference.py','tests/nomacro_energy49/native_words.py','tests/nomacro_energy48/generate_phase_codec.py','app/soil_energy08/protocol.py']:
   assert git('cat-file','blob','HEAD:'+path)==git('cat-file','blob',SCI+':'+path)
  ci=json.loads(git('cat-file','blob',CORE+':integration/nomacro-energy49/RETAINED/NATIVE_PRODUCTS_V1.json'));ce=next(v for v in ci['product_views']if v['compiler_sha256']==pin and v['optimization']==opt);cb=git('cat-file','blob',CORE+':'+ce['path']);assert H(cb)==ce['sha256']
  pi=json.loads(git('cat-file','blob',PARTIAL+':integration/nomacro-energy52/RETAINED/PARTIAL51_PRODUCTS_V1.json'));pe=next(v for v in pi['product_views']if v['compiler_sha256']==pin and v['optimization']==opt);pb=git('cat-file','blob',PARTIAL+':'+pe['path']);assert H(pb)==pe['sha256']
  with zipfile.ZipFile(io.BytesIO(cb))as core,zipfile.ZipFile(io.BytesIO(pb))as partial:
   assert core.testzip()is None and partial.testzip()is None;cv=json.loads(core.read('PRODUCT_VIEW.json'));pv=json.loads(partial.read('PRODUCT_VIEW.json'))
   custody=load('retained/PRODUCT_CUSTODY.json');assert custody['original_view']==cv and custody['index_entry']==ce and custody['actual_recovery_source']==SCI
   pc=load('physics/shared/PARTIAL51_PRODUCT_CUSTODY.json');assert pc['data']==PARTIAL and pc['index_row']==pe and pc['original_view']==pv
   assert partial.read('partial51.o')==z.read('physics/shared/partial51.o')and partial.read('mod_partial_phase_soil51.mod')==z.read('physics/shared/mod_partial_phase_soil51.mod')
   physics=load('physics/BUILD.json');assert physics['actual_source']==SCI and physics['compiler_sha256']==pin and physics['optimization']==opt and physics['compiler_executions']==len(physics['invocations'])==7 and physics['original_numeric_models_recompiled']is False
   expected={'src/process/mod_terminal_explicit_soil52.f90','app/soil_energy52/owner.f90','app/soil_energy52/codec.f90','tests/nomacro_energy52/driver.f90','tests/nomacro_energy52/owner_driver.f90'};seen=[]
   for call in physics['invocations']:
    assert call['returncode']==0;args=call['argv'];assert '-'+opt in args and'-fno-fast-math'in args and'-ffp-contract=off'in args
    if '-c'in args:
     path=args[args.index('-c')+1].replace('\\','/');matches=[p for p in expected if path.endswith('/'+p)];assert len(matches)==1;seen+=matches
   assert set(seen)==expected and len(seen)==5
   for name,record in physics['retained_products'].items():
    if name=='partial51.o':b=partial.read(name);assert record['original_native_partial_product']==pv
    elif'original_application_member'in record:b=core.read('application/'+record['original_application_member'])
    else:b=core.read('support48/'+('words48.o'if name=='words48.o'else'observer43.o'))
    assert H(b)==record['sha256']and b==z.read('physics/shared/'+name);unit=record['unit'];assert git('cat-file','blob','HEAD:'+unit)==git('cat-file','blob',SCI+':'+unit)
   assert len(physics['retained_products'])==11
   for folder,base in [('physics/component','terminal52'),('physics/owned','owner52')]:
    bm=load(folder+'/BUILD.json');assert bm['actual_source']==SCI and bm['compiler_sha256']==pin and bm['optimization']==opt
    for name,sha in bm['objects'].items():assert H(z.read(folder+'/'+name))==sha
    for path,sha in bm['sources'].items():assert H(z.read('SOURCE_SNAPSHOT/'+path))==sha
    for name,sha in{**bm['retained_interfaces'],**bm['produced_interfaces']}.items():assert H(z.read(folder+'/'+name))==sha
    exe=base+('.exe'if platform=='windows-latest'else'');assert H(z.read(folder+'/'+exe))==bm['executable_sha256']
   for name in ['terminal52.o','owner52.o','codec52.o','partial51.o','words48.o','observer.o']:assert z.read('physics/component/'+name)==z.read('physics/owned/'+name)==z.read('physics/shared/'+name)
  contract=z.read('SOURCE_SNAPSHOT/tests/nomacro_energy52/OWNED_STATE_PROSPECTIVE_V1.json');binding=load('owned/CONTEXT_BINDING.json');om=load('physics/owned/BUILD.json')
  assert H(contract)==binding['contract_sha256']and binding['actual_executable_sha256']==om['executable_sha256']and H(contract+bytes.fromhex(om['executable_sha256']))==binding['context_identity']
  component=reference.read(tree/'component',output/'COMPONENT_INDEPENDENT.json');same_science(component,top['component'])
  owner=read_owned.read(tree/'owned',output/'OWNED_INDEPENDENT.json');same_science(owner,top['owner'])
  (output/'MEMBERS.json').write_bytes(ENC(inventory))
 result=dict(status='ALL_GENUINE_NATIVE52_HTTP_CRC_SOURCE_LITERAL_OLD_COMPILER_PRODUCTS_AND_FRESH_100_DIGIT_COMPONENT_OWNER_FULL_ENERGY_REFUSAL_AND_COLD_PASS',artifact_id=artifact_id,artifact_name=row['name'],original_archive_bytes=len(original),original_archive_sha256=H(original),original_scientific_actor=SCI,original_run_id=RUN,actual_reader_source=scope['actual_source'],compiler_sha256=pin,optimization=opt,all_original_HTTP_members_crc_sha_read=True,all_source_snapshots_including_hidden_workflow_present_and_exact=True,all_11_unchanged_core_and_partial_objects_literal_to_original_Git=True,all_new_objects_and_actual_interfaces_exact=True,all_five_new_compile_sources_and_two_links_exact=True,original_core_product_data=CORE,original_partial_product_data=PARTIAL,actual_new_compile_link_calls=7,original_numerical_or_unchanged_partial_compiles=0,original_periods_reexecuted=0,independent_arithmetic_equal_to_actual_producer_witness=True,component_summary={k:v for k,v in component.items()if k!='reports'},owner_summary={k:v for k,v in owner.items()if k!='reports'},downloaded_binaries_executed=False,bulk_extraction=False,compiler_executions=0,model_executions=0,actual_original_water_coupling_qualified=False,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_bytes(ENC(result));print({k:v for k,v in result.items()if k not in['component_summary','owner_summary']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--archive',type=pathlib.Path,required=True);p.add_argument('--api',type=pathlib.Path,required=True);p.add_argument('--artifact-id',type=int,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.archive,a.api,a.artifact_id,a.output)
