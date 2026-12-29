"""Independent original native HTTP reader; no compiler or model execution."""
import argparse,hashlib,importlib.util,io,json,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy22.components import archive as component_archive
from app.soil_energy22.render import adapter
SCI='15243a18e8e653907068ecd36c6ac343b697fb23';H=lambda b:hashlib.sha256(b).hexdigest()

def load(name):
    s=importlib.util.spec_from_file_location('energy22_http_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def blob(path):return subprocess.check_output(['git','cat-file','blob',SCI+':'+path],cwd=ROOT)
def pin_source(path,pin):
    b=blob(path);assert pin in {H(b),H(b.replace(b'\n',b'\r\n'))},path

def read(body,artifact_id,sha,inspection):
    assert H(body)==sha;inspection.mkdir(exist_ok=False)
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        assert z.testzip() is None
        inventory={n:dict(bytes=z.getinfo(n).file_size,sha256=H(z.read(n))) for n in z.namelist() if not n.endswith('/')}
        report=json.loads(z.read('RESULT.json'));source=json.loads(z.read('SOURCE.json'));application=json.loads(z.read('native/RESULT.json'));rollback=json.loads(z.read('rollback/RESULT.json'));build=json.loads(z.read('native/energy/BUILD.json'))
        assert report['actual_source']==source['actual_head']==application['actual_source']==application['actual_build_source']==rollback['actual_reader_source']==rollback['actual_bundle_source']==build['actual_source']==SCI
        compiler=report['compiler_sha256'];opt=report['optimization']
        hosts={'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6':'Windows','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e':'Ubuntu'}
        assert compiler in hosts and opt in ('O0','O2')
        assert build['compiler_sha256']==rollback['compiler_sha256']==compiler and build['optimization']==rollback['optimization']==opt
        for r in (report,application,rollback):
            assert not r['whole_SWAP_energy_qualified'] and not r['canonical_admitted'] and r['old_model_periods_repeated']==r['excluded_pair_actual_selections']==0
        assert not report['universal_private_water_crop_rollback_qualified'] and report['unchanged_E20_component_physics_recompiled']==0
        for path,pin in build['sources'].items():pin_source(path,pin)
        for path,pin in build['runtime_sources'].items():pin_source(path,pin)
        parent=build['parent_BUILD']['identity'];assert parent['compiler_sha256']==compiler and parent['kernel_flags'][0]==parent['donor_flags'][0]=='-'+opt
        for path,pin in parent['kernel_sources']:pin_source(path,pin)
        original,zprefix,receipt,provenance=component_archive(opt,compiler)
        assert build['reused_component_receipt']['provenance']['unchanged_E20']==provenance and len(build['reused_component_objects'])==14
        assert build['reused_component_receipt']['production_compiles']==2 and build['reused_component_receipt']['unchanged_physics_compiles']==0
        for name,pin in build['reused_component_objects'].items():
            assert H(z.read('native/energy/'+name))==pin
            if not name.startswith(('mod_dry_canopy_energy19.','mod_soil_canopy_energy20.')):assert z.read('native/energy/'+name)==original.read(zprefix+name)
        from app.soil_energy22.render_interception import source as corrected_meteo
        generated_meteo,meteo_inverse=corrected_meteo();assert z.read('native/energy/MOD_meteo.f90')==generated_meteo and build['interception_routing_inverse']==meteo_inverse
        assert build['corrected_original_units_compiled']==1 and build['old_unmodified_legacy_units_recompiled']==0
        component=json.loads(z.read('coupled/RESULT.json'));assert component['actual_source']==SCI and component['reused_actual_component_producer']==SCI and component['changed_production_units_compiled']==0
        assert component['compiler_sha256']==compiler and component['optimization']==opt
        from tests.nomacro_energy22.coupled import reference
        observer,observer_source,_=reference();assert z.read('coupled/REFERENCE_OBSERVER.py')==observer_source
        assert observer(z.read('coupled/run-coupled.stdout'))==component['observations']
        assert component['positive_controls']==9 and component['refusal_controls']==24 and component['full_input_result_retry_controls']==33 and component['late_leaf_refusals_after_actual_soil']==11
        assert z.read('coupled/run-actual-old-caller.stdout')==original.read(zprefix+'run.stdout')
        for name,pin in component['reused_dependency_bytes'].items():assert H(z.read('coupled/'+name))==pin==build['reused_component_objects'][name]
        for name in ('fixture.o','fixture_energy20.mod'):assert z.read('coupled/'+name)==original.read(zprefix+name)
        assert z.read('coupled/old_driver.o')==original.read(zprefix+'driver.o')
        generated,inverse=adapter();assert z.read('native/energy/energy22_temperature.f90')==generated and build['adapter_inverse']==inverse
        for key,name in [('donor_sha256','energy22-donor'),('kernel_sha256','day_kernel')]:
            path='native/energy/'+name+('.exe' if hosts[compiler]=='Windows' else '');assert H(z.read(path))==build[key]
        assert H(z.read('native/provider/build/swap-obj/temperature.o'))==build['original_temperature_object_sha256']
        prepared=json.loads(z.read('native/provider/PREPARED.json'));assert prepared['toolchain']['gfortran']['sha256']==compiler and prepared['original_model_executions']==prepared['active_macro_executions']==0
        for path,pin in prepared['provider_files'].items():assert H(z.read('native/provider/'+path))==pin
        def observe(prefix):
            d=inspection/prefix;d.mkdir(parents=True)
            for name in ('energy08-trace.txt','energy22-surface.txt','energy22-original-input.txt'):(d/name).write_bytes(z.read(prefix+'/'+name))
            return load('native').observe(d)
        observations={kind:observe('native/'+kind+'/original') for kind in ('full','cold')}
        assert observations==application['observations']
        def endpoint(kind,day):
            with zipfile.ZipFile(io.BytesIO(z.read('native/'+kind+'/accepted-column-1-day-'+str(day)+'.zip'))) as c:
                return {n:c.read(n) for n in ('result.end','macro.bin')}
        assert endpoint('full',3)==endpoint('cold',3)
        assert application['exact_surface_leaf_root_cold_suffix'] and application['wrong_model_only_refusal']
        for label,stored in rollback['observations'].items():
            actual=observe('rollback/'+label);assert actual==stored['observation']
            if label.startswith('refuse-'):
                prefix='rollback/'+label+'/'
                for kind in ('INPUT','PHYSICAL'):assert z.read(prefix+'REFUSAL_'+kind+'_BEFORE.bin')==z.read(prefix+'REFUSAL_'+kind+'_AFTER.bin')
                assert z.read(prefix+'UNWRAPPED_ORIGINAL_MUTATED.bin')!=z.read(prefix+'REFUSAL_PHYSICAL_BEFORE.bin')
                assert z.read(prefix+'DIRECT_CONTROL_STATE.bin')==z.read(prefix+'RETRY_STATE.bin')
        assert rollback['positive_contexts']==6 and rollback['managed_refusals']==10 and rollback['late_leaf_refusals']==2
        assert H(z.read('rollback/rollback'+('.exe' if hosts[compiler]=='Windows' else '')))==rollback['binary_sha256']
        roles=json.loads(z.read('native/INPUT_ROLES.json'));assert roles['excluded_pair_actual_selections']==0
        for name,pin in roles['controlled'].items():assert H(z.read('native/case/'+name))==pin
        for name,pin in roles['original'].items():pin_source('reference/swap-4.3.1/projects/1.hupselbrook/'+name,pin)
        assert roles['original']['maize.crp']!=roles['controlled']['maize.crp']
        from decimal import Decimal as D
        maximum=max(D(r['maximum_absolute_residuals']['whole']) for r in observations.values())
        result=dict(status='INDEPENDENT_ORIGINAL_NATIVE_INSTANTANEOUS_WET_CROP_COMPLETE_ENERGY_ROLLBACK_HTTP_PASS',artifact_id=artifact_id,sha256=sha,bytes=len(body),actual_scientific_source=SCI,host=hosts[compiler],optimization=opt,compiler_sha256=compiler,compiler_version=report['compiler_version'],observations=observations,managed_refusals=10,actual_late_leaf_refusals=2,actual_wet_coupled_positive_controls=9,actual_wet_coupled_refusals=24,actual_wet_coupled_retries=33,actual_wet_coupled_late_refusals=11,whole_original_Gash_application_qualified=False,full_original_input_and_thermal_restore_and_exact_retry=True,complete_native_endpoint_bytes_exact=True,largest_independent_complete_external_residual_J_cm2=str(maximum),whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,universal_private_water_crop_rollback_qualified=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,files=inventory)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--zip',type=Path,required=True);p.add_argument('--id',type=int,required=True);p.add_argument('--sha256',required=True);p.add_argument('--inspection',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=read(a.zip.read_bytes(),a.id,a.sha256,a.inspection);a.output.write_text(json.dumps(r,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in r.items() if k not in ('files','observations')}))
