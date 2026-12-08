"""Explicit finite pond thermal route; default and Energy16 routes remain separate."""
import argparse,contextlib,hashlib,json,math,os,shutil,subprocess,time
from pathlib import Path
from app.soil_energy08 import original_project as previous
from app.soil_energy17 import render
ROOT=previous.ROOT;host=previous.host;inputs=previous.inputs;H=lambda b:hashlib.sha256(b).hexdigest()
SOURCE_PATHS=[p for p in previous.SOURCE_PATHS if p not in ('app/soil_energy08/original_surface16.f90','app/soil_energy08/original_temperature.f90')]+['src/solver/mod_energy17_water_acceptance.f90','src/process/mod_pond_surface_energy17.f90','src/process/mod_pond_heat_state17.f90','app/soil_energy17/original_surface.f90']
MODEL='original-daily-unvegetated-finite-pond-energy17-v1'
def runtime_sources():
    result=previous.runtime_sources()
    result.update({str(p.relative_to(ROOT)).replace('\\','/'):H(p.read_bytes()) for p in sorted((ROOT/'app/soil_energy17').glob('*.py'))})
    return result

def preflight(case,forcing):
    selected=previous.preflight(case);text=(case/'swap.swp').read_text(encoding='cp1252')
    if inputs.one(text,'SWTOPBHEA',r'[+-]?\d+')!='1':raise ValueError('Energy17 requires atmospheric top heat boundary1')
    if selected.get('SWETR')!=0 or selected.get('SWMETDETAIL',0)!=0:raise ValueError('Energy17 requires daily original Penman meteorology')
    if inputs.one(text,'SWCROP',r'[+-]?\d+')!='0':raise ValueError('Energy17 requires explicitly absent crop')
    lines=forcing.read_text(encoding='utf8').splitlines()
    if len(lines)!=5 or lines[0].strip()!='ENERGY17_POND_SURFACE_V1':raise ValueError('Energy17 requires its complete five-row forcing contract')
    try:
        mode=int(lines[1]);donor=list(map(float,lines[2].split()));reservoir=list(map(float,lines[3].split()));pond=list(map(float,lines[4].split()))
    except ValueError:raise ValueError('Malformed explicit Energy17 forcing') from None
    if mode!=0 or len(donor)!=6 or len(reservoir)!=2 or len(pond)!=2:raise ValueError('Energy17 requires mode0 and all donor/reservoir/initial-pond/film values')
    if not all(math.isfinite(x) for x in donor+reservoir+pond) or any(x<0 for x in pond):raise ValueError('Invalid Energy17 initial pond or film data')
    return selected

def build(parent,provider,output,opt,case,forcing):
    parent=parent.resolve();provider=provider.resolve();output=output.resolve();preflight(case,forcing);output.mkdir(exist_ok=False)
    meta=json.loads((parent/'BUILD.json').read_bytes());compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==meta['identity']['compiler_sha256']
    assert meta['identity']['donor_flags'][0]=='-'+opt and meta['identity']['kernel_flags'][0]=='-'+opt
    for name,pin in meta['binding']['inputs'].items():assert H((case/name).read_bytes())==pin
    for name,pin in meta['identity']['kernel_sources']:assert H((ROOT/name).read_bytes())==pin
    for name,pin in meta['identity']['donor_objects'].items():assert H((provider/'swap-obj'/name).read_bytes())==pin
    for name,pin in meta['identity']['donor_generated'].items():assert H((parent/name).read_bytes())==pin
    adapter,adapter_identity=render.adapter();native,native_identity=render.native((parent/'macropore.f90').read_bytes())
    hydraulic,hydraulic_identity=render.hydraulic((parent/'headcalc.f90').read_bytes())
    (output/'energy17_temperature.f90').write_bytes(adapter);(output/'macropore.f90').write_bytes(native)
    (output/'headcalc.f90').write_bytes(hydraulic)
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    paths=[*[ROOT/p for p in SOURCE_PATHS],output/'energy17_temperature.f90',output/'macropore.f90',output/'headcalc.f90']
    for path in paths:
        cmd=[str(compiler),*flags,'-I',str(output),'-I',str(parent),'-I',str(provider/'swap-obj'),'-I',str(provider/'ttutil-obj'),'-J',str(output),'-c',str(path)];commands.append(cmd)
        q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45);(output/(path.stem+'.compile.stdout')).write_bytes(q.stdout);(output/(path.stem+'.compile.stderr')).write_bytes(q.stderr);assert q.returncode==0,(path,q.stderr)
    objects=[parent/p.name if (parent/p.name).exists() else p for p in sorted((provider/'swap-obj').glob('*.o')) if p.name not in ('macropore.o','headcalc.o')]
    extra=[p for p in parent.glob('*.o') if not (provider/'swap-obj'/p.name).exists()]
    donor=output/('energy17-donor.exe' if os.name=='nt' else 'energy17-donor');kernel=output/('day_kernel.exe' if os.name=='nt' else 'day_kernel')
    cmd=[str(compiler),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',str(donor),*map(str,objects+extra),*[str(output/(path.stem+'.o')) for path in paths],str(provider/'ttutil-obj/libttutil.a')];commands.append(cmd)
    q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45);(output/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
    shutil.copyfile(host.executable(parent,'day_kernel'),kernel)
    publisher=parent/('restart_publish.dll' if os.name=='nt' else 'restart_publish.so');assert H(publisher.read_bytes())==meta['identity']['restart_publisher']['library_sha256'];shutil.copyfile(publisher,output/publisher.name)
    result=dict(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),model=MODEL,parent_BUILD=meta,parent_BUILD_sha256=H((parent/'BUILD.json').read_bytes()),compiler_sha256=H(compiler.read_bytes()),optimization=opt,sources={p:H((ROOT/p).read_bytes()) for p in SOURCE_PATHS},adapter_inverse=adapter_identity,native_inverse=native_identity,runtime_sources=runtime_sources(),commands=commands,donor_sha256=H(donor.read_bytes()),kernel_sha256=H(kernel.read_bytes()),legacy_B1_sources_changed=False,original_temperature_object_sha256=H((provider/'swap-obj/temperature.o').read_bytes()),old_unmodified_legacy_units_recompiled=0,explicit_parent_generated_native_codec_units_recompiled=1)
    result.update(hydraulic_inverse=hydraulic_identity,numerical_policy='ENERGY17_WATER_CLOSURE_V1',explicit_parent_generated_hydraulic_units_recompiled=1)
    (output/'BUILD.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');return result

def identity(bundle,case,forcing):
    meta=json.loads((bundle/'BUILD.json').read_bytes());assert meta['model']==MODEL and meta['runtime_sources']==runtime_sources()
    for path,pin in meta['sources'].items():assert H((ROOT/path).read_bytes())==pin
    for name,key in [('energy17-donor','donor_sha256'),('day_kernel','kernel_sha256')]:assert H(host.executable(bundle,name).read_bytes())==meta[key]
    parent=meta['parent_BUILD'];project=inputs.load(case,time_step_policy=parent['identity']['time_step_policy'],original_output=True)
    for path,pin in parent['binding']['inputs'].items():assert H((case/path).read_bytes())==pin
    host.validate_restart_publisher(bundle,parent['identity']['restart_publisher'])
    result=dict(case=parent['binding']['case'],inputs=parent['binding']['inputs'],original_water_reference_parent=parent['binding'],build={'restart_publisher':parent['identity']['restart_publisher'],'actual_energy_donor_sha256':meta['donor_sha256'],'actual_kernel_sha256':meta['kernel_sha256'],'actual_energy_sources':meta['sources'],'runtime_sources':meta['runtime_sources']},energy_model=dict(contract=MODEL,forcing_sha256=H(forcing.read_bytes()),build_sha256=H((bundle/'BUILD.json').read_bytes()),native_magic='S5EP1701',pond_native_bytes=28))
    result['build'].update(numerical_policy=meta['numerical_policy'],actual_generated_hydraulic_sha256=meta['hydraulic_inverse']['generated_sha256'])
    return result,project

def run(bundle,case,forcing,output,days,*,restart=None,restart_day=0):
    bundle=bundle.resolve();case=case.resolve();forcing=forcing.resolve();output=output.resolve();preflight(case,forcing)
    binding,project=identity(bundle,case,forcing);output.mkdir(exist_ok=False)
    receipt=None;origin=None
    if restart:
        origin=output/'origin';receipt=host.verify_checkpoint(restart,restart_day,binding,origin)
    os.environ['SWAP5_ENERGY08']='1';os.environ['SWAP5_ENERGY17']='1';os.environ['SWAP5_ENERGY16']='0';os.environ['SWAP5_ENERGY08_CONFIG']=str(forcing)
    (output/'BINDING.json').write_text(json.dumps(binding,indent=2)+'\n',encoding='utf8');rows=[];start=time.monotonic()
    with contextlib.ExitStack() as stack:
        runner=host.DailyHost(stack,host.executable(bundle,'energy17-donor'),host.executable(bundle,'day_kernel'),case,output,[host.ColumnStart('original',restart_day,origin,receipt)],runtime=True,checkpoint_enabled=True,binding=binding,model=project.model,project=project)
        with (output/'daily.jsonl').open('w',encoding='utf8') as journal:
            for day in range(restart_day+1,days+1):
                row=runner.step(1,checkpoint=True);journal.write(json.dumps(row)+'\n');journal.flush();rows.append(row);assert row['committed'];assert time.monotonic()-start<180
        runner.close()
    return dict(accepted_days=len(rows),start_day=restart_day,end_day=days,binding=binding)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--project',type=Path,required=True);p.add_argument('--forcing',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--build-bundle',type=Path);p.add_argument('--parent-bundle',type=Path);p.add_argument('--provider-build',type=Path);p.add_argument('--opt',choices=['O0','O2'],default='O2');p.add_argument('--days',type=int,default=2);p.add_argument('--restart',type=Path);p.add_argument('--restart-day',type=int,default=0);p.add_argument('--build-only',action='store_true');a=p.parse_args()
    if a.build_only:
        assert a.parent_bundle and a.provider_build;print(json.dumps(build(a.parent_bundle,a.provider_build,a.output,a.opt,a.project,a.forcing)))
    else:
        assert a.build_bundle;print(json.dumps(run(a.build_bundle,a.project,a.forcing,a.output,a.days,restart=a.restart,restart_day=a.restart_day)))
