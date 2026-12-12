"""Fresh original HTTP source/product/arithmetic custody; never execute ZIP programs."""
import argparse,hashlib,io,json,pathlib,re,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
from tests.nomacro_energy52 import read_application
from tests.nomacro_energy50.zip_tree import ZipTree
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda o:(json.dumps(o,indent=2,ensure_ascii=True)+'\n').encode()
SCI='5a6cca5101a367dc150415be4cdf028b88e595eb';RUN=48485194124
CORE='53e0f6b2f871a3cdbf2961ebefab2ea743e64009';PARTIAL='06ca21e6279092c55aa0e3b7690be01d2e8fa919';TRANSITION='86a32800548082f0a815d072ce83fcea112724d5'
PINS={'windows-latest':'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','ubuntu-latest':'3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
class OriginalZipTree(ZipTree):
 def __truediv__(self,name):return OriginalZipTree(self.archive,(self.path/pathlib.PurePosixPath(name)).as_posix())
 def exists(self):
  name=self.path.as_posix();return name in self.archive.namelist()or any(n.startswith(name+'/')for n in self.archive.namelist())
def same_science(fresh,original):
 a,b=[json.loads(json.dumps(v,allow_nan=False))for v in [fresh,original]];assert a.pop('actual_reader_source')and b.pop('actual_reader_source')==SCI;assert a==b
def view(data,index,pin,opt):
 ix=json.loads(git('cat-file','blob',data+':'+index));row=next(v for v in ix['product_views']if v['compiler_sha256']==pin and v['optimization']==opt);b=git('cat-file','blob',data+':'+row['path']);assert len(b)==row['bytes']and H(b)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip()is None;return row,z,json.loads(z.read('PRODUCT_VIEW.json'))
def read(archive,api_path,artifact_id,output):
 scope=check();api=json.loads(api_path.read_bytes());run=api['run'];assert run['id']==RUN and run['head_sha']==SCI and run['event']=='push'and run['head_branch']=='codex/nomacro-energy52-terminal-transition'and run['status']=='completed'and run['conclusion']=='success'
 assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed'and j['conclusion']=='success'for j in api['jobs'])
 row=next(a for a in api['artifacts']if a['id']==artifact_id);assert not row['expired']and row['workflow_run']['id']==RUN and row['workflow_run']['head_sha']==SCI
 match=re.fullmatch(r'ENERGY52-APPLICATION-(windows-latest|ubuntu-latest)-(O0|O2)',row['name']);assert match;platform,opt=match.groups();pin=PINS[platform]
 original=archive.read_bytes();assert len(original)==row['size_in_bytes']and'sha256:'+H(original)==row['digest'];output.mkdir(exist_ok=False)
 with zipfile.ZipFile(io.BytesIO(original))as z:
  infos=z.infolist();assert len({i.filename for i in infos})==len(infos);inventory={}
  for info in infos:
   p=pathlib.PurePosixPath(info.filename);assert not p.is_absolute()and'..'not in p.parts and'\\'not in info.filename and':'not in info.filename
   if not info.is_dir():body=z.read(info.filename);inventory[info.filename]=dict(bytes=len(body),sha256=H(body))
  load=lambda p:json.loads(z.read(p));tree=OriginalZipTree(z);top=load('RESULT.json')
  assert top['actual_source']==SCI and top['compiler_sha256']==pin and top['optimization']==opt and top['compile_link_executions']==6 and top['original_numerical_compiles']==top['original_periods_repeated']==top['unchanged_terminal_owner_codec_compiles']==top['unchanged_component_owner_model_reexecutions']==top['excluded_pair_actual_selections']==0
  source=load('SOURCE.json');assert source['actual_source']==SCI and source['baseline']=='91a05dcf47b9b12301f066f0843cd722056e4cb1'and not source['old_owner_HEAD_projected']
  snapshot=load('SOURCE_SNAPSHOT/MANIFEST.json');assert snapshot['actual_source']==SCI
  for path,e in snapshot['files'].items():
   b=z.read('SOURCE_SNAPSHOT/'+path);canonical=git('cat-file','blob',SCI+':'+path);assert len(b)==e['bytes']and H(b)==e['sha256']and H(canonical)==e['canonical_blob_sha256']and b.replace(b'\r\n',b'\n')==canonical
  assert '.github/workflows/nomacro-energy52.yml'in snapshot['files']
  dependencies=['src/process/mod_terminal_explicit_soil52.f90','src/process/mod_partial_phase_soil51.f90','app/soil_energy52/owner.f90','app/soil_energy52/codec.f90','app/soil_energy52/runtime.f90','tests/nomacro_energy52/read_application.py','tests/nomacro_energy52/native_words.py','tests/nomacro_energy52/application.py','reference/soil-energy08/oracle.py','tests/nomacro_energy33/reference.py','tests/nomacro_energy39/reference.py','tests/nomacro_energy45/reference.py','tests/nomacro_energy48/reference.py','tests/nomacro_energy49/native_words.py','tests/nomacro_energy48/generate_phase_codec.py','app/soil_energy08/protocol.py']
  for p in dependencies:assert git('cat-file','blob','HEAD:'+p)==git('cat-file','blob',SCI+':'+p)
  ce,core,cv=view(CORE,'integration/nomacro-energy49/RETAINED/NATIVE_PRODUCTS_V1.json',pin,opt);pe,partial,pv=view(PARTIAL,'integration/nomacro-energy52/RETAINED/PARTIAL51_PRODUCTS_V1.json',pin,opt);te,terminal,tv=view(TRANSITION,'integration/nomacro-energy52/RETAINED/TRANSITION52_PRODUCTS_V1.json',pin,opt)
  custody=load('retained/PRODUCT_CUSTODY.json');assert custody['original_view']==cv and custody['index_entry']==ce and custody['actual_recovery_source']==SCI
  om=load('owned-products/BUILD.json');assert om['status']=='RECOVERED_COMPOSITE_PRODUCTS_NOT_A_NEW_COMPILATION'and om['actual_recovery_source']==om['actual_source']==SCI and om['compiler_executions']==om['model_executions']==0 and len(om['objects'])==6
  am=load('application-build/BUILD.json');old=am['original_BUILD'];assert old==json.loads(core.read('application/BUILD.json'))and am['original_owned_BUILD']==om
  assert am['actual_source']==SCI and am['compiler_sha256']==pin and am['optimization']==opt and am['compiler_executions']==len(am['invocations'])==6 and len(am['objects'])==101
  excluded={'runtime47.o','macropore.o','swap.o','swap_main.o','original_temperature47.o'};assert len(set(old['objects'])-excluded)==90
  for name in set(old['objects'])-excluded:assert H(z.read('application-build/'+name))==old['objects'][name]and z.read('application-build/'+name)==core.read('application/'+name)
  for name,sha in {**om['objects'],**om['retained_interfaces']}.items():
   body=z.read('owned-products/'+name);assert H(body)==sha
   if name in tv['selected_original_members']:expected=terminal.read(name);origin=om['original_product_custody'][name];assert origin['data']==TRANSITION and origin['actual_compilation_source']==tv['original_source']
   elif name in pv['selected_original_members']:expected=partial.read(name);origin=om['original_product_custody'][name];assert origin['data']==PARTIAL and origin['actual_compilation_source']==pv['original_source']
   else:expected=core.read('support48/'+('observer43.o'if name=='observer.o'else name));assert om['original_product_custody'][name]['data']==CORE
   assert body==expected
   if name.endswith('.o'):assert z.read('application-build/'+name)==body
  assert len(am['reused_objects'])==96
  for name,sha in am['objects'].items():assert H(z.read('application-build/'+name))==sha
  retained_source_locations=[]
  for path,sha in am['sources'].items():
   member='SOURCE_SNAPSHOT/'+path
   if member in inventory:assert H(z.read(member))==sha
   else:
    # This unchanged E51 dependency was deliberately outside the E52 snapshot.
    # Read its real retained source bytes; never add a fictional HTTP member.
    assert path=='src/process/mod_partial_phase_soil51.f90'
    original_source=partial.read('original/'+path);assert H(original_source)==sha
    assert original_source.replace(b'\r\n',b'\n')==git('cat-file','blob',SCI+':'+path)==git('cat-file','blob',pv['original_source']+':'+path)
    retained_source_locations.append(dict(path=path,actual_storage='ACCEPTED_ORIGINAL_PARTIAL_PRODUCT_GIT_ZIP_MEMBER',data=PARTIAL,archive=pe['path'],member='original/'+path,sha256=sha,original_HTTP_source_snapshot_member_present=False))
  for name,sha in am['retained_interfaces'].items():assert H(z.read('application-build/'+name))==sha
  for name,v in am['actual_produced_interfaces'].items():assert H(z.read('application-build/'+name))==v['sha256']and v['actual_compilation_source']==SCI
  newunits=['runtime52','macropore','swap','swap_main','original_temperature52'];compiled=[];linked=0
  for index,call in enumerate(am['invocations']):
   assert call['returncode']==0;args=call['argv'];label=newunits[index]if index<5 else'link';assert H(z.read('application-build/'+label+'.stdout'))==call['stdout_sha256']and H(z.read('application-build/'+label+'.stderr'))==call['stderr_sha256']
   if '-c'in args:
    assert '-'+opt in args and'-ffp-contract=off'in args;path=args[args.index('-c')+1].replace('\\','/');name=pathlib.PurePosixPath(path).name;compiled.append(name)
    assert name in ['runtime.f90','macropore.f90','swap.f90','swap_main.f90','original_temperature52.f90']
   else:linked+=1;assert len([a for a in args if a.endswith('.o')])==101
  assert compiled==['runtime.f90','macropore.f90','swap.f90','swap_main.f90','original_temperature52.f90']and linked==1
  mapping={'mod_warm_bare_energy47':'mod_transition_energy52','S5EW4701':'S5EW5201','ENERGY47_ACTUAL_WATER_WARM_BARE_ATMOSPHERE_V1':'ENERGY52_ACTUAL_WATER_PARTIAL_TERMINAL_BARE_V1'}
  for n in ['seed','snow','route','finish','pending_native_probe','native','precheck_native','step','contact','top_donor','solve','skin']:mapping[n+'47']=n+'52'
  reverse={v:k for k,v in mapping.items()};prep=am['prepared52']
  for oldname,c in prep['caller_changes'].items():
   name=oldname.replace('original_temperature47','original_temperature52');actual=z.read('application-build/'+name);assert H(actual)==am['generated'][name]and actual==z.read('scenario/emitted/'+name);s=actual.decode()
   for a,b in reversed(c['anchored_edits']):assert s.count(b)==1;s=s.replace(b,a,1)
   inverse=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:reverse.get(m[0],m[0]),s).encode();assert inverse==core.read('application/'+oldname)and H(inverse)==c['original_sha256']
  inputs={n.removeprefix('scenario/case/'):v['sha256']for n,v in inventory.items()if n.startswith('scenario/case/')};assert inputs==am['input_inventory']==load('full/BINDING.json')['inputs']
  for name,sha in inputs.items():
   new=z.read('scenario/case/'+name);assert new==z.read('application-build/producer-case/'+name);before=core.read('application/producer-case/'+name)
   if name=='swap.swp':
    m=re.search(rb'(?m)^([ \t]*SNOWINCO[ \t]*=[ \t]*)[^!\r\n]+',before);assert new==before[:m.start()]+m[1]+b'0.2 '+before[m.end():]
   elif name=='283.met':
    inverse=new
    assert len(prep['met_fragments'])==2
    for fragment in reversed(prep['met_fragments']):assert inverse.count(fragment['new'].encode())==1;inverse=inverse.replace(fragment['new'].encode(),fragment['old'].encode(),1)
    assert inverse==before
   else:assert new==before
  for path,sha in am['runtime_sources'].items():
   canonical=git('cat-file','blob',SCI+':'+path);assert sha in [H(canonical),H(canonical.replace(b'\n',b'\r\n'))]
  exe='.exe'if platform=='windows-latest'else'';lib='.dll'if platform=='windows-latest'else'.so'
  assert H(z.read('application-build/energy52-donor'+exe))==am['donor_sha256']and H(z.read('application-build/day_kernel'+exe))==am['kernel_sha256']and H(z.read('application-build/restart_publish'+lib))==am['restart_publisher']['library_sha256']
  energy=read_application.read(tree/'application-build',tree/'full',tree/'cold',output/'FULL_INDEPENDENT.json');same_science(energy,top['actual_original_water_energy']);same_science(energy,load('FULL_INDEPENDENT.json'))
  (output/'MEMBERS.json').write_bytes(ENC(inventory));(output/'RETAINED_SOURCE_LOCATIONS.json').write_bytes(ENC(retained_source_locations));core.close();partial.close();terminal.close()
 result=dict(status='ALL_GENUINE_NATIVE52_APPLICATION_HTTP_CRC_SOURCE_LITERAL_96_REUSED_PRODUCTS_AND_FRESH_100_DIGIT_FULL_EXTERNAL_ENERGY_FIFTEEN_PRIMARY_COLD_REFUSAL_AND_RETRY_PASS',artifact_id=artifact_id,artifact_name=row['name'],original_archive_bytes=len(original),original_archive_sha256=H(original),original_scientific_actor=SCI,original_run_id=RUN,actual_reader_source=scope['actual_source'],compiler_sha256=pin,optimization=opt,all_original_HTTP_members_crc_sha_read=True,all_source_snapshots_including_hidden_workflow_present_and_exact=True,all_90_original_application_and_6_qualified_physics_objects_literal_to_original_Git=True,all_new_objects_and_actual_interfaces_exact=True,all_five_new_compile_sources_and_one_link_exact=True,original_core_product_data=CORE,original_partial_product_data=PARTIAL,original_transition_product_data=TRANSITION,actual_new_compile_link_calls=6,original_numerical_or_unchanged_physics_compiles=0,original_periods_reexecuted=0,independent_arithmetic_equal_to_actual_producer_witness=True,independent_full_energy_summary={k:v for k,v in energy.items()if k not in ['witness','phase_witness','bare_witness']},downloaded_binaries_executed=False,bulk_extraction=False,compiler_executions=0,model_executions=0,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_bytes(ENC(result));print({k:v for k,v in result.items()if k!='independent_full_energy_summary'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--archive',type=pathlib.Path,required=True);p.add_argument('--api',type=pathlib.Path,required=True);p.add_argument('--artifact-id',type=int,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.archive,a.api,a.artifact_id,a.output)
