"""Small new application link; exact old provider/kernel retained as old inputs."""
import argparse,hashlib,json,pathlib,re,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host,experimental_project
from tests.nomacro_energy28 import render
from app.soil_energy17.render import hydraulic
from time_event_closure import source as event_source,metadata as event_metadata
H=lambda b:hashlib.sha256(b).hexdigest()
BASE='a1b92baadcd1df91963de3ce7c1afd7aa0061ab0'
PHYSICS=['src/transaction/mod_transaction_reference.f90','src/solver/mod_soil_water_solver_contract.f90',
 'src/solver/mod_process_hydraulic_view.f90','src/process/mod_soil_temperature_contract.f90',
 'src/process/mod_restricted_soil_temperature.f90','src/process/mod_linear_mixture_sensible_storage.f90',
 'src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90',
 'src/process/mod_snow_process.f90','src/process/mod_phase_energy13.f90','src/process/mod_snow_phase_energy18.f90',
 'src/process/mod_bare_surface_energy15.f90','src/process/mod_pmdirect_swetr0_process.f90',
 'src/process/mod_reference_et_demand_process.f90','app/soil_energy08/packet.f90','app/soil_energy08/original_surface16.f90',
 'src/solver/mod_energy17_water_acceptance.f90','app/soil_energy28/runtime.f90']
def build(recovered,case,output,opt):
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
    assert not output.exists();output.mkdir()
    old=json.loads((recovered/'REUSED.json').read_bytes());provider=recovered/'provider';parent=recovered/'parent'
    compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes())
    assert old['compiler_sha256']==pin and old['optimization']==opt
    for name,p in old['files'].items():assert H((recovered/name).read_bytes())==p['sha256']
    for source in PHYSICS[:-1]:
        assert (ROOT/source).read_bytes().replace(b'\r\n',b'\n')==subprocess.check_output(['git','cat-file','blob',BASE+':'+source],cwd=ROOT)
    project=experimental_project.load(case,original_output=True)
    selected=experimental_project.switches((case/'swap.swp').read_text(encoding='cp1252'))
    required=dict(SWSNOW=1,SWCROP=0,SWETR=1,SWDIVIDE=0,SWMACRO=0,SWTILL=0,SWFROST=0,SWSOLU=0,SWHEA=1,SWCALT=2,SWTOPBHEA=1,SWBOTBHEA=1)
    assert all(selected.get(k,0)==v for k,v in required.items())
    emitted=daily_host.build(provider,output,budget_retry=True,runtime_checkpoint=True,
        kernel_opt=opt,donor_opt=opt,project=project,source_only=True)
    (output/'ORIGINAL_EMISSION.json').write_text(json.dumps(emitted,indent=2)+'\n')
    changes={}
    for name,method in [('swap',render.swap),('swap_main',render.main),('macropore',render.native),('headcalc',hydraulic)]:
        path=output/(name+'.f90');body,proof=method(path.read_bytes());path.write_bytes(body);changes[name]=proof
    temperature,proof=render.temperature((ROOT/'app/soil_energy08/original_temperature.f90').read_bytes())
    (output/'original_temperature28.f90').write_bytes(temperature);changes['original_temperature28']=proof
    # This profile uses the literal generic strict-water receipt, not a rendered
    # lower-boundary variant. The factory compiles that source from APP directly.
    (output/'hybrid_step_budget.f90').write_bytes((ROOT/'app/hybrid_water/hybrid_step_budget.f90').read_bytes())
    # Explicit selected numerical layer, already source-bound as the immutable
    # TIME-EVENT-CLOSURE-01 correction. Do not silently relax the daily mass/
    # energy/duration gates to accept the original DTCRIT-shortened day.
    original_clock=(provider/'build/swap-selected/timecontrol.f90').read_bytes()
    (output/'timecontrol.f90').write_bytes(event_source(original_clock))
    changes['timecontrol']=event_metadata(original_clock)
    (output/'TRANSFORMATIONS.json').write_text(json.dumps(changes,indent=2)+'\n')
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all']
    includes=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)]
    sources={p:H((ROOT/p).read_bytes()) for p in PHYSICS+['app/soil_energy08/original_temperature.f90','tests/nomacro_energy28/render.py','tests/nomacro_energy28/build.py']}
    meta=dict(status='BEFORE_COMPILE_NEW_APPLICATION_NO_MODEL',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
        compiler_sha256=pin,optimization=opt,sources=sources,original_recovery_sha256=H((recovered/'REUSED.json').read_bytes()),
        original_recovery_provenance=old['provenance'],original_compiled_provider_source=old['original_compiled_source'],
        input_inventory=dict(experimental_project.inventory(case)),generated={p.name:H(p.read_bytes()) for p in output.glob('*.f90')},
        old_model_periods_repeated=0,legacy_B1_source_archives_changed=False,
        explicit_selected_TIME_EVENT_CLOSURE_01=event_metadata(original_clock),
        original_project_time_step_descriptor=project.time_step_policy,
        composite_numerical_policy='E28-original-day-seed-plus-explicit-TIME-EVENT-CLOSURE-01',whole_SWAP_energy_qualified=False)
    (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');commands=[]
    def command(cmd,label):
        commands.append(list(map(str,cmd)));q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60)
        (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr)
        (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n')
        assert q.returncode==0,(label,q.returncode,q.stderr.decode(errors='replace'))
    for source in PHYSICS:command([str(compiler),*flags,*includes,'-c',str(ROOT/source)],pathlib.Path(source).stem)
    generated=['timecontrol.f90',*emitted['generated']]
    for late in ('headcalc.f90','swap.f90','swap_main.f90'):generated.remove(late)
    generated+=['hybrid_step_budget.f90','swap.f90','headcalc.f90','swap_main.f90','original_temperature28.f90']
    reused={}
    for name in generated:
        path=output/name;oldpath=parent/name
        if oldpath.exists() and path.read_bytes().replace(b'\r\n',b'\n')==oldpath.read_bytes().replace(b'\r\n',b'\n'):
            obj=oldpath.with_suffix('.o');assert obj.exists()
            modules=re.findall(r'(?mi)^\s*module\s+((?!procedure\b)\w+)',path.read_text(encoding='cp1252'))
            for f in [obj,*[parent/(module.lower()+'.mod') for module in modules]]:
                assert f.is_file(),str(f)
                shutil.copyfile(f,output/f.name)
            reused[name]=dict(original_source_sha256=H(oldpath.read_bytes()),original_object_sha256=H(obj.read_bytes()))
        else:command([str(compiler),*emitted['donor_flags'],*includes,'-c',str(path)],path.stem)
    replacements={p.name:p for p in output.glob('*.o')}
    original=list(sorted((provider/'build/swap-obj').glob('*.o')))
    objects=[replacements.pop(p.name,p) for p in original]+list(replacements.values())
    donor=daily_host.executable(output,'energy28-donor')
    command([str(compiler),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',str(donor),*map(str,objects),str(provider/'build/ttutil-obj/libttutil.a')],'link')
    kernel=daily_host.executable(parent,'day_kernel');shutil.copy2(kernel,output/kernel.name)
    publisher=parent/('restart_publish.dll' if sys.platform=='win32' else 'restart_publish.so');shutil.copyfile(publisher,output/publisher.name)
    meta.update(status='NEW_APPLICATION_LINKED_NOT_MODEL_QUALIFIED',commands=commands,reused_generated=reused,
        restart_publisher=old['original_parent_BUILD']['identity']['restart_publisher'],
        donor_sha256=H(donor.read_bytes()),kernel_sha256=H(kernel.read_bytes()),kernel_recompiled=False,
        original_provider_recompiled=False,compiler_executions=len(commands),model_executions=0,
        objects={p.name:H(p.read_bytes()) for p in objects},
        runtime_sources={str(p.relative_to(ROOT)).replace('\\','/'):H(p.read_bytes()) for p in (ROOT/'app/hybrid_water').glob('*.py')})
    (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(json.dumps({k:meta[k] for k in ('status','actual_source','compiler_executions','model_executions','donor_sha256','kernel_recompiled','original_provider_recompiled')}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--recovered',type=pathlib.Path,required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True)
    a=p.parse_args();build(a.recovered.resolve(),a.case.resolve(),a.output.resolve(),a.opt)
