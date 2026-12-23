"""Derive a separate repeated positive-ice owner; no old owner is changed/run."""
import hashlib,json,pathlib,re,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='87ae2ecb690497088b19fc9ff2b67ad4a9599ed4';T=ROOT/'tests/nomacro_energy50';A=ROOT/'app/soil_energy50';A.mkdir(exist_ok=True)
blob=lambda p:subprocess.check_output(['git','cat-file','blob',BASE+':'+p],cwd=ROOT)
old=blob('app/soil_energy49/owner.f90');s=old.decode();changes=[]
def change(a,b):
 global s
 assert a in s,a;changes.append(dict(old=a,new=b,count=s.count(a)));s=s.replace(a,b)
start=s.index(' subroutine trial_bare49(');end=s.index(' end subroutine',start)+len(' end subroutine')
change(s[start:end],'')
change(',trial_bare49','')
for a,b in [('phase_bare_owner49','phase_storage_owner50'),('phase_bare49','phase_storage50'),('phase_soil49_policy_t','phase_storage50_policy_t'),('terminal_liquid_soil49','persistent_phase_soil50'),('phase_liquid_soil49_receiver_t','phase_storage50_boundary_t'),('TLS49_SOIL_TOP_LIQUID','PS50_NO_LIQUID_EXPORT'),('TLS49','PS50'),('O49','O50'),('trial_phase49','trial_storage50'),('internal_receiver_validated','no_liquid_export_validated')]:change(a,b)
for a in range(4921,4928):change(str(a),str(a+100))
change('  if(s%phase_steps>1)return','  if(s%bare_ready.or.s%bare_steps/=0.or.s%phase_steps/=s%steps)return')
change('  if(.not.s%last_phase%no_liquid_export_validated.or..not.s%last_phase%empty_phase_after.or..not.s%bare_ready)return','  if(.not.s%last_phase%no_liquid_export_validated.or.s%last_phase%empty_phase_after.or.s%bare_ready)return')
change('   ok=.not.s%temperature_available.and.s%water%temperature==0d0;return','   return ! This separate owner never accepts an empty phase.')
change('r%water_face(1)<=0d0','r%water_face(1)/=0d0')
# The old bare path is unreachable under the new positive-ice state contract;
# remove it explicitly rather than retaining a hidden transition capability.
start=s.index('  if(.not.candidate%phase%temperature_available)then',s.index(' subroutine trial_storage50('));end=s.index('  call check_candidate',start)
change(s[start:end],'')
change('! One combined soil-plus-phase origin across an internal liquid transfer and bare skin.','! One combined soil-plus-retained-phase origin across repeated positive-ice intervals.')
change('  ! zero skin mass ports. Top liquid/contact are internal and cancel once.','  ! zero skin mass ports. There is no top liquid transfer; contact cancels once.')
(A/'owner.f90').write_text(s)
pin=dict(schema='SWAP5_ENERGY50_EXACT_REPEATED_OWNER_DERIVATION_V1',source_before_derivation=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),baseline=BASE,original_path='app/soil_energy49/owner.f90',original_sha256=hashlib.sha256(old).hexdigest(),result_path='app/soil_energy50/owner.f90',result_sha256=hashlib.sha256(s.encode()).hexdigest(),ordered_transformations=changes,no_bare_trial_entry=True,compiler_executions=0,model_executions=0)
(T/'OWNER_DERIVATION_V1.json').write_text(json.dumps(pin,indent=2)+chr(10));print('new repeated-phase pure owner derived; no compiler/model execution')
