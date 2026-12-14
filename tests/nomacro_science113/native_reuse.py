"""Recover original112 native objects; never rebuild or rerun those profiles."""
import io,json,os,pathlib,shutil,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science113.retained import actual112
from app.soil_energy112.backend import validate
from app.soil_energy112.bridge_source import render
from app.soil_energy24.render_original import transform
R=pathlib.Path(__file__).resolve().parents[2]

def prepare(out):
 assert out.is_dir() and not any(out.iterdir());host='Windows' if os.name=='nt' else 'Ubuntu';pins=json.loads((R/'integration/nomacro-science113/CURRENT_CUSTODY_V1.json').read_bytes());past=actual112(pins['unchanged_science112_metadata_admission']);oldpins=json.loads((R/'integration/nomacro-science112/CURRENT_CUSTODY_V1.json').read_bytes());pin=oldpins['native112_'+host.lower()];a=Archive(pin);aid=str(pin['original_artifact_id']);raw=a.read('original-http/'+aid+'.zip');assert H(raw)==pin['original_HTTP_sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;old=json.loads(z.read('NATIVE112.json'));assert old['actual_source']=='776ef25a32cd73ab85076f14642e3492b833bbd3' and old['status'].endswith('_PASS');compiler=H(pathlib.Path(shutil.which('gfortran')).resolve().read_bytes());q=dict(status='BEFORE_NATIVE113_EXACT_QUALIFIED_OBJECT_RECOVERY',actual_recovery_source=git('rev-parse','HEAD').decode().strip(),host=host,original_native112_custody=pin,original_native112_source=old['actual_source'],previous_actual112=past,materialized={},current_build_bindings={},compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 def put(name,body,locator):
  relative=pathlib.PurePosixPath(name);assert not relative.is_absolute() and '..' not in relative.parts;p=out.joinpath(*relative.parts);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body);q['materialized'][name]=dict(bytes=len(body),sha256=H(body),original_locator=locator)
 for name in z.namelist():
  if name.endswith('/'):continue
  relative=None
  if name.startswith('input-cache/provider/'):relative='provider/'+name.removeprefix('input-cache/provider/')
  for opt in ['O0','O2']:
   for route in ['literal','selected']:
    prefix=opt+'/build/'+route+'/'
    if name.startswith(prefix):relative=opt+'/public/'+route+'/'+name.removeprefix(prefix)
   prefix=opt+'/rollback/pending-no-restore-witness/'
   if name.startswith(prefix) and name.removeprefix(prefix) in ['witness_bridge.o','energy26_temperature_no_restore.f90','BRIDGE_WITNESS_INVERSE112.json']:relative='witness/'+opt+'/'+name.removeprefix(prefix)
  if relative:put(relative,z.read(name),dict(native112=pin,original_HTTP_member=name))
 local=Archive(pins['local113'])
 for name in ['original.swp','ORIGINAL_TSOILTB_PRIVATE_VECTOR.bin','ORIGINAL_TABLE_CUSTODY113_V1.json']:put(name,local.read('retained-inputs/'+name),dict(retained=pins['local113'],logical='retained-inputs/'+name))
 provider=out/'provider';original,_=render();wbody,winverse=transform(original,[('  call put_b1_private105(private_before112,private_status112)','  ! Test-only witness omits the private restore; every physical and public rollback statement literal.',1)],'Test-only actual pending-refusal private-mutation witness; no production artifact or equation changed')
 for opt in ['O0','O2']:
  bundle=out/opt/'public';a=json.loads((bundle/'literal/BUILD.json').read_bytes());b=json.loads((bundle/'selected/BUILD.json').read_bytes());assert a['compiler_sha256']==b['compiler_sha256']==compiler and a['optimization']==b['optimization']==opt and a['sources']==b['sources'];validate(bundle/'selected',b['private_B1_rollback']);expected={**b['sources'],**b['runtime_sources']};oldsource=blobs(b['actual_source'],sorted(expected));current=blobs('HEAD',sorted(expected))
  for path,sha in expected.items():
   lf=oldsource[path].replace(b'\r\n',b'\n');assert sha in [H(oldsource[path]),H(lf),H(lf.replace(b'\n',b'\r\n'))] and current[path].replace(b'\r\n',b'\n')==lf
  for name,sha in b['parent_BUILD']['identity']['donor_objects'].items():assert H((provider/'swap-obj'/name).read_bytes())==sha
  assert H((provider/'ttutil-obj/libttutil.a').read_bytes())==b['parent_BUILD']['identity']['ttutil_library'];assert (out/'witness'/opt/'energy26_temperature_no_restore.f90').read_bytes()==wbody and json.loads((out/'witness'/opt/'BRIDGE_WITNESS_INVERSE112.json').read_bytes())==winverse
  q['current_build_bindings'][opt]=dict(actual_public_source=b['actual_source'],compiler_sha256=compiler,optimization=opt,actual_sources_bound=len(expected),literal_BUILD_sha256=H((bundle/'literal/BUILD.json').read_bytes()),selected_BUILD_sha256=H((bundle/'selected/BUILD.json').read_bytes()),original_test_only_witness_object_sha256=H((out/'witness'/opt/'witness_bridge.o').read_bytes()),all_current_public_and_provider_bytes_materialized_from_actual_original_Git_HTTP=True,production_component_compiles=0,original_periods_reexecuted=0)
 q['status']='NATIVE113_EXACT_QUALIFIED112_PUBLIC_PROVIDER_AND_WITNESS_OBJECTS_AND_ORIGINAL_TABLE_RECOVERED_NO_EXECUTION';(out/'PREPARED_NATIVE113.json').write_text(json.dumps(q,indent=2)+'\n');return q
