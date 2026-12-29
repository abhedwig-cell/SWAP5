"""Reversible original HTTP reader extension; no numerical model execution."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='8bbe16b51e120527b56809f884e9ebe76083215b';H=lambda b:hashlib.sha256(b).hexdigest()
def render():
 original=subprocess.check_output(['git','cat-file','blob',BASE+':tests/nomacro_energy21/read_http.py'],cwd=ROOT).decode();text=original;changes=[]
 def replace(old,new,count=1):
  nonlocal text
  assert text.count(old)==count,(old,text.count(old),count);text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
 for old,new in [('energy21','energy22'),('Energy21','Energy22'),('ENERGY21','ENERGY22')]:
  if text.count(old):replace(old,new,text.count(old))
 replace("SCI='e06ff9fa6808e061ecf3207384572b61f084fb68'","SCI='15243a18e8e653907068ecd36c6ac343b697fb23'")
 replace("assert build['reused_component_receipt']==receipt and build['reused_component_archive']==provenance and len(build['reused_component_objects'])==14",'''assert build['reused_component_receipt']['provenance']['unchanged_E20']==provenance and len(build['reused_component_objects'])==14
        assert build['reused_component_receipt']['production_compiles']==2 and build['reused_component_receipt']['unchanged_physics_compiles']==0''')
 replace("for name,pin in build['reused_component_objects'].items():assert H(z.read('native/energy/'+name))==pin and z.read('native/energy/'+name)==original.read(zprefix+name)",'''for name,pin in build['reused_component_objects'].items():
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
        assert z.read('coupled/old_driver.o')==original.read(zprefix+'driver.o')''')
 replace("endpoint('full',2)==endpoint('cold',2)","endpoint('full',3)==endpoint('cold',3)")
 replace("rollback['positive_contexts']==5","rollback['positive_contexts']==6")
 replace("INDEPENDENT_ORIGINAL_NATIVE_DRY_SIMPLE_CROP_COMPLETE_ENERGY_ROLLBACK_HTTP_PASS","INDEPENDENT_ORIGINAL_NATIVE_INSTANTANEOUS_WET_CROP_COMPLETE_ENERGY_ROLLBACK_HTTP_PASS")
 replace("actual_late_leaf_refusals=2,","actual_late_leaf_refusals=2,actual_wet_coupled_positive_controls=9,actual_wet_coupled_refusals=24,actual_wet_coupled_retries=33,actual_wet_coupled_late_refusals=11,whole_original_Gash_application_qualified=False,")
 reverse=text
 for q in reversed(changes):reverse=reverse.replace(q['new'],q['old'])
 assert reverse==original
 return text.encode(),dict(base=BASE,original_sha256=H(original.encode()),generated_sha256=H(text.encode()),complete_inverse=True,changes=changes)
if __name__=='__main__':
 body,record=render();Path(__file__).with_name('read_http.py').write_bytes(body);(ROOT/'integration/nomacro-energy22/HTTP_READER_INVERSE_V1.json').write_text(json.dumps(record,indent=2)+'\n')
