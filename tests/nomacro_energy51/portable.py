"""One selected native4 changed-interface campaign; no old owner or model replay."""
import argparse,hashlib,io,json,os,pathlib,shutil,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy51 import source,build_run,reference,build_owned,read_owned,application,read_application,prepare_native_application,build_native_application
from tests.nomacro_energy28.reuse import recover as provider_recovery
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda o:(json.dumps(o,indent=2)+chr(10)).encode()
DATA='53e0f6b2f871a3cdbf2961ebefab2ea743e64009'
def recover(output,pin,opt):
    index=json.loads(source.git('cat-file','blob',DATA+':integration/nomacro-energy49/RETAINED/NATIVE_PRODUCTS_V1.json'));entry=next(r for r in index['product_views']if r['compiler_sha256']==pin and r['optimization']==opt)
    body=source.git('cat-file','blob',DATA+':'+entry['path']);assert H(body)==entry['sha256'];output.mkdir(exist_ok=False)
    with zipfile.ZipFile(io.BytesIO(body))as z:
        assert z.testzip()is None;view=json.loads(z.read('PRODUCT_VIEW.json'))
        for name,row in view['files'].items():
            rel=pathlib.PurePosixPath(name);assert not rel.is_absolute()and'..'not in rel.parts;b=z.read(name);assert len(b)==row['bytes']and H(b)==row['sha256'];p=output/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
            if sys.platform!='win32'and p.name=='day_kernel':p.chmod(p.stat().st_mode|0o111)
    (output/'PRODUCT_VIEW.json').write_bytes(ENC(view));(output/'PRODUCT_CUSTODY.json').write_bytes(ENC(dict(data=DATA,index_entry=entry,original_view=view,actual_recovery_source=source.git('rev-parse','HEAD').decode().strip(),compiler_calls=0,model_calls=0)));return view
def physics(retained,output,opt):
    scope=source.check();compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());app=retained/'application';support=retained/'support48';am=json.loads((app/'BUILD.json').read_bytes());sm=json.loads((support/'BUILD.json').read_bytes());view=json.loads((retained/'PRODUCT_VIEW.json').read_bytes())
    assert am['compiler_sha256']==sm['compiler_sha256']==pin and am['optimization']==sm['optimization']==opt
    output.mkdir(exist_ok=False);shared=output/'shared';shared.mkdir();mods={};products={};objects=[]
    for p in app.glob('*.mod'):
        b=p.read_bytes();assert H(b)==view['files']['application/'+p.name]['sha256'];(shared/p.name).write_bytes(b);mods[p.name]=H(b)
    for name in['mod_owner_words48.mod','mod_open_phase43_observer.mod']:
        b=(support/name).read_bytes();assert H(b)==view['files']['support48/'+name]['sha256']
        if(shared/name).exists():assert(shared/name).read_bytes()==b
        (shared/name).write_bytes(b);mods[name]=H(b)
    units=[('mod_linear_mixture_sensible_storage.o','0.o','src/process/mod_linear_mixture_sensible_storage.f90'),('mod_reference_linear_solver.o','1.o','src/solver/mod_reference_linear_solver.f90'),('mod_soil_energy08.o','2.o','src/process/mod_soil_energy08.f90'),('packet.o','3.o','app/soil_energy08/packet.f90'),('mod_phase_energy13.o','mod_phase_energy13.o','src/process/mod_phase_energy13.f90'),('pure_water31.o','pure_water31.o','src/process/mod_pure_water_phase31.f90'),('open_water33.o','open_water33.o','src/process/mod_open_water_phase33.f90'),('atmosphere39.o','atmosphere39.o','src/process/mod_atmosphere_phase_soil39.f90')]
    for old,name,unit in units:
        b=(app/old).read_bytes();assert H(b)==am['objects'][old]and source.git('cat-file','blob',am['actual_source']+':'+unit)==source.git('cat-file','blob','HEAD:'+unit);p=shared/name;p.write_bytes(b);objects.append(p);products[name]=dict(sha256=H(b),unit=unit,original_application_member=old,original_application_BUILD_sha256=H((app/'BUILD.json').read_bytes()),actual_original_product_metadata=am['reused_objects'].get(old),original_application_source=am['actual_source'])
    for old,name,unit in[('words48.o','words48.o','app/soil_energy48/words.f90'),('observer43.o','observer.o','tests/nomacro_energy43/observer.f90')]:
        b=(support/old).read_bytes();assert H(b)==sm['objects'][old]and source.git('cat-file','blob',sm['actual_source']+':'+unit)==source.git('cat-file','blob','HEAD:'+unit);p=shared/name;p.write_bytes(b);objects.append(p);products[name]=dict(sha256=H(b),unit=unit,original_product_custody=view['files']['support48/'+old],actual_original_compilation_source=sm['actual_source'])
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(shared),'-I'+str(shared)]
    if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
    common=[('src/process/mod_partial_phase_soil51.f90','partial51.o'),('app/soil_energy51/owner.f90','owner51.o'),('app/soil_energy51/codec.f90','codec51.o')]
    drivers=[('tests/nomacro_energy51/driver.f90','component_driver51.o','component','partial51'),('tests/nomacro_energy51/owner_driver.f90','owner_driver51.o','owned','owner51')]
    meta=dict(status='BEFORE_CURRENT_NATIVE51_PHYSICS_BUILD',actual_source=scope['actual_source'],scope=scope,compiler_sha256=pin,optimization=opt,changed_E51_optimization=opt,retained_numerical_optimization=am.get('retained_numeric_optimization',opt),flags=flags,sources={s:H((ROOT/s).read_bytes())for s,n in common},retained_products=products,retained_interfaces=mods,original_product_view=view,original_numeric_models_recompiled=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'BEFORE_COMPILE.json').write_bytes(ENC(meta));calls=[]
    def invoke(argv,label):
        q=subprocess.run(list(map(str,argv)),cwd=shared,capture_output=True,timeout=60);(shared/(label+'.stdout')).write_bytes(q.stdout);(shared/(label+'.stderr')).write_bytes(q.stderr)
        calls.append(dict(argv=list(map(str,argv)),returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)));meta.update(status='NATIVE51_BUILD_PROGRESS'if q.returncode==0 else'NATIVE51_BUILD_REFUSAL_UNQUALIFIED',invocations=calls,compiler_executions=len(calls));(output/'BUILD.json').write_bytes(ENC(meta));assert q.returncode==0,(label,q.stderr.decode(errors='replace'))
    for unit,name in common:
        p=shared/name;invoke([compiler,*flags,'-c',ROOT/unit,'-o',p],name);objects.append(p)
    produced={p.name:H(p.read_bytes())for p in shared.glob('*51*.mod')}
    for unit,name,label,base in drivers:
        p=shared/name;invoke([compiler,*flags,'-c',ROOT/unit,'-o',p],name);folder=output/label;folder.mkdir();exe=folder/(base+('.exe'if sys.platform=='win32'else''));invoke([compiler,*flags,*objects,p,'-o',exe],label+'-link')
        for obj in[*objects,p]:(folder/obj.name).write_bytes(obj.read_bytes())
        for mod in shared.glob('*.mod'):(folder/mod.name).write_bytes(mod.read_bytes())
        bm={**meta,'status':'CURRENT_NATIVE51_DRIVER_LINKED_NOT_QUALIFIED','sources':{**meta['sources'],unit:H((ROOT/unit).read_bytes())},'objects':{obj.name:H(obj.read_bytes())for obj in[*objects,p]},'produced_interfaces':produced,'executable_sha256':H(exe.read_bytes())};(folder/'BUILD.json').write_bytes(ENC(bm))
    assert len(calls)==7;meta.update(status='CURRENT_NATIVE51_COMPONENT_OWNER_LINKED_NOT_QUALIFIED',objects={obj.name:H(obj.read_bytes())for obj in objects},produced_interfaces=produced,compiler_executions=7);(output/'BUILD.json').write_bytes(ENC(meta));return meta
def snapshot(output):
    result={}
    paths=source.git('ls-tree','-r','--name-only','HEAD','src/process/mod_partial_phase_soil51.f90','app/soil_energy51','tests/nomacro_energy51','integration/nomacro-energy51/CONTRACT.md','.github/workflows/nomacro-energy51.yml').decode().splitlines()
    for path in paths:
        b=(ROOT/path).read_bytes();canonical=source.git('cat-file','blob','HEAD:'+path);assert b.replace(b'\r\n',b'\n')==canonical
        p=output/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);result[path]=dict(bytes=len(b),sha256=H(b),canonical_blob_sha256=H(canonical))
    (output/'MANIFEST.json').write_bytes(ENC(dict(actual_source=source.git('rev-parse','HEAD').decode().strip(),files=result)));return result
def qualify(output,opt):
    scope=source.check();pin=H(pathlib.Path(shutil.which('gfortran')).read_bytes());output.mkdir(exist_ok=False);(output/'SOURCE.json').write_bytes(ENC(scope));snapshot(output/'SOURCE_SNAPSHOT')
    view=recover(output/'retained',pin,opt);physics(output/'retained',output/'physics',opt)
    build_run.run(output/'physics/component',output/'component');cp=reference.read(output/'component',output/'COMPONENT_INDEPENDENT.json')
    build_owned.run(output/'physics/owned',output/'owned');owned=read_owned.read(output/'owned',output/'OWNED_INDEPENDENT.json')
    provider_recovery(output/'recovered-provider',opt);prepare_native_application.prepare(output/'retained/application',view,output/'scenario')
    build_native_application.build(output/'retained/application',output/'physics/owned',output/'recovered-provider/provider',output/'scenario',output/'application-build',opt,view)
    case=output/'scenario/case';forcing=output/'scenario/energy51.dat';application.run(output/'application-build',case,forcing,output/'full',2,probe_step=2)
    application.run(output/'application-build',case,forcing,output/'cold',2,output/'full/accepted-column-1-day-1.zip',1)
    energy=read_application.read(output/'application-build',output/'full',output/'cold',output/'FULL_INDEPENDENT.json')
    assert source.git('rev-parse','HEAD').decode().strip()==scope['actual_source']
    result=dict(status='CURRENT_NATIVE51_PARTIAL_DRAIN_COMPONENT_OWNER_ACTUAL_WATER_FULL_ENERGY_REFUSAL_AND_COLD_PASS_BOUNDED',actual_source=scope['actual_source'],compiler_sha256=pin,optimization=opt,compile_link_executions=13,original_numerical_compiles=0,original_periods_repeated=0,component=cp,owner=owned,actual_original_water_energy=energy,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    (output/'RESULT.json').write_bytes(ENC(result));print({k:v for k,v in result.items()if k not in['component','owner','actual_original_water_energy']});return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();qualify(a.output.resolve(),a.opt)
