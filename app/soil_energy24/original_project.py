"""Explicit original active simple-crop, warm dry massless leaf thermal model."""
import argparse,contextlib,hashlib,json,math,os,shutil,subprocess,time
from pathlib import Path
from app.soil_energy08 import original_project as previous
from app.soil_energy17.render import hydraulic
from app.soil_energy24 import render_original as render
from app.soil_energy22.components import archive as component_archive
ROOT=previous.ROOT;host=previous.host;inputs=previous.inputs;H=lambda b:hashlib.sha256(b).hexdigest()
COMPONENT_PATHS=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','src/process/mod_bare_surface_energy15.f90','src/process/mod_dry_canopy_energy19.f90','src/process/mod_pmdirect_swetr0_process.f90','src/process/mod_soil_canopy_energy20.f90']
SOURCE_PATHS=[p for p in previous.SOURCE_PATHS if p not in COMPONENT_PATHS+['app/soil_energy08/original_surface16.f90','app/soil_energy08/original_temperature.f90','src/process/mod_reference_et_demand_process.f90','app/soil_energy08/packet.f90']]+COMPONENT_PATHS+['src/process/mod_reference_et_demand_process.f90','app/soil_energy08/packet.f90','src/solver/mod_energy17_water_acceptance.f90','app/soil_energy08/original_surface16.f90','app/soil_energy24/original_surface.f90','app/soil_energy24/integral_witness.f90']
SOURCE_PATHS.insert(0,'app/soil_energy24/canopy_state.f90')
MODEL='original-daily-simple-crop-finite-rutter-water-energy24-v1'

def runtime_sources():
    result=previous.runtime_sources()
    for package in ('soil_energy17','soil_energy22','soil_energy24'):
        result.update({str(p.relative_to(ROOT)).replace('\\','/'):H(p.read_bytes()) for p in sorted((ROOT/'app'/package).glob('*.py'))})
    return result

def preflight(case,forcing):
    selected=previous.preflight(case);text=(case/'swap.swp').read_text(encoding='cp1252')
    if inputs.one(text,'SWTOPBHEA',r'[+-]?\d+')!='1':raise ValueError('Energy24 requires atmospheric top heat boundary1')
    if selected.get('SWETR')!=0 or selected.get('SWMETDETAIL',0)!=0:raise ValueError('Energy24 requires daily original Penman meteorology')
    if inputs.one(text,'SWDIVIDE',r'[+-]?\d+')!='1':raise ValueError('Energy24 requires actual Penman partition1')
    if inputs.one(text,'SWCROP',r'[+-]?\d+')!='1':raise ValueError('Energy24 requires an original crop calendar')
    if inputs.one(text,'SWRAIN',r'[+-]?\d+')!='0':raise ValueError('Energy24 requires daily original rainfall mode0')
    lines=forcing.read_text(encoding='utf8').splitlines()
    if len(lines)!=6 or lines[0].strip()!='ENERGY24_FINITE_RUTTER_WATER_SIMPLE_CROP_V1':raise ValueError('Energy24 requires its complete six-row forcing contract')
    try:mode=int(lines[1]);donor=list(map(float,lines[2].split()));reservoir=list(map(float,lines[3].split()));bounds=list(map(float,lines[4].split()));initial=float(lines[5])
    except ValueError:raise ValueError('Malformed explicit Energy24 forcing') from None
    if mode!=0 or len(donor)!=6 or len(reservoir)!=2 or len(bounds)!=2:raise ValueError('Energy24 requires mode0 and all explicit donors/reservoirs/caloric bounds')
    if not all(math.isfinite(x) for x in donor+reservoir+bounds+[initial]) or bounds[0]<0 or bounds[1]<=bounds[0] or initial<bounds[0] or initial>bounds[1]:raise ValueError('Invalid Energy24 warm caloric bounds')
    return selected

def build(parent,provider,output,opt,case,forcing,*,components=None):
    parent=parent.resolve();provider=provider.resolve();output=output.resolve();preflight(case,forcing);output.mkdir(exist_ok=False)
    meta=json.loads((parent/'BUILD.json').read_bytes());compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==meta['identity']['compiler_sha256']
    assert meta['identity']['donor_flags'][0]=='-'+opt and meta['identity']['kernel_flags'][0]=='-'+opt
    for name,pin in meta['binding']['inputs'].items():assert H((case/name).read_bytes())==pin
    for name,pin in meta['identity']['kernel_sources']:assert H((ROOT/name).read_bytes())==pin
    for name,pin in meta['identity']['donor_objects'].items():assert H((provider/'swap-obj'/name).read_bytes())==pin
    for name,pin in meta['identity']['donor_generated'].items():assert H((parent/name).read_bytes())==pin
    from app.soil_energy22.components import recover
    if components:
        prior=json.loads((components/'BUILD.json').read_bytes())
        assert prior['compiler_sha256']==H(compiler.read_bytes()) and prior['optimization']==opt
        for path in COMPONENT_PATHS:assert prior['sources'][path]==H((ROOT/path).read_bytes())
        component_receipt=json.loads(json.dumps(prior['reused_component_receipt']))
        for name,pin in component_receipt['objects'].items():
            body=(components/name).read_bytes();assert H(body)==pin;(output/name).write_bytes(body)
        component_receipt.update(production_compiles=0,commands=[],reused_actual_BUILD_sha256=H((components/'BUILD.json').read_bytes()))
    else:component_receipt=recover(output,opt,H(compiler.read_bytes()))
    reused=component_receipt['objects'];component_provenance=component_receipt['provenance']
    components=output
    adapter,adapter_identity=render.adapter();native,native_identity=render.native((parent/'macropore.f90').read_bytes())
    hydro,hydro_identity=hydraulic((parent/'headcalc.f90').read_bytes())
    from app.soil_energy24.render_interception import source as corrected_meteo
    meteo,meteo_identity=corrected_meteo();(output/'MOD_meteo.f90').write_bytes(meteo)
    (output/'energy24_temperature.f90').write_bytes(adapter);(output/'macropore.f90').write_bytes(native);(output/'headcalc.f90').write_bytes(hydro)
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    paths=[*[ROOT/p for p in SOURCE_PATHS if not (components and p in COMPONENT_PATHS)],output/'energy24_temperature.f90',output/'macropore.f90',output/'headcalc.f90',output/'MOD_meteo.f90']
    # Dependencies before consumers, with literal reused component .mod files.
    for path in paths:
        cmd=[str(compiler),*flags,'-I',str(output),'-I',str(parent),'-I',str(provider/'swap-obj'),'-I',str(provider/'ttutil-obj'),'-J',str(output),'-c',str(path)];commands.append(cmd)
        q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45);(output/(path.stem+'.compile.stdout')).write_bytes(q.stdout);(output/(path.stem+'.compile.stderr')).write_bytes(q.stderr);assert q.returncode==0,(path,q.stderr)
    objects=[parent/p.name if (parent/p.name).exists() else p for p in sorted((provider/'swap-obj').glob('*.o')) if p.name not in ('macropore.o','headcalc.o','MOD_meteo.o','meteo.o')]
    extra=[p for p in parent.glob('*.o') if not (provider/'swap-obj'/p.name).exists()]
    donor=output/('energy24-donor.exe' if os.name=='nt' else 'energy24-donor');kernel=output/('day_kernel.exe' if os.name=='nt' else 'day_kernel')
    current=[output/(Path(p).stem+'.o') for p in SOURCE_PATHS]+[output/'energy24_temperature.o',output/'macropore.o',output/'headcalc.o',output/'MOD_meteo.o']
    cmd=[str(compiler),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-Wl,--wrap=__mod_integral_MOD_integral','-o',str(donor),*map(str,objects+extra+current),str(provider/'ttutil-obj/libttutil.a')];commands.append(cmd)
    q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45);(output/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
    shutil.copy2(host.executable(parent,'day_kernel'),kernel)
    publisher=parent/('restart_publish.dll' if os.name=='nt' else 'restart_publish.so');assert H(publisher.read_bytes())==meta['identity']['restart_publisher']['library_sha256'];shutil.copyfile(publisher,output/publisher.name)
    result=dict(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),model=MODEL,parent_BUILD=meta,parent_BUILD_sha256=H((parent/'BUILD.json').read_bytes()),compiler_sha256=H(compiler.read_bytes()),optimization=opt,sources={p:H((ROOT/p).read_bytes()) for p in SOURCE_PATHS},adapter_inverse=adapter_identity,native_inverse=native_identity,hydraulic_inverse=hydro_identity,interception_routing_inverse=meteo_identity,corrected_original_units_compiled=1,runtime_sources=runtime_sources(),commands=commands,donor_sha256=H(donor.read_bytes()),kernel_sha256=H(kernel.read_bytes()),legacy_B1_sources_changed=False,original_temperature_object_sha256=H((provider/'swap-obj/temperature.o').read_bytes()),old_unmodified_legacy_units_recompiled=0,reused_component_objects=reused,reused_component_receipt=component_receipt,reused_component_archive=component_provenance,numerical_policy='ENERGY17_WATER_CLOSURE_V1')
    (output/'BUILD.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');return result

def identity(bundle,case,forcing):
    meta=json.loads((bundle/'BUILD.json').read_bytes());assert meta['model']==MODEL and meta['runtime_sources']==runtime_sources()
    for path,pin in meta['sources'].items():assert H((ROOT/path).read_bytes())==pin
    for name,key in [('energy24-donor','donor_sha256'),('day_kernel','kernel_sha256')]:assert H(host.executable(bundle,name).read_bytes())==meta[key]
    parent=meta['parent_BUILD'];project=inputs.load(case,time_step_policy=parent['identity']['time_step_policy'],original_output=True)
    for path,pin in parent['binding']['inputs'].items():assert H((case/path).read_bytes())==pin
    host.validate_restart_publisher(bundle,parent['identity']['restart_publisher'])
    result=dict(case=parent['binding']['case'],inputs=parent['binding']['inputs'],original_water_reference_parent=parent['binding'],build={'restart_publisher':parent['identity']['restart_publisher'],'actual_energy_donor_sha256':meta['donor_sha256'],'actual_kernel_sha256':meta['kernel_sha256'],'actual_energy_sources':meta['sources'],'runtime_sources':meta['runtime_sources'],'numerical_policy':meta['numerical_policy'],'actual_generated_hydraulic_sha256':meta['hydraulic_inverse']['generated_sha256']},energy_model=dict(contract=MODEL,forcing_sha256=H(forcing.read_bytes()),build_sha256=H((bundle/'BUILD.json').read_bytes()),native_magic='S5FW2401',additional_heat_native_bytes=8))
    return result,project

def run(bundle,case,forcing,output,days,*,restart=None,restart_day=0):
    bundle=bundle.resolve();case=case.resolve();forcing=forcing.resolve();output=output.resolve();preflight(case,forcing)
    binding,project=identity(bundle,case,forcing);output.mkdir(exist_ok=False)
    receipt=None;origin=None
    if restart:origin=output/'origin';receipt=host.verify_checkpoint(restart,restart_day,binding,origin)
    env={'SWAP5_ENERGY08':'1','SWAP5_ENERGY24':'1','SWAP5_ENERGY17':'0','SWAP5_ENERGY16':'0','SWAP5_ENERGY08_CONFIG':str(forcing)}
    saved={k:os.environ.get(k) for k in env};os.environ.update(env)
    (output/'BINDING.json').write_text(json.dumps(binding,indent=2)+'\n',encoding='utf8');rows=[];start=time.monotonic()
    try:
        with contextlib.ExitStack() as stack:
            runner=host.DailyHost(stack,host.executable(bundle,'energy24-donor'),host.executable(bundle,'day_kernel'),case,output,[host.ColumnStart('original',restart_day,origin,receipt)],runtime=True,checkpoint_enabled=True,binding=binding,model=project.model,project=project)
            with (output/'daily.jsonl').open('w',encoding='utf8') as journal:
                for day in range(restart_day+1,days+1):
                    row=runner.step(1,checkpoint=True);journal.write(json.dumps(row)+'\n');journal.flush();rows.append(row);assert row['committed'];assert time.monotonic()-start<180
            runner.close()
    finally:
        for k,v in saved.items():
            if v is None:os.environ.pop(k,None)
            else:os.environ[k]=v
    return dict(accepted_days=len(rows),start_day=restart_day,end_day=days,binding=binding)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--project',type=Path,required=True);p.add_argument('--forcing',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--build-bundle',type=Path);p.add_argument('--parent-bundle',type=Path);p.add_argument('--provider-build',type=Path);p.add_argument('--components',type=Path);p.add_argument('--opt',choices=['O0','O2'],default='O2');p.add_argument('--days',type=int,default=2);p.add_argument('--restart',type=Path);p.add_argument('--restart-day',type=int,default=0);p.add_argument('--build-only',action='store_true');a=p.parse_args()
    if a.build_only:
        assert a.parent_bundle and a.provider_build;print(json.dumps(build(a.parent_bundle,a.provider_build,a.output,a.opt,a.project,a.forcing,components=a.components)))
    else:
        assert a.build_bundle;print(json.dumps(run(a.build_bundle,a.project,a.forcing,a.output,a.days,restart=a.restart,restart_day=a.restart_day)))
