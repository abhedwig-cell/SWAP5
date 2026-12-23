"""Fix new isolated controls and caller before any execution."""
import copy,hashlib,json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='87ae2ecb690497088b19fc9ff2b67ad4a9599ed4';T=ROOT/'tests/nomacro_energy50'
blob=lambda p:subprocess.check_output(['git','cat-file','blob',BASE+':'+p],cwd=ROOT)
changes=[];s=blob('tests/nomacro_energy49/driver.f90').decode()
def change(a,b):
 global s
 assert a in s,a;changes.append(dict(old=a,new=b,count=s.count(a)));s=s.replace(a,b)
for a,b in [('terminal_liquid49_driver','persistent_phase50_driver'),('mod_terminal_liquid_soil49','mod_persistent_phase_soil50'),('terminal_liquid_soil49','persistent_phase_soil50'),('phase_liquid_soil49_receiver_t','phase_storage50_boundary_t'),('TLS49_SOIL_TOP_LIQUID','PS50_NO_LIQUID_EXPORT'),('internal_receiver_validated','no_liquid_export_validated'),('CASE49','CASE50'),('INTERFACE49','INTERFACE50'),('TRANSFER49','TRANSFER50'),('REFUSAL49','REFUSAL50'),('INTERNAL_SOIL49','PERSISTENT_PHASE50')]:change(a,b)
change('pure_water31_state_t(0d0,.001d0,-5d0)','pure_water31_state_t(0d0,10d0,-5d0)')
change('PS50_NO_LIQUID_EXPORT,.001d0','PS50_NO_LIQUID_EXPORT,0d0')
change('0d0,0d0,-5d0,15d0,0d0,0d0,0d0,.true.','0d0,0d0,-5d0,15d0,0d0,0d0,7d0/93d0,.true.')
change('  q%water_face(1)=.0001d0;q%water1(1)=q%water0(1)+q%water_face(1)/q%dz(1)\n','')
change('  if(which==7)then\n','  if(which==8)q%temperature0(1)=-1d0\n  if(which==7)then\n')
# A zero top-water port has no caloric donor; the actual published request
# keeps that availability false rather than manufacturing a zero donor.
change('   final_request=r;final_request%water_boundary_t(1)=result%phase%liquid_export_t;final_request%water_boundary_available(1)=.true.','   final_request=r')
(T/'driver.f90').write_text(s)
old=json.loads(blob('tests/nomacro_energy49/CASES_PROSPECTIVE_V1.json'));order=old['order'];c=copy.deepcopy(old['cases'][0]['input'])
c.update(mode=0,liquid=0,ice=10,t=-5,retention=7/93,receiver_kind=2,receiver_expected=0)
cases=[]
def case(name,expected_status,**delta):
 v={**c,**delta};assert set(v)==set(order)
 cases.append(dict(name=name,input=v,expected_status=expected_status,expected_produced=expected_status==0,expected_empty_phase=False))
case('cold_positive_ice_retained',0)
case('melting_positive_ice_and_liquid_retained',0,t=0)
case('explicit_snow_and_rain_donors_retained',0,t=0,snow=.01,rain=.01)
case('actual_positive_ice_sublimation_retained',0,sublimation=.0001)
case('missing_no_export_boundary',5007,receiver_known=0)
case('wrong_internal_export_receiver_kind',5007,receiver_kind=1)
case('nonzero_expected_liquid_export',5001,receiver_expected=.001)
case('actual_nonzero_soil_top_water_refused',5001,mode=1)
case('second_independent_phase_heat_refused',5001,open_heat=1)
case('missing_phase_properties',5003,phase_known=0)
case('frozen_soil_outside_domain',5001,mode=8)
case('actual_excessive_heat_leaves_zero_export_domain',5005,shortwave=10000000)
case('missing_atmosphere',5001,forcing_known=0)
case('sublimation_greater_than_available_ice',5003,sublimation=11)
case('negative_retention',5001,retention=-.1)
case('liquid_only_prior_not_owned',5007,ice=0,liquid=10,t=15)
(T/'CASES_PROSPECTIVE_V1.json').write_text(json.dumps(dict(schema='SWAP5_ENERGY50_PROSPECTIVE_ISOLATED_PERSISTENT_PHASE_CONTROLS_V1',declared_before_new_component_control_execution=True,model_executions_before_declaration=0,role='Manufactured API and energy controls, not historical or measured field inputs',order=order,cases=cases,positive=4,negative=12,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0),indent=2)+chr(10))
s=blob('tests/nomacro_energy49/build_module.py').decode()
for a,b in [('tests.nomacro_energy49.source','tests.nomacro_energy50.source'),('src/process/mod_terminal_liquid_soil49.f90','src/process/mod_persistent_phase_soil50.f90'),('terminal49.o','persistent50.o'),('mod_terminal_liquid_soil49.mod','mod_persistent_phase_soil50.mod')]:
 assert a in s;s=s.replace(a,b)
(T/'build_module.py').write_text(s)
(T/'DRIVER_DERIVATION_V1.json').write_text(json.dumps(dict(actual_accepted_baseline=BASE,original_path='tests/nomacro_energy49/driver.f90',original_sha256=hashlib.sha256(blob('tests/nomacro_energy49/driver.f90')).hexdigest(),transformations=changes,compiler_executions=0,model_executions=0),indent=2)+chr(10))
