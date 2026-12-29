"""Independent wet-leaf inventory plus actual old E20 compiled-caller results."""
import argparse,hashlib,json,shutil,subprocess,sys,time
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy21.components import archive
from app.soil_energy22.render_leaf import render,PATH
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCES=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','src/process/mod_bare_surface_energy15.f90','src/process/mod_dry_canopy_energy19.f90','src/process/mod_pmdirect_swetr0_process.f90','src/process/mod_soil_canopy_energy20.f90']

def observe(body):
    rows=iter(body.decode().splitlines());reports=[]
    refused={9:1901,10:1901,11:1902,12:1902,13:1901,14:1901,15:1903,16:1901,17:1902,18:1902,19:1903,20:1901,21:1902,22:1902,23:1904,24:1902}
    with localcontext() as ctx:
        ctx.prec=100;ex=D.from_float;eps=ex(2**-52);cl=ex(4.18);cv=ex(1.819);latent=D(2501)
        def close(value,expected):assert abs(ex(value)-expected)<=128*eps*max(D(1),abs(expected)),(value,str(expected))
        for k in range(1,25):
            h=next(rows).split();assert h[:2]==['WET22',str(k)] and len(h)==4
            produced=h[3]=='T';assert produced==(k<=8)
            if not produced:
                assert int(h[2])==refused[k];reports.append(dict(case=k,produced=False,status=int(h[2])));continue
            assert int(h[2])==0;v=list(map(float,next(rows).split()));out=list(map(float,next(rows).split()));assert len(v)==15 and len(out)==9
            Q,Hc,Ta,E,Iin,Iout,Tr,lo,hi=map(ex,v[:9]);x=list(map(ex,v[9:11]));withdrawals=list(map(ex,v[11:13]));donors=list(map(ex,v[13:15]));T=ex(out[0])
            assert lo<=T<=hi and all(lo<=t<=hi for t in donors) and all(D(0)<=a<=b for a,b in zip(x,withdrawals))
            root_mass=sum(x,D(0))-E;interception_mass=Iin-Iout
            assert abs(root_mass)<=min(D('1e-10'),128*eps*(sum(x,D(0))+E))
            assert abs(interception_mass)<=min(D('1e-10'),128*eps*(Iin+Iout))
            root=cl*sum((a*b for a,b in zip(x,donors)),D(0));air=Hc*(Ta-T);rain=cl*Iin*Tr;intercepted_vapor=Iout*(latent+cv*T)
            total_vapor=(E+Iout)*(latent+cv*T);residual=Q+air+root+rain-total_vapor
            assert abs(residual)<=D('1e-9')
            assert out[4]==float(root_mass) and out[6]==float(interception_mass)
            for value,expected in zip(out[1:4],[root,air,total_vapor]):close(value,expected)
            close(out[5],residual);close(out[7],rain);close(out[8],intercepted_vapor)
            reports.append(dict(case=k,produced=True,leaf_temperature=float(T),independent_root_water_residual_cm=str(root_mass),independent_interception_water_residual_cm=str(interception_mass),independent_complete_leaf_energy_residual_J_cm2=str(residual),actual_root_energy_J_cm2=str(root),actual_intercepted_rain_energy_J_cm2=str(rain),actual_intercepted_vapor_energy_J_cm2=str(intercepted_vapor)))
        assert next(rows,None) is None
    assert reports[1]['leaf_temperature']<reports[0]['leaf_temperature']<reports[2]['leaf_temperature']
    return reports

def run(output,opt):
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
    output.mkdir(exist_ok=False);start=time.monotonic();source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes())
    z,prefix,old,provenance=archive(opt,pin);expected,inverse=render();assert (ROOT/PATH).read_bytes().replace(b'\r\n',b'\n')==expected
    reused={}
    for path in SOURCES:
        if path==PATH:continue
        baseline=subprocess.check_output(['git','cat-file','blob',old['actual_source']+':'+path],cwd=ROOT)
        assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==baseline.replace(b'\r\n',b'\n'),path
        for suffix in ('.o','.mod'):
            name=Path(path).stem+suffix;body=z.read(prefix+name);(output/name).write_bytes(body);reused[name]=H(body)
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    def command(cmd,label):
        commands.append(cmd);q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr)
        return q.stdout
    command([str(compiler),*flags,'-I',str(output),'-J',str(output),'-c',str(ROOT/PATH)],'compile-leaf')
    command([str(compiler),'-O0',*flags[1:],'-I',str(output),'-J',str(output),'-c',str(ROOT/'tests/nomacro_energy22/leaf_driver.f90')],'compile-neutral-leaf-caller')
    binary=output/'leaf.exe';command([str(compiler),*flags,str(output/'mod_dry_canopy_energy19.o'),str(output/'leaf_driver.o'),'-o',str(binary)],'link-leaf')
    observed=command([str(binary)],'run-leaf');reports=observe(observed)
    for name in ('driver.o','fixture.o'):(output/('old_'+name)).write_bytes(z.read(prefix+name))
    legacy=output/'old-coupled-caller.exe';objects=[output/(Path(p).stem+'.o') for p in SOURCES]
    command([str(compiler),*flags,*map(str,objects),str(output/'old_driver.o'),str(output/'old_fixture.o'),'-o',str(legacy)],'link-actual-old-caller')
    old_out=command([str(legacy)],'run-actual-old-caller');assert old_out==z.read(prefix+'run.stdout')
    result=dict(status='ACTUAL_INSTANTANEOUS_WARM_LEAF_RAIN_VAPOR_LEDGER_AND_OLD_COMPILED_COUPLED_CALLER_LOCAL_PASS',actual_source=source,optimization=opt,compiler_sha256=pin,source_inverse=inverse,observations=reports,positive_controls=8,refusal_controls=16,full_input_result_retry_controls=24,changed_production_units_compiled=1,unchanged_production_dependencies_recompiled=0,reused_production_dependencies=reused,old_compiled_coupled_cases=20,old_compiled_caller_object_sha256=H((output/'old_driver.o').read_bytes()),old_compiled_fixture_object_sha256=H((output/'old_fixture.o').read_bytes()),old_complete_results_sha256=H(old_out),old_caller_objects_recompiled=0,original_component_archive=provenance,original_component_source=old['actual_source'],original_project_periods_executed=0,whole_energy22_qualified=False,whole_Gash_or_Braden_application_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
    (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('source_inverse','observations','reused_production_dependencies')}));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
