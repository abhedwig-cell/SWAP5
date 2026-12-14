"""Source-complete finding for the inspected original frozen/thermal path only."""
import argparse,io,json,re,sys,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H,blobs
from tests.nomacro_science114.retained import previous113
BASE='155689b1e5048f1caaa51b1c627f0b097a8a320a'
ARCHIVE='reference/swap-4.3.1/source-archives/SWAP.ZIP'
ARCHIVE_SHA='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
MEMBERS={'SWAP/temperature.f90':'92c39d296f41a60cfe3b66f8d1886ea938a53b4e0ea49e7ae1a23dd9680bd338','SWAP/frozencond.f90':'edd16b08ff238ee41d264d1c4870726f1232fb1143c1340f2dc21f94a3b909cf'}
PATHS=['app/soil_energy08/original_temperature.f90','src/process/mod_closed_soil_freezing57.f90','src/process/mod_soil_phase_inventory_binding56.f90','src/process/mod_soil_canopy_energy20.f90','src/process/mod_phase_energy13.f90']

def statements(raw):
 return '\n'.join(re.sub(r'\s+','',line.split('!',1)[0].lower()) for line in raw.decode('utf-8-sig').splitlines() if line.split('!',1)[0].strip())

def findings(original,current):
 b=statements(original['SWAP/temperature.f90']);f=statements(original['SWAP/frozencond.f90']);warm=statements(current[PATHS[0]]);phase=statements(current[PATHS[1]]);binding=statements(current[PATHS[2]])
 assert 'theave(1:numnod)=0.5d0*(theta(1:numnod)+thetm1(1:numnod))' in b
 assert 'theta(1:numnod)*cdwat+fair(1:numnod)*cdair)*1.0d-6' in b
 assert 'calltridag(numnod,thoma,thomb,thomc,thomf,thomx,ierror)' in b
 assert not re.search(r'\b(rfcp|latent|ice_cp|ice_mass)\b',b)
 frozen=f[f.index('subroutinefrozencond('):f.index('endsubroutinefrozencond')]
 assert 'rfcp(node)=(tsoil(node)-tfrostend)/(tfroststa-tfrostend)' in frozen
 assert 'rfcp(node)=1.0d0' in frozen and 'rfcp(node)=0.0d0' in frozen
 assert not re.search(r'\b(theta|thetm1|heacap|latent|ice_mass|heat)\b',frozen)
 assert 'ksatfit(layer(node))*rfcp(node)+(1.0d0-rfcp(node))*hconode_vsmall' in f
 assert 'any(rfcp(1:numnod)/=1d0)' in warm and 'trial_status=e14_domain;exitthermal_trial' in warm
 assert 'if(p%psi0>0.or.p%psi0<' in phase and 'q%href=[0d0,-c%p%latent]' in phase
 assert 'sp56_all_water_phases=1' in binding and 'h%water_convention/=sp56_all_water_phases' in binding
 canopy=statements(current[PATHS[3]]);caloric=statements(current[PATHS[4]])
 assert 'if(.not.domain_declared.or.r%other_canopy_heat_or_storage_active.or.r%skin%bare_massless_domain_declared)return' in canopy
 assert 'whole_crop_energy_complete=.false.,full_swap_energy_complete=.false.' in canopy
 assert 'if(.not.r%properties_available)return' in caloric and 'if(.not.all(r%inventory_known)' in caloric
 return dict(original_B1_thermal_capacity='DECLARED_SOLID_WATER_AND_DRY_AIR_SENSIBLE_CAPACITY_WITH_AVERAGED_ORIGINAL_THETA',original_FrozenCond_role='TEMPERATURE_DEPENDENT_HYDRAULIC_REDUCTION_AND_FROST_DEPTH_DIAGNOSTIC',RFCP_is_independently_owned_ice_inventory=False,original_inspected_numeric_B1_explicit_latent_term=False,original_full_archive_absence_of_any_phase_process_claimed=False,current_explicit_warm_bridge_refuses_active_RFCP=True,separate57_model_has_explicit_latent_reference_and_refuses_positive_initial_pressure=True,separate56_binding_requires_all_water_phase_inventory=True,finite_canopy_contract_refuses_other_heat_or_storage=True,generic_caloric_reader_requires_actual_known_properties_and_inventories=True,original_frozen_material_full_energy='NOT_QUALIFIED_REQUIRES_INDEPENDENT_PHASE_INVENTORY_CALORICS_AND_MATCHED_PORTS',new_B1_numeric_defect_established=False,new_B1_physical_correction_justified=False,manufactured_explicit_phase_proofs_are_not_original_B1_equivalence=True)

def run(output):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');raw=git('cat-file','blob',BASE+':'+ARCHIVE);assert H(raw)==ARCHIVE_SHA;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;original={p:z.read(p) for p in MEMBERS}
 for p,body in original.items():assert H(body)==MEMBERS[p]
 current=blobs(actor,PATHS);old=blobs(BASE,PATHS);assert current==old
 for p in ['app','src','reference']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 result=findings(original,current);pins=json.loads(git('show',actor+':integration/nomacro-science114/CURRENT_CUSTODY_V1.json'));past=previous113(pins['unchanged_science113_metadata_admission'])
 controls=[]
 for key,oldtext,newtext,name in [('SWAP/frozencond.f90',b'(tsoil(node)-tfrostend)/(tfroststa-tfrostend)',b'0.5d0','replace-actual-original-reduction-law'),('SWAP/temperature.f90',b'theta(1:numnod)*cdWat',b'theta(1:numnod)*cdIce','silently-reinterpret-water-as-ice')]:
  changed=dict(original);changed[key]=changed[key].replace(oldtext,newtext);assert changed[key]!=original[key]
  try:findings(changed,current)
  except AssertionError:controls.append(name)
  else:raise AssertionError(('Accepted phase-source reinterpretation',name))
 changed=dict(current);changed[PATHS[0]]=changed[PATHS[0]].replace(b'any(rfcp(1:numnod)/=1d0)',b'.false.');assert changed!=current
 try:findings(original,changed)
 except AssertionError:controls.append('bypass-actual-warm-domain-refusal')
 else:raise AssertionError('Accepted original active-phase route without contract')
 q=dict(status='ORIGINAL_FROZEN_MATERIAL_SOURCE_TO_ENERGY_CONTRACT_FINDING_NOT_NEW_PHYSICAL_QUALIFICATION',actual_reader_source=actor,baseline=BASE,original_archive=dict(path=ARCHIVE,sha256=H(raw),blob=git('rev-parse',BASE+':'+ARCHIVE).decode().strip()),original_member_sha256=MEMBERS,current_source_sha256={p:H(b) for p,b in current.items()},findings=result,actual_retained_canonical113=past,semantic_source_reinterpretations_refused=controls,new_full_phase_energy_qualified=False,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',production_default_B1_patch_selected=False,excluded_pair_actual_selections=0,model_executions=0,compiler_executions=0,root_task_active=True)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(dict(status=q['status'],actual_reader_source=actor,semantic_controls=len(controls),models=0,compilers=0)));return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);run(p.parse_args().output)
