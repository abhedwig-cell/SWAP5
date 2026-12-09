"""New predeclared receiver controls; retain all genuine phase-only roles."""
import copy,hashlib,json,pathlib,re,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def generate():
 old=json.loads((ROOT/'tests/nomacro_energy48/CASES_PROSPECTIVE_V1.json').read_bytes());base=copy.deepcopy(old['cases'][0]['input']);base.update(mode=0,receiver_expected=.001,receiver_owner=1);specs=[('complete_liquid_export_received_by_soil',{},0,True),('actual_ice_sublimation_then_complete_soil_drain',dict(mode=1,sublimation=.0002,receiver_expected=.0008),0,True),('missing_internal_receiver',dict(receiver_known=0),4907,False),('actual_gross_top_transfer_mismatch',dict(mode=4),4909,False),('independently_owned_top_donor',dict(mode=5),4901,False),('global_mass_gap_after_real_parents',dict(mode=6),4908,False),('insufficient_energy_for_complete_drain_branch',dict(mode=7,ice=1.,receiver_expected=1.),4905,False),('retention_has_no_complete_drain_receiver',dict(retention=.1),4901,False),('wrong_receiver_kind',dict(receiver_kind=99),4907,False),('missing_initial_phase_temperature_availability',dict(phase_temperature_known=0),4901,False)];cases=[]
 for name,change,status,produced in specs:
  c={**base,**change};cases.append(dict(name=name,input=c,expected_status=status,expected_produced=produced,expected_empty_phase=produced))
 matrix=dict(schema='SWAP5_ENERGY49_PROSPECTIVE_INTERNAL_RECEIVER_MATRIX_BEFORE_FIRST_CALLER_COMPILE_V1',declared_after_module_only_source='735912db4342ca02e8410dd1e2e1f9399cf6932a',model_executions_before_declaration=0,order=old['order']+['receiver_expected','receiver_owner'],cases=cases,positive=2,negative=8,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0);(ROOT/'tests/nomacro_energy49/CASES_PROSPECTIVE_V1.json').write_text(json.dumps(matrix,indent=2)+'\n',encoding='utf-8',newline='\n')
 source=subprocess.check_output(['git','cat-file','blob','7bb388648b9f44b33da4c938d23cc712e7bf02b8:tests/nomacro_energy48/driver.f90'],cwd=ROOT);s=source.decode();pairs=[('terminal_phase48_driver','terminal_liquid49_driver'),('mod_terminal_phase_surface48','mod_terminal_liquid_soil49'),('terminal_phase_surface48_result_t','terminal_liquid_soil49_result_t'),('phase_surface48_receiver_t','phase_liquid_soil49_receiver_t'),('trial_terminal_phase_surface48','trial_terminal_liquid_soil49'),('external_receiver_validated','internal_receiver_validated'),('external_phase_energy_j_m2','phase_boundary_energy_j_m2'),('external_soil_energy_j_m2','soil_boundary_energy_j_m2')];pairs +=[(n,n.replace('TPS48_','TLS49_').replace('TLS49_EXTERIOR_LIQUID','TLS49_SOIL_TOP_LIQUID'))for n in sorted(set(re.findall(r'\bTPS48_\w+\b',s)))]
 for a,b in pairs:s,n=re.subn(r'\b'+re.escape(a)+r'\b',b,s);assert n>0
 for a,b in [('REFUSAL48','REFUSAL49'),('PHASE48','PHASE49'),('CASE48','CASE49'),('INTERFACE48','INTERFACE49'),('INITIAL48','INITIAL49'),('OPEN48','OPEN49')]:s=s.replace(a,b)
 patches=[]
 def patch(a,b):
  nonlocal s
  assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1);patches.append(dict(old=a,new=b))
 patch('integer::soil_unit,role_unit,forcing_unit,ordinal=0,phase_serial=0,u,receiver_known', 'integer::soil_unit,role_unit,forcing_unit,ordinal=0,phase_serial=0,u,receiver_known,receiver_owner')
 patch('phase_liquid_soil49_receiver_t(.true.,TLS49_SOIL_TOP_LIQUID)', "phase_liquid_soil49_receiver_t(.true.,TLS49_SOIL_TOP_LIQUID,.001d0,'LABELLED_INTERNAL_SOIL49')")
 patch('receiver_known,receiver%kind\n','receiver_known,receiver%kind,receiver%expected_export_kg_m2,receiver_owner\n')
 patch('  receiver%available=receiver_known==1','  receiver%available=receiver_known==1;receiver%owner=\'\'\n  if(receiver_owner==1)receiver%owner=\'LABELLED_INTERNAL_SOIL49\'')
 patch('if(stage==0.or.stage==3)serial=0','if(stage==0.or.stage==3.or.stage==4)serial=0')
 patch('if(stage==2.or.stage==3)then','if(stage==2.or.stage==3.or.stage==4)then')
 patch('    result%phase_heat_used_j_m2,result%phase_source_closure_j_m2', '''    result%phase_heat_used_j_m2,result%phase_source_closure_j_m2
   write(*,'(a,2(1x,es26.17e3),2(1x,es52.35e4))')'TRANSFER49',result%soil_liquid_receive_energy_j_m2, &
    result%combined_exterior_energy_j_m2,result%internal_mass_residual_kg_m2,result%internal_enthalpy_residual_j_m2''')
 patch('   final_request=r;final_request%contact(1)=k;', '   final_request=r;final_request%water_boundary_t(1)=result%phase%liquid_export_t;final_request%water_boundary_available(1)=.true.\n   final_request%contact(1)=k;')
 patch('  if(which==8)q%water1=q%water0+1.e-14_real64\n  if(which==9)q%water_face(1)=.01d0', '''  q%water_face(1)=.0001d0;q%water1(1)=q%water0(1)+q%water_face(1)/q%dz(1)
  q%water_boundary_available(1)=.false.;q%water_boundary_t(1)=0d0
  if(which==1)then
   q%water_face(1)=.00008d0;q%water1(1)=q%water0(1)+q%water_face(1)/q%dz(1)
  endif
  if(which==4)q%water_face(1)=q%water_face(1)+1.d-11
  if(which==5)q%water_boundary_available(1)=.true.
  if(which==6)q%water1=q%water1+1.e-14_real64
  if(which==7)then
   q%water_face(1)=.1d0;q%water1(1)=q%water0(1)+q%water_face(1)/q%dz(1)
  endif
  q%gas_in=max(-q%dz*(q%water1-q%water0),0d0);q%gas_out=max(q%dz*(q%water1-q%water0),0d0)''')
 patch('   transfer(q%water_residual_kg_m2,[0_int64],2), &', '''   transfer(q%water_residual_kg_m2,[0_int64],2), &
   transfer([q%internal_mass_residual_kg_m2,q%internal_enthalpy_residual_j_m2],[0_int64],4), &
   bits([q%soil_liquid_receive_energy_j_m2,q%combined_exterior_energy_j_m2]), &''')
 patch('   merge(1_int64,0_int64,receiver%available),int(receiver%kind,int64)]', '   merge(1_int64,0_int64,receiver%available),int(receiver%kind,int64),bits([receiver%expected_export_kg_m2]),transfer(receiver%owner,[0_int64],16)]')
 target=ROOT/'tests/nomacro_energy49/driver.f90';assert not target.exists();target.write_text(s,encoding='utf-8',newline='\n');record=dict(original_driver_source='7bb388648b9f44b33da4c938d23cc712e7bf02b8',original_driver_path='tests/nomacro_energy48/driver.f90',original_driver_sha256=H(source),new_driver_sha256=H(s.encode()),anchored_changes=patches,matrix_sha256=H((ROOT/'tests/nomacro_energy49/CASES_PROSPECTIVE_V1.json').read_bytes()),all_phase_only_incomplete_roles_recorded=True,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(ROOT/'tests/nomacro_energy49/DRIVER_SCOPE_V1.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n');print({'cases':len(cases),'new_driver_lines':len(s.splitlines()),'models_executed':0})
if __name__=='__main__':generate()
