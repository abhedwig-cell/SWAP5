"""One focused native qualification; old accepted numerical objects remain exact."""
import argparse,hashlib,io,json,os,pathlib,shutil,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48 import source,run,reference,cache_fixture,run_cache,run_owned_probe,read_owned
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode()
DATA='82da218d35e73b9cc868963f9138d8999d715588';SCI='b0723e759cd7ce0b08be4061aa015a1caace2ab3'
def build(output,opt):
 scope=source.check();compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());index=json.loads(source.git('cat-file','blob',DATA+':integration/nomacro-energy48/RETAINED/NATIVE_PRODUCTS_V1.json'));entry=next(q for q in index['product_views']if q['compiler_sha256']==pin and q['optimization']==opt);body=source.git('cat-file','blob',DATA+':'+entry['path']);assert H(body)==entry['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip()is None;custody=json.loads(z.read('PRODUCT_VIEW.json'));assert custody['original_source']==SCI and custody['compiler_sha256']==pin and custody['optimization']==opt;output.mkdir(exist_ok=False);shared=output/'shared';shared.mkdir();mods={};products={};objects=[]
 selected={**{f'codec/{i}.o':f'old47-{i}.o'for i in range(6)},'codec/owner47.o':'owner47.o','codec/codec47.o':'codec47.o',**{'build/'+n:n for n in ['mod_phase_energy13.o','pure_water31.o','open_water33.o','atmosphere39.o']}}
 units=[*['src/process/'+s for s in ['mod_linear_mixture_sensible_storage.f90','mod_phase_energy13.f90','mod_pure_water_phase31.f90','mod_open_water_phase33.f90','mod_soil_energy08.f90','mod_atmosphere_phase_soil39.f90','mod_bare_surface_energy15.f90','mod_bare_atmosphere_soil45.f90']],'src/solver/mod_reference_linear_solver.f90','app/soil_energy08/packet.f90','app/soil_energy47/owner.f90','app/soil_energy47/codec.f90']
 for unit in units:assert source.git('cat-file','blob','HEAD:'+unit)==source.git('cat-file','blob',SCI+':'+unit),('Changed original compiler product source',unit)
 for name,pinrow in custody['files'].items():
  b=z.read(name);assert len(b)==pinrow['bytes']and H(b)==pinrow['sha256']
  if name.endswith('.mod'):
   target=shared/pathlib.PurePosixPath(name).name
   if target.exists():assert target.read_bytes()==b
   else:target.write_bytes(b)
   mods[target.name]=dict(sha256=H(b),original_HTTP_member=name)
  if name in selected:
   target=shared/selected[name];target.write_bytes(b);objects.append(target);products[target.name]=dict(sha256=H(b),original_HTTP_member=name,original_source=SCI,original_HTTP_id=entry['original_HTTP_id'])
 assert len(objects)==12
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(shared),'-I'+str(shared)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 rows=[('src/process/mod_terminal_phase_surface48.f90','terminal48.o'),('app/soil_energy48/owner.f90','owner48.o'),('app/soil_energy48/words.f90','words48.o'),('app/soil_energy48/phase_codec.f90','phase_codec48.o'),('app/soil_energy48/codec.f90','codec48.o'),('tests/nomacro_energy43/observer.f90','observer43.o')];drivers=[('tests/nomacro_energy48/driver.f90','component_driver48.o'),('tests/nomacro_energy48/owner_driver.f90','owner_driver48.o')];meta=dict(status='BEFORE_FOCUSED_NATIVE48_COMPILE',actual_source=scope['actual_source'],source_scope=scope,compiler_sha256=pin,optimization=opt,flags=flags,sources={s:H((ROOT/s).read_bytes())for s,n in rows+drivers},retained_products=products,retained_interfaces=mods,original_product_view=entry,original_product_custody=custody,original_numeric_models_recompiled=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'BEFORE_COMPILE.json').write_bytes(ENC(meta));calls=[]
 def command(argv,label):
  argv=list(map(str,argv));p=subprocess.run(argv,cwd=shared,capture_output=True,timeout=60);(shared/(label+'.stdout')).write_bytes(p.stdout);(shared/(label+'.stderr')).write_bytes(p.stderr);calls.append(dict(argv=argv,returncode=p.returncode,stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr)));meta.update(invocations=calls,compiler_executions=len(calls),status='NATIVE48_COMPILE_IN_PROGRESS'if p.returncode==0 else'NATIVE48_COMPILE_FAILED_NO_QUALIFICATION');(output/'BUILD.json').write_bytes(ENC(meta));assert p.returncode==0,(label,p.stderr.decode(errors='replace'))
 for unit,name in rows:
  target=shared/name;command([compiler,*flags,'-c',ROOT/unit,'-o',target],name);objects.append(target)
 for (unit,name),label,exe_name in zip(drivers,['component','owned'],['terminal48','owner48']):
  target=shared/name;command([compiler,*flags,'-c',ROOT/unit,'-o',target],name);folder=output/label;folder.mkdir();exe=folder/(exe_name+('.exe'if sys.platform=='win32'else''));command([compiler,*flags,*objects,target,'-o',exe],label+'-link')
  # Readers validate selected linked objects without executing any old program.
  for obj in [*objects,target]:(folder/obj.name).write_bytes(obj.read_bytes())
  bm={**meta,'status':'FOCUSED_NATIVE48_LINKED_NOT_QUALIFIED','objects':{p.name:H(p.read_bytes())for p in [*objects,target]},'executable_sha256':H(exe.read_bytes())};(folder/'BUILD.json').write_bytes(ENC(bm))
 assert len(calls)==10 and source.git('rev-parse','HEAD').decode().strip()==meta['actual_source'];meta.update(status='BOTH_FOCUSED_NATIVE48_DRIVERS_LINKED_NOT_QUALIFIED',objects={p.name:H(p.read_bytes())for p in objects},compiler_executions=10);(output/'BUILD.json').write_bytes(ENC(meta));return meta
def qualify(output,opt):
 scope=source.check();output.mkdir(exist_ok=False);(output/'SOURCE.json').write_bytes(ENC(scope));bm=build(output/'build',opt);run.run(output/'build/component',output/'component');component=reference.read(output/'component',output/'COMPONENT_INDEPENDENT.json');cache_fixture.fixture(output/'component',output/'cache-fixture');cache=run_cache.run(output/'build/owned',output/'cache-fixture',output/'cache-proof');run_owned_probe.run(output/'build/owned',output/'owned');owned=read_owned.read(output/'owned',output/'component',output/'cache-fixture',output/'OWNED_INDEPENDENT.json');result=dict(status='CURRENT_NATIVE48_COMPONENT_OWNER_COLD_REAL_REFUSAL_FULL_ENERGY_PASS_BOUNDED',actual_source=scope['actual_source'],compiler_sha256=bm['compiler_sha256'],optimization=opt,compile_link_executions=10,old_numerical_compiles=0,original_periods_repeated=0,component=component,owner=owned,native_four_contexts_qualified=False,actual_original_water_transition_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0);(output/'RESULT.json').write_bytes(ENC(result));print({k:v for k,v in result.items()if k not in ['component','owner']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();qualify(a.output.resolve(),a.opt)
