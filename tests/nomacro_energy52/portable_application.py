"""One changed actual-water campaign; recover qualified physics without rerunning it."""
import argparse,hashlib,io,json,pathlib,shutil,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52 import source,portable,prepare_native_application,build_native_application,application,read_application
from tests.nomacro_energy28.reuse import recover as provider_recovery
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda o:(json.dumps(o,indent=2,ensure_ascii=True)+'\n').encode()
TRANSITION='86a32800548082f0a815d072ce83fcea112724d5'
def products(retained,output,pin,opt):
 scope=source.check();output.mkdir(exist_ok=False)
 ix=json.loads(source.git('cat-file','blob',TRANSITION+':integration/nomacro-energy52/RETAINED/TRANSITION52_PRODUCTS_V1.json'));assert ix['original_scientific_source']=='6dd2bd710172d4166fdbb22cdc13d31d02a06ccb'
 row=next(r for r in ix['product_views']if r['compiler_sha256']==pin and r['optimization']==opt);body=source.git('cat-file','blob',TRANSITION+':'+row['path']);assert len(body)==row['bytes']and H(body)==row['sha256'];objects={};mods={};origins={}
 with zipfile.ZipFile(io.BytesIO(body))as z:
  assert z.testzip()is None;view=json.loads(z.read('PRODUCT_VIEW.json'))
  for name,p in view['files'].items():b=z.read(name);assert len(b)==p['bytes']and H(b)==p['sha256']
  assert view['compiler_sha256']==pin and view['optimization']==opt and view['compiler_executions']==view['model_executions']==0
  for name,p in view['selected_original_members'].items():
   b=z.read(name);assert H(b)==p['sha256'];(output/name).write_bytes(b);(objects if name.endswith('.o')else mods)[name]=H(b);origins[name]=dict(data=TRANSITION,view=row,original_product=p,actual_compilation_source=view['original_source'])
  for unit in ['src/process/mod_terminal_explicit_soil52.f90','app/soil_energy52/owner.f90','app/soil_energy52/codec.f90']:assert z.read('original/'+unit).replace(b'\r\n',b'\n')==source.git('cat-file','blob','HEAD:'+unit)==source.git('cat-file','blob',view['original_source']+':'+unit)
 partial=portable.retained_partial(output,pin,opt)
 for name in ['partial51.o','mod_partial_phase_soil51.mod']:
  b=(output/name).read_bytes();(objects if name.endswith('.o')else mods)[name]=H(b);origins[name]=dict(data=portable.PARTIAL,original_product=partial['selected_original_members'][name],actual_compilation_source=partial['original_source'])
 support=retained/'support48';sm=json.loads((support/'BUILD.json').read_bytes());rv=json.loads((retained/'PRODUCT_VIEW.json').read_bytes());assert sm['compiler_sha256']==pin and sm['optimization']==opt
 for old,new,unit in [('words48.o','words48.o','app/soil_energy48/words.f90'),('observer43.o','observer.o','tests/nomacro_energy43/observer.f90')]:
  b=(support/old).read_bytes();assert H(b)==sm['objects'][old]and H(b)==rv['files']['support48/'+old]['sha256'];assert source.git('cat-file','blob','HEAD:'+unit)==source.git('cat-file','blob',sm['actual_source']+':'+unit);(output/new).write_bytes(b);objects[new]=H(b);origins[new]=dict(data=portable.DATA,actual_compilation_source=sm['actual_source'],original_product=rv['files']['support48/'+old])
 for name in ['mod_owner_words48.mod','mod_open_phase43_observer.mod']:
  b=(support/name).read_bytes();assert H(b)==rv['files']['support48/'+name]['sha256'];(output/name).write_bytes(b);mods[name]=H(b);origins[name]=dict(data=portable.DATA,actual_compilation_source=sm['actual_source'],original_product=rv['files']['support48/'+name])
 m=dict(status='RECOVERED_COMPOSITE_PRODUCTS_NOT_A_NEW_COMPILATION',actual_source=scope['actual_source'],actual_recovery_source=scope['actual_source'],compiler_sha256=pin,optimization=opt,objects=objects,retained_interfaces=mods,produced_interfaces={},original_product_custody=origins,all_original_bytes_actual_Git_CRC_SHA_read=True,compiler_executions=0,model_executions=0,qualified_physics_reused_without_execution=True,excluded_pair_actual_selections=0);assert len(objects)==6 and len(mods)==6;(output/'BUILD.json').write_bytes(ENC(m));return m
def qualify(output,opt):
 scope=source.check();pin=H(pathlib.Path(shutil.which('gfortran')).read_bytes());output.mkdir(exist_ok=False);(output/'SOURCE.json').write_bytes(ENC(scope));portable.snapshot(output/'SOURCE_SNAPSHOT')
 view=portable.recover(output/'retained',pin,opt);products(output/'retained',output/'owned-products',pin,opt);provider_recovery(output/'recovered-provider',opt)
 prepare_native_application.prepare(output/'retained/application',view,output/'scenario')
 bm=build_native_application.build(output/'retained/application',output/'owned-products',output/'recovered-provider/provider',output/'scenario',output/'application-build',opt,view)
 assert bm['compiler_executions']==6 and len(bm['objects'])==101
 case=output/'scenario/case';forcing=output/'scenario/energy52.dat';application.run(output/'application-build',case,forcing,output/'full',2,probe_step=2)
 application.run(output/'application-build',case,forcing,output/'cold',2,output/'full/accepted-column-1-day-1.zip',1)
 energy=read_application.read(output/'application-build',output/'full',output/'cold',output/'FULL_INDEPENDENT.json');assert source.git('rev-parse','HEAD').decode().strip()==scope['actual_source']
 result=dict(status='CURRENT_NATIVE52_ACTUAL_WATER_FULL_TRANSITION_ENERGY_FIFTEEN_PRIMARY_COLD_AND_REAL_REFUSAL_PASS_BOUNDED',actual_source=scope['actual_source'],compiler_sha256=pin,optimization=opt,compile_link_executions=6,original_numerical_compiles=0,unchanged_terminal_owner_codec_compiles=0,unchanged_component_owner_model_reexecutions=0,original_periods_repeated=0,retained_physics_source='6dd2bd710172d4166fdbb22cdc13d31d02a06ccb',actual_original_water_energy=energy,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_bytes(ENC(result));print({k:v for k,v in result.items()if k!='actual_original_water_energy'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();qualify(a.output.resolve(),a.opt)
