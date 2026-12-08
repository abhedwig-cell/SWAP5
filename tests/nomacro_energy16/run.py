"""Actual original adapter coupling, independent soil and skin residuals."""
import argparse,hashlib,importlib.util,json,os,shutil,subprocess,sys,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from build import ROOT,SOURCES,H,build
sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import frames
spec=importlib.util.spec_from_file_location('energy16_soil_reference',ROOT/'reference/soil-energy08/oracle.py')
reference=importlib.util.module_from_spec(spec);spec.loader.exec_module(reference)
def observe(directory,count):
    soil=list(frames(directory/'energy08-trace.txt'));skin=(directory/'energy16-surface.txt').read_text().splitlines()
    assert len(soil)==len(skin)==count
    observed=[]
    for (time0,dt,c,q),line in zip(soil,skin):
        parts=line.split();assert parts[0]=='ENERGY16_SURFACE' and len(parts)==21
        v=list(map(float,parts[1:]));assert v[:2]==[time0,dt]
        radiation,h,ta=v[2:5];rad,air,k,rain,tr,evap,runoff,ts=v[5:13]
        assert c['contact'][0]==k and c['contact_t'][0]==c['water_boundary_t'][0]==ts
        assert abs(rad-radiation*dt/1e4)<1e-12 and abs(air-h*dt*86400/1e4)<1e-12
        cp=4.18;cv=1.819;latent=2501.
        independent=reference.solve(c,q['temperature'])
        assert max(abs(D(x)) for x in independent['cell_residual']+[independent['column_residual']])<D('1e-9')
        with localcontext() as ctx:
            ctx.prec=100;ex=D.from_float
            inflow=max(c['water_face'][0],0.);up=max(-c['water_face'][0],0.)
            mass=ex(rain)+ex(up)-ex(inflow)-ex(evap)-ex(runoff)
            sensible=ex(air)*(ex(ta)-ex(ts));rainh=ex(cp)*ex(rain)*ex(tr)
            vaporh=ex(evap)*(ex(latent)+ex(cv)*ex(ts));runh=ex(cp)*ex(runoff)*ex(ts)
            conduction=ex(k)*(ex(ts)-ex(q['temperature'][0]))
            water=ex(cp)*(ex(inflow)*ex(ts)-ex(up)*ex(q['temperature'][0]))
            residual=ex(rad)+sensible+rainh-vaporh-runh-conduction-water
            total=D(independent['column_residual'])-residual
            assert abs(mass)<D('1e-12') and abs(residual)<D('1e-9') and abs(total)<D('1e-9')
            assert abs(v[18])<=1e-9 and abs(v[19])<=1e-9
            observed.append(dict(surface_mass_residual_cm=str(mass),surface_energy_residual_J_cm2=str(residual),
              combined_energy_residual_J_cm2=str(total),soil_reference=independent,surface_temperature_c=ts,
              actual_radiation_J_m2_day=radiation,actual_air_conductance_W_m2_K=h,actual_water_amounts_cm=[rain,evap,runoff]))
    if count==2:
        assert soil[0]==soil[1] and skin[0]==skin[1]
        assert (directory/'DIRECT_CONTROL_STATE.bin').read_bytes()==(directory/'RETRY_STATE.bin').read_bytes()
    return observed
def run(output,opt,reuse=False,energy12=False):
    start=time.monotonic();output.mkdir(parents=True,exist_ok=True)
    if reuse:
        identity=json.loads((output/'BUILD.json').read_bytes())
        assert all(H((ROOT/p).read_bytes())==pin for p,pin in identity['source_sha256'].items())
        compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==identity['compiler_sha256']
        for path,pin in identity['recovered_provider'].items():assert H((output/'provider'/path).read_bytes())==pin
        objects=[p for p in sorted((output/'provider/swap-obj').glob('*.o')) if str(p) not in identity['original_main_excluded']]
    else:identity,compiler,objects=build(output,opt,energy12)
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    default=(ROOT/'tests/nomacro_energy14/driver.f90').read_bytes().replace(b"name='energy14_parent_entry'",b"name='energy16_parent_entry'",1)
    (output/'default-driver.f90').write_bytes(default)
    native={}
    for name,source in [('coupled',ROOT/'tests/nomacro_energy16/driver.f90'),('default',output/'default-driver.f90')]:
        binary=output/(name+('.exe' if os.name=='nt' else ''))
        command=[str(compiler),*flags,'-I',str(output),'-I',str(output/'provider/swap-obj'),str(source),
          '-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature',*map(str,objects),
          *map(str,sorted(output.glob('*.o'))),str(output/'provider/ttutil-obj/libttutil.a'),'-o',str(binary)]
        commands.append(command);q=subprocess.run(command,cwd=output,capture_output=True,timeout=45)
        (output/(name+'.link.stdout')).write_bytes(q.stdout);(output/(name+'.link.stderr')).write_bytes(q.stderr)
        assert q.returncode==0,q.stderr.decode(errors='replace');native[name]=binary
    oldcfg=output/'default-config.txt';oldcfg.write_text('ENERGY08_LOCAL_DISPLACEMENT_V1\n0\n15 12 10 8 7 9\n15 8\n',encoding='utf8')
    newcfg=output/'coupled-config.txt';newcfg.write_text('ENERGY16_BARE_SURFACE_V1\n0\n15 12 10 8 7 9\n15 8\n',encoding='utf8')
    def execute(name,which,mode,top,bottom,label='none',branch=0):
        d=output/name;d.mkdir(exist_ok=False)
        coupled=which=='coupled';cfg=newcfg if coupled else oldcfg
        env=dict(os.environ,SWAP5_ENERGY08='1',SWAP5_ENERGY16='1' if coupled else '0',SWAP5_ENERGY08_CONFIG=str(cfg),OMP_NUM_THREADS='1',OMP_DYNAMIC='false')
        cmd=[str(native[which]),mode,str(top),str(bottom),label]+([str(branch)] if coupled else [])
        (d/'INVOCATION.json').write_text(json.dumps(dict(command=cmd,binary_sha256=H(native[which].read_bytes()),forcing_sha256=H(cfg.read_bytes()),
          explicit_model='Energy16' if coupled else 'admitted_Energy14_default',scope='LABELLED_REAL_ORIGINAL_THERMAL_STEP_NOT_HISTORICAL_PERIOD'),indent=2)+'\n')
        q=subprocess.run(cmd,cwd=d,env=env,capture_output=True,timeout=15)
        (d/'stdout').write_bytes(q.stdout);(d/'stderr').write_bytes(q.stderr);assert q.returncode==0,(name,q.stdout,q.stderr)
        return d
    preservation={}
    for top in (1,2,3,4):
        for bottom in (1,2):
            old=execute(f'old-{top}-{bottom}','default','parent',top,bottom)
            new=execute(f'default-{top}-{bottom}','default','checked',top,bottom)
            names=['DIRECT_CONTROL_STATE.bin','CONTROL_VALUES.txt','energy08-trace.txt']
            if bottom==2:names.append('energy11-bottom.txt')
            if top==3:names.append('energy10-boundary.txt')
            if top==4:names.append('energy12-constraint.txt')
            for n in names:assert (old/n).read_bytes()==(new/n).read_bytes(),(top,bottom,n)
            preservation[f'{top}-{bottom}']={n:H((new/n).read_bytes()) for n in names}
    cases=[('dry',0,1),('evap',1,1),('gross',0,2),('gross',1,2),('runoff',1,2),('rain',0,1)]
    positive={}
    for label,branch,bottom in cases:
        name=f'coupled-{label}-{branch}-{bottom}';d=execute(name,'coupled','checked',1,bottom,label,branch)
        positive[name]=observe(d,1)
    negative={}
    for label,branch,bottom in [('refuse-surface-mass',0,2),('refuse-meteo',1,2),('refuse-pond',0,1),('refuse-air',1,1),('refuse-water',0,2)]:
        name=f'{label}-{branch}-{bottom}';d=execute(name,'coupled','checked',1,bottom,label,branch)
        observations=observe(d,2)
        assert (d/'REFUSAL_PHYSICAL_BEFORE.bin').read_bytes()==(d/'REFUSAL_PHYSICAL_AFTER.bin').read_bytes()
        assert (d/'REFUSAL_INPUT_BEFORE.bin').read_bytes()==(d/'REFUSAL_INPUT_AFTER.bin').read_bytes()
        assert (d/'UNWRAPPED_ORIGINAL_MUTATED.bin').read_bytes()!=(d/'REFUSAL_PHYSICAL_BEFORE.bin').read_bytes()
        negative[name]=dict(observations=observations,restored_thermal_bytes=(d/'REFUSAL_PHYSICAL_AFTER.bin').stat().st_size,
          unchanged_input_bytes=(d/'REFUSAL_INPUT_AFTER.bin').stat().st_size,exact_retry=True)
    result=dict(status='ACTUAL_ORIGINAL_DAILY_METEO_WATER_COUPLED_ENERGY_AND_MANAGED_ROLLBACK_LOCAL_PASS',
      actual_driver_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_build_source=identity['actual_source'],
      optimization=opt,compiler_sha256=identity['compiler_sha256'],sources=identity['source_sha256'],commands=commands,
      positive=positive,negative=negative,default_parent_preservation=preservation,
      original_Penman_intermediate_reference_pending=True,complete_native_cold_and_public_binding_pending=True,
      original_model_periods_repeated=0,production_legacy_units_recompiled=0,whole_SWAP_energy_qualified=False,
      global_historical_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,
      feedback_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['positive','negative','default_parent_preservation','commands','sources']}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--reuse',action='store_true');p.add_argument('--provider-energy12',action='store_true');a=p.parse_args();run(a.output.resolve(),a.opt,a.reuse,a.provider_energy12)
