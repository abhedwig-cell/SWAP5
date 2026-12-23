"""Recover actual existing table/vector, test-only witness objects and recipes."""
import argparse,json,pathlib,shutil,struct,sys
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive,blobs
from tests.nomacro_science113.retained import ar,member,actual112
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science110.native_reuse import INPUT
from app.soil_energy112.backend import validate
from app.soil_energy112.bridge_source import render
from app.soil_energy24.render_original import transform
from app.soil_energy26.original_project import inputs

RECIPES=['GENERATE_OWNER112.py','CODE_CONTROL112.py','FETCH_SOURCE_HTTP112.py','RECORD_UNSELECTED_ROLES112.py','RETAIN_SOURCE_HTTP112.py','CODE_CANONICAL_PREVIEW_CONTROL112.py','RECORD_CODE_PREVIEW_ROLES112.py','INITIAL_PR112.py','PREMERGE_CODE112.py','RETAIN_CODE112.py','METADATA_HEADER112.py.txt','METADATA_SCOPE112.py','METADATA_CONTROL112.py','RECORD_METADATA_ROLES112.py','INITIAL_METADATA_PR112.py','PREMERGE_METADATA112.py','RETAIN_METADATA112.py']

def prepare(table,recipes,audit,builds,provider):
 assert all(p.is_dir() and not any(p.iterdir()) for p in [table,recipes]);pin=json.loads((R/'integration/nomacro-science113/CURRENT_CUSTODY_V1.json').read_bytes())['unchanged_science112_metadata_admission'];past=actual112(pin);meta=ar(pin);records={}
 for name in RECIPES:
  body,locator=member(meta,name);(recipes/name).write_bytes(body);records[name]=dict(bytes=len(body),sha256=H(body),locator=locator,role='PROSPECTIVE_HEADER_ONLY_USE_EXECUTED_METADATA_SCOPE112_FOR_ACTUAL_DOCUMENTS' if name=='METADATA_HEADER112.py.txt' else 'Original112 operational recipe; adapt exact actors before any future execution')
 (recipes/'MATERIALIZED_RECIPE_CUSTODY113_V1.json').write_text(json.dumps(records,indent=2)+'\n')
 a=RetainedArchive(INPUT);prefix='audit/Braden-O0-allocated-table-v2/';logical=prefix+'selected-private/refuse-root-scalar/original.swp';body=a.read(logical);(table/'original.swp').write_bytes(body);switches=inputs.switches(body.decode('cp1252'));assert switches['SWMACRO']==0 and switches['SWBOTB']==6 and switches.get('SWTILL',0)==0
 raw=a.read(prefix+'selected-private/refuse-root-scalar/PRIVATE_BEFORE.bin');header=struct.unpack_from('<13q',raw);assert header[3]==header[5]==3 and header[4]==8 and header[10]==header[11]==8 and len(raw)==104+8*(8*header[2]+2+header[4]+header[5]);start=len(raw)-8*(header[4]+header[5]);vector=raw[start:start+8*header[4]];values=struct.unpack('<8d',vector);assert values==(10.,15.,40.,12.,70.,10.,95.,9.);(table/'ORIGINAL_TSOILTB_PRIVATE_VECTOR.bin').write_bytes(vector)
 old=json.loads(a.read(prefix+'ROLLBACK110.json'));assert 'PASS' in old['status'] and old['driver_inverse']['allocated_original_table_reader_selected'];input_record=dict(retained=INPUT,case=dict(logical=logical,bytes=len(body),sha256=H(body),locator=a.manifest['files'][logical]),actual_private_source=old['actual_source'],actual_private_record=prefix+'ROLLBACK110.json',actual_original_private_payload_sha256=H(raw),actual_original_private_header=list(header),actual_private_table_offset=start,actual_private_table_vector_sha256=H(vector),actual_private_table_values=list(values),original_manufactured_role_preserved=True,original_reader_case_bytes_unchanged=True,selectors=switches,no_new_parameters=True)
 (table/'ORIGINAL_TABLE_CUSTODY113_V1.json').write_text(json.dumps(input_record,indent=2)+'\n')
 localpin=json.loads((R/'integration/nomacro-science112/CURRENT_CUSTODY_V1.json').read_bytes())['local112'];local=Archive(localpin);compiler=H(pathlib.Path(shutil.which('gfortran')).resolve().read_bytes());witnesses={};bindings={}
 for opt in ['O0','O2']:
  root=builds[opt];b=json.loads((root/'selected/BUILD.json').read_bytes());assert b['compiler_sha256']==compiler and b['optimization']==opt;validate(root/'selected',b['private_B1_rollback']);expected={**b['sources'],**b['runtime_sources']};oldsource=blobs(b['actual_source'],sorted(expected));current=blobs('HEAD',sorted(expected))
  checked=0
  for route in ['literal','selected']:
   prefix='local/'+opt+'/build/'+route+'/'
   for logical in local.manifest['files']:
    if not logical.startswith(prefix):continue
    name=logical.removeprefix(prefix);assert '/' not in name and (root/route/name).read_bytes()==local.read(logical);checked+=1
  for path,sha in expected.items():
   lf=oldsource[path].replace(b'\r\n',b'\n');assert sha in [H(oldsource[path]),H(lf),H(lf.replace(b'\n',b'\r\n'))] and current[path].replace(b'\r\n',b'\n')==lf
  for name,sha in b['parent_BUILD']['identity']['donor_objects'].items():assert H((provider/'swap-obj'/name).read_bytes())==sha
  assert H((provider/'ttutil-obj/libttutil.a').read_bytes())==b['parent_BUILD']['identity']['ttutil_library']
  target=table/'witness'/opt;target.mkdir(parents=True);files={}
  for name in ['witness_bridge.o','energy26_temperature_no_restore.f90','BRIDGE_WITNESS_INVERSE112.json']:
   logical='local/'+opt+'/rollback/pending-no-restore-witness/'+name;body=local.read(logical);(target/name).write_bytes(body);files[name]=dict(retained=localpin,logical=logical,bytes=len(body),sha256=H(body),locator=local.manifest['files'][logical])
  original,_=render();derived,inverse=transform(original,[('  call put_b1_private105(private_before112,private_status112)','  ! Test-only witness omits the private restore; every physical and public rollback statement literal.',1)],'Test-only actual pending-refusal private-mutation witness; no production artifact or equation changed');assert (target/'energy26_temperature_no_restore.f90').read_bytes()==derived and json.loads((target/'BRIDGE_WITNESS_INVERSE112.json').read_bytes())==inverse
  witnesses[opt]=dict(actual_compiler_sha256=compiler,actual_original_rollback_source=json.loads(local.read('local/'+opt+'/rollback/ROLLBACK112.json'))['actual_source'],files=files,role='Actual original112 test-only omitted-private-restore object; not production PASS; identical current compiler/ABI, no recompile');bindings[opt]=dict(build=str(root),actual_BUILD_source=b['actual_source'],actual_selected_BUILD_sha256=H((root/'selected/BUILD.json').read_bytes()),actual_literal_BUILD_sha256=H((root/'literal/BUILD.json').read_bytes()),compiler_sha256=compiler,actual_sources_bound=len(expected),all_current_public_bundle_files_exact_to_actual_Git=checked,original_provider_objects_and_ttutil_unchanged=True)
 q=dict(status='EXACT_ORIGINAL110_TABLE_VECTOR_AND_CURRENT112_WITNESS_OBJECTS_AND_ACTUAL_ADMISSION_RECIPES_RECOVERED_NO_EXECUTION',actual_source=git('rev-parse','HEAD').decode().strip(),previous_actual112=past,original_table=input_record,witnesses=witnesses,current_build_bindings=bindings,recipe_files=len(records),compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(audit/'PREPARED113_V1.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:q[k] for k in ['status','recipe_files','compiler_executions','model_executions']}));return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--table-cache',type=pathlib.Path,required=True);p.add_argument('--recipe-cache',type=pathlib.Path,required=True);p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--build-O0',type=pathlib.Path,required=True);p.add_argument('--build-O2',type=pathlib.Path,required=True);p.add_argument('--provider-build',type=pathlib.Path,required=True);a=p.parse_args();prepare(a.table_cache,a.recipe_cache,a.audit,{'O0':a.build_O0,'O2':a.build_O2},a.provider_build)
