"""Independent complete wet external ledger; reuse actually compiled leaf bytes."""
import argparse,ast,hashlib,importlib.util,io,json,shutil,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
from app.soil_energy21.components import archive
from app.soil_energy22.render_leaf import render as leaf_source
from app.soil_energy22.render_coupled import render as coupled_source
SOURCES=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','src/process/mod_bare_surface_energy15.f90','src/process/mod_dry_canopy_energy19.f90','src/process/mod_pmdirect_swetr0_process.f90','src/process/mod_soil_canopy_energy20.f90']

def reference():
    original=subprocess.check_output(['git','cat-file','blob','8bbe16b51e120527b56809f884e9ebe76083215b:tests/nomacro_energy20/run.py'],cwd=ROOT).decode();node=next(n for n in ast.parse(original).body if isinstance(n,ast.FunctionDef) and n.name=='observe')
    source='\n'.join(original.splitlines()[node.lineno-1:node.end_lineno])+'\n';text=source;changes=[]
    def replace(old,new,count=1):
        nonlocal text
        assert text.count(old)==count,(old,text.count(old),count);text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
    replace('range(1,21)','range(1,34)');replace("['COUPLED',str(k)]","['COUPLED22',str(k)]");replace('produced==(k<=8)','produced==(k<=9)')
    replace('if k in (13,14,20):','if k in (14,15,21,26,27,28,29,30,31,32,33):')
    anchor='soil=values(15)'
    replace(anchor,anchor+";wet=values(6);Iin,Iout,Train=map(ex,wet[:3])")
    replace('leaf_vapor=ex(e)*(latent+cv*tl)','leaf_vapor=(ex(e)+Iout)*(latent+cv*tl)')
    replace('leaf_residual=ql+leaf_air+root-leaf_vapor','leaf_residual=ql+leaf_air+root+cl*Iin*Train-leaf_vapor')
    anchor='combined=sum(du)-external-qs-ql-soil_air-leaf_air-rain_energy+soil_vapor+leaf_vapor+runoff_energy'
    replace(anchor,anchor+'-cl*Iin*Train')
    anchor="for v in [skin_residual,leaf_residual,combined]:"
    replace(anchor,"inter_mass=Iin-Iout\n   assert abs(inter_mass)<=min(D('1e-10'),D(128)*eps*(Iin+Iout))\n   assert wet[3]==float(inter_mass)\n   close(wet[4],cl*Iin*Train);close(wet[5],Iout*(latent+cv*tl))\n   if k==1:assert abs(cl*Iin*Train)>limit and abs(Iout*(latent+cv*tl))>limit\n   "+anchor)
    replace('complete_external_residual=str(combined),actual_root_energy=', 'complete_external_residual=str(combined),interception_water_residual=str(inter_mass),intercepted_rain_energy=str(cl*Iin*Train),intercepted_vapor_energy=str(Iout*(latent+cv*tl)),actual_root_energy=')
    reverse=text
    for q in reversed(changes):reverse=reverse.replace(q['new'],q['old'])
    assert reverse==source
    namespace={};exec('from decimal import Decimal as D,localcontext\n'+text,namespace)
    return namespace['observe'],('from decimal import Decimal as D,localcontext\n'+text).encode(),dict(original_independent_reference_sha256=H(source.encode()),extended_reference_sha256=H(text.encode()),complete_inverse=True,changes=changes,role='Original independent 100-digit inventory/operator reference plus explicit intercepted-rain/vapor terms; no production result residual is used to assemble whole external energy')

def run(output,opt,compiled_components=None):
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
    output.mkdir(exist_ok=False);start=time.monotonic();source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes())
    z,prefix,old,provenance=archive(opt,pin)
    if compiled_components:
        compiled_components=compiled_components.resolve();built=json.loads((compiled_components/'BUILD.json').read_bytes())
        assert built['compiler_sha256']==pin and built['optimization']==opt
        for path in SOURCES:assert built['sources'][path]==H((ROOT/path).read_bytes())
    else:
        checkpoint=subprocess.check_output(['git','cat-file','blob','17601cbcd99064954c38ff1ce6e0759abf7d781e:integration/nomacro-energy22/RAW/ENERGY22_COMPONENT_CHECKPOINT01.zip'],cwd=ROOT)
        assert H(checkpoint)=='39d5ea66e9abcec70406e368074c7d342c6e005c4da5120f2284da5a4a4f0278';leaf_zip=zipfile.ZipFile(io.BytesIO(checkpoint));assert leaf_zip.testzip() is None
        leaf_prefix='local/'+opt+'/leaf/';leaf_report=json.loads(leaf_zip.read(leaf_prefix+'RESULT.json'));assert leaf_report['compiler_sha256']==pin and leaf_report['actual_source']=='c932df0e402fcf478e1b47ccc6faa8b4ea2648b2'
    expected,leaf_inverse=leaf_source();assert (ROOT/'src/process/mod_dry_canopy_energy19.f90').read_bytes().replace(b'\r\n',b'\n')==expected
    expected,coupled_inverse=coupled_source();assert (ROOT/'src/process/mod_soil_canopy_energy20.f90').read_bytes().replace(b'\r\n',b'\n')==expected
    reused={}
    for path in SOURCES:
        name=Path(path).stem
        if name=='mod_soil_canopy_energy20' and not compiled_components:continue
        if name not in ('mod_dry_canopy_energy19','mod_soil_canopy_energy20'):
            baseline=subprocess.check_output(['git','cat-file','blob',old['actual_source']+':'+path],cwd=ROOT);assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==baseline.replace(b'\r\n',b'\n')
        for suffix in ('.o','.mod'):
            key=name+suffix
            if compiled_components:
                b=(compiled_components/key).read_bytes();assert H(b)==built['reused_component_objects'][key]
            else:b=leaf_zip.read(leaf_prefix+key) if name=='mod_dry_canopy_energy19' else z.read(prefix+key)
            (output/key).write_bytes(b);reused[key]=H(b)
    for original_name,target in [('fixture.o','fixture.o'),('fixture_energy20.mod','fixture_energy20.mod'),('driver.o','old_driver.o')]:
        (output/target).write_bytes(z.read(prefix+original_name))
    s=importlib.util.spec_from_file_location('wet22_coupled_driver',Path(__file__).with_name('render_coupled_driver.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);driver,driver_identity=m.render();(output/'coupled_driver.f90').write_bytes(driver)
    observe,oracle,oracle_identity=reference();(output/'REFERENCE_OBSERVER.py').write_bytes(oracle)
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    def command(cmd,label):
        commands.append(cmd);q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr)
        return q.stdout
    if not compiled_components:command([str(compiler),*flags,'-I',str(output),'-J',str(output),'-c',str(ROOT/'src/process/mod_soil_canopy_energy20.f90')],'compile-coupled')
    command([str(compiler),'-O0',*flags[1:],'-I',str(output),'-J',str(output),'-c',str(output/'coupled_driver.f90')],'compile-neutral-coupled-caller')
    objects=[str(output/(Path(p).stem+'.o')) for p in SOURCES];binary=output/'coupled.exe'
    command([str(compiler),*flags,*objects,str(output/'fixture.o'),str(output/'coupled_driver.o'),'-o',str(binary)],'link-coupled')
    body=command([str(binary)],'run-coupled');observations=observe(body)
    legacy=output/'old-coupled-caller.exe';command([str(compiler),*flags,*objects,str(output/'fixture.o'),str(output/'old_driver.o'),'-o',str(legacy)],'link-actual-old-caller')
    old_out=command([str(legacy)],'run-actual-old-caller');assert old_out==z.read(prefix+'run.stdout')
    result=dict(status='ACTUAL_ONE_SOIL_TRIAL_WET_LEAF_COMPLETE_EXTERNAL_LATE_REFUSAL_AND_OLD_CALLER_LOCAL_PASS',actual_source=source,optimization=opt,compiler_sha256=pin,source_inverse=coupled_inverse,leaf_source_inverse=leaf_inverse,driver_identity=driver_identity,independent_reference_inverse=oracle_identity,observations=observations,positive_controls=9,refusal_controls=24,full_input_result_retry_controls=33,late_leaf_refusals_after_actual_soil=11,actual_soil_solve_calls_in_one_shared_body=1,changed_production_units_compiled=1,reused_new_leaf_producer='c932df0e402fcf478e1b47ccc6faa8b4ea2648b2',reused_new_leaf_data='17601cbcd99064954c38ff1ce6e0759abf7d781e',reused_dependency_bytes=reused,old_compiled_coupled_cases=20,old_caller_objects_recompiled=0,old_compiled_caller_sha256=H((output/'old_driver.o').read_bytes()),old_complete_results_sha256=H(old_out),original_component_archive=provenance,original_project_periods_executed=0,whole_energy22_qualified=False,whole_Gash_or_Braden_application_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
    if compiled_components:
        result.update(changed_production_units_compiled=0,reused_new_leaf_producer=built['actual_source'],reused_new_leaf_data=None,reused_actual_component_BUILD_sha256=H((compiled_components/'BUILD.json').read_bytes()),reused_actual_component_producer=built['actual_source'])
    (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('source_inverse','leaf_source_inverse','driver_identity','independent_reference_inverse','observations','reused_dependency_bytes')}));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
