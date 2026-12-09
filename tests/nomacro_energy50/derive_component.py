"""Reviewable namespace and receiver-domain derivation; no models or compiler."""
import hashlib,json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='87ae2ecb690497088b19fc9ff2b67ad4a9599ed4'
path='src/process/mod_terminal_liquid_soil49.f90'
b=subprocess.check_output(['git','cat-file','blob',BASE+':'+path],cwd=ROOT);s=b.decode();changes=[]
def change(old,new):
 global s
 assert old in s,old
 changes.append(dict(old=old,new=new,count=s.count(old)));s=s.replace(old,new)
for old,new in [('mod_terminal_liquid_soil49','mod_persistent_phase_soil50'),('terminal_liquid_soil49','persistent_phase_soil50'),('phase_liquid_soil49_receiver_t','phase_storage50_boundary_t'),('TLS49_SOIL_TOP_LIQUID=1','TLS49_NO_LIQUID_EXPORT=2'),('TLS49_SOIL_TOP_LIQUID','TLS49_NO_LIQUID_EXPORT'),('TLS49','PS50'),('valid_forcing49','valid_forcing50'),('atmosphere_heat49','atmosphere_heat50'),('bottom_water49','bottom_water50'),('internal_receiver_validated','no_liquid_export_validated')]:change(old,new)
for a in range(4901,4910):change(str(a),str(a+100))
change('! New complete liquid-to-soil receiver; admitted E48 exterior/default stays literal.\n! Full predicted transfer is confirmed after the caloric root; donor T is actual heated liquid.\n! One combined soil-plus-phase exterior excludes this internal mass/heat transfer.', '! New persistent positive-ice, no-liquid-export branch; all admitted E49 stays literal.\n! Zero liquid export and zero hydraulic top water are independently required.\n! Real retained phase stock remains inside the combined soil-plus-phase volume.')
change('receiver%expected_export_kg_m2<=0d0','receiver%expected_export_kg_m2/=0d0')
change('r%water_face(1)<=0d0','r%water_face(1)/=0d0')
change('open_forcing%rain,open_forcing%sublimation])).or.open_forcing%retention/=0d0)return','open_forcing%rain,open_forcing%sublimation])).or.open_forcing%retention<0d0.or.open_forcing%retention>1d0)return')
start=s.index('  predicted_export=');end=s.index('  if(any(r%temperature0<0d0)',start)
change(s[start:end], '  ! No predicted complete drain. Actual phase parent must retain positive ice\n  ! and produce exactly zero liquid export; actual soil top transport is zero.\n')
change('  if(best_phase%candidate%temperature_available.or.best_phase%candidate%water%liquid/=0d0.or. &\n   best_phase%candidate%water%ice/=0d0.or.best_phase%candidate%water%temperature/=0d0)then','  if(.not.best_phase%candidate%temperature_available.or.best_phase%candidate%water%ice<=0d0.or. &\n   best_phase%liquid_export/=0d0)then')
start=s.index('   if(phase%candidate%water%liquid/=0d0.or.phase%candidate%water%ice/=0d0)then');end=s.index('   work%contact_t(1)=',start)
change(s[start:end],'''   if(.not.phase%candidate%temperature_available.or.phase%candidate%water%ice<=0d0.or. &
    phase%liquid_export/=0d0.or..not.phase%export_available)then
    ! A genuinely produced caloric parent with excess heat has left the
    ! declared no-liquid-export/positive-ice domain. Keep its actual bytes;
    ! it supplies only an upper bracket direction, never a soil candidate.
    if(present(observer))call observer(4,work,soil,properties,prior,active_forcing,initial,phase)
    direction=1;status=PS50_OK;return
   endif
''')
change('   ! interface is passed to the soil; an empty final bulk T is never used.','   ! interface is passed to the soil; no unavailable bulk temperature is used.')
out=ROOT/'src/process/mod_persistent_phase_soil50.f90';out.write_text(s)
pin=dict(schema='SWAP5_ENERGY50_EXACT_COMPONENT_DERIVATION_V1',source_before_derivation=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),baseline=BASE,original_path=path,original_sha256=hashlib.sha256(b).hexdigest(),result_path=str(out.relative_to(ROOT)).replace('\\','/'),result_sha256=hashlib.sha256(s.encode()).hexdigest(),exact_ordered_transformations=changes,original_E49_bytes_modified=False,old_numerical_bodies_recompiled=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
(ROOT/'tests/nomacro_energy50/COMPONENT_DERIVATION_V1.json').write_text(json.dumps(pin,indent=2)+chr(10));print('new separate persistent-phase component derived; no model executed')
