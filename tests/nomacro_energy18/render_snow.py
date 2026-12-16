"""One original snow numerical body, with ABI-preserving default/query entries."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='39ce2fde07fe21b2bc2a6110566eb9ab06d5b29d'
TARGET='src/process/mod_snow_process.f90'
H=lambda b:hashlib.sha256(b).hexdigest()
TYPES='''
  ! Read-only source-bound phase observations; existing public layouts stay literal.
  integer, parameter, public :: SNOW_PHASE18_OK=0, SNOW_PHASE18_DOMAIN=1801
  integer, parameter, public :: SNOW_PHASE18_DURATION=1802, SNOW_PHASE18_CLIPPED=1803
  integer, parameter, public :: SNOW_PHASE18_MASS=1804
  type, public :: snow_phase_observation18_t
    logical :: available=.false., deficit_clipped=.false., warm_soil_bypass=.false.
    integer :: status=SNOW_PHASE18_DOMAIN
    real(real64) :: total0_cm=0d0, total1_cm=0d0, liquid0_cm=0d0, liquid1_cm=0d0
    real(real64) :: ice0_cm=0d0, ice1_cm=0d0
    real(real64) :: ice_melt_cm=0d0, liquid_drainage_cm=0d0, liquid_export_cm=0d0
    real(real64) :: sublimation_cm=0d0, snowfall_cm=0d0, rain_cm=0d0
    real(real64) :: degree_day_potential_melt_cm=0d0, rain_potential_melt_cm=0d0
    real(real64) :: original_isothermal_temperature_c=0d0
    real(real128) :: ice_mass_residual_cm=0.0_real128, liquid_mass_residual_cm=0.0_real128
  end type snow_phase_observation18_t
'''
WRAPPERS='''
  pure subroutine evaluate_snow_reference_call(parameters, committed_state, forcing, t0, t1, &
                                                candidate_state, fluxes, diagnostics)
    type(snow_parameters_t), intent(in) :: parameters
    type(snow_state_t), intent(in) :: committed_state
    type(snow_forcing_t), intent(in) :: forcing
    real(real64), intent(in) :: t0,t1
    type(snow_state_t), intent(out) :: candidate_state
    type(snow_flux_result_t), intent(out) :: fluxes
    type(snow_diagnostics_t), intent(out) :: diagnostics
    type(snow_phase_observation18_t) :: ignored_phase
    call evaluate_snow_core18(parameters,committed_state,forcing,t0,t1,candidate_state,fluxes,diagnostics,ignored_phase,.false.)
  end subroutine evaluate_snow_reference_call

  pure subroutine evaluate_snow_phase_reference_call(parameters, committed_state, forcing, t0, t1, &
                                                     candidate_state, fluxes, diagnostics, phase)
    type(snow_parameters_t), intent(in) :: parameters
    type(snow_state_t), intent(in) :: committed_state
    type(snow_forcing_t), intent(in) :: forcing
    real(real64), intent(in) :: t0,t1
    type(snow_state_t), intent(out) :: candidate_state
    type(snow_flux_result_t), intent(out) :: fluxes
    type(snow_diagnostics_t), intent(out) :: diagnostics
    type(snow_phase_observation18_t), intent(out) :: phase
    call evaluate_snow_core18(parameters,committed_state,forcing,t0,t1,candidate_state,fluxes,diagnostics,phase,.true.)
  end subroutine evaluate_snow_phase_reference_call
'''
OBSERVER='''
  pure subroutine observe_snow_phase18(parameters,prior,forcing,candidate,fluxes,diagnostics,phase)
    type(snow_parameters_t),intent(in)::parameters
    type(snow_state_t),intent(in)::prior,candidate
    type(snow_forcing_t),intent(in)::forcing
    type(snow_flux_result_t),intent(in)::fluxes
    type(snow_diagnostics_t),intent(in)::diagnostics
    type(snow_phase_observation18_t),intent(inout)::phase
    phase%deficit_clipped=diagnostics%snow_deficit_clamped
    phase%total0_cm=prior%snow_water_storage;phase%total1_cm=candidate%snow_water_storage
    phase%liquid0_cm=prior%liquid_water_storage;phase%liquid1_cm=candidate%liquid_water_storage
    phase%ice0_cm=prior%snow_water_storage-prior%liquid_water_storage
    phase%ice1_cm=candidate%snow_water_storage-candidate%liquid_water_storage
    phase%snowfall_cm=forcing%snowfall_input;phase%rain_cm=forcing%rain_on_snow_input
    phase%sublimation_cm=fluxes%sublimation;phase%liquid_export_cm=fluxes%melt
    if(diagnostics%status/=SNOW_OK)then
      phase%status=SNOW_PHASE18_DURATION;return
    endif
    if(.not.all(ieee_is_finite([parameters%melt_coefficient,forcing%soil_surface_temperature, &
      forcing%mean_air_temperature,forcing%potential_soil_evaporation,forcing%reduced_soil_evaporation, &
      forcing%ponding_evaporation,phase%total0_cm,phase%total1_cm,phase%liquid0_cm,phase%liquid1_cm, &
      phase%ice0_cm,phase%ice1_cm,phase%ice_melt_cm,phase%liquid_drainage_cm,phase%liquid_export_cm, &
      phase%sublimation_cm,phase%snowfall_cm,phase%rain_cm])))return
    if(parameters%suppress_sublimation/=0.and.parameters%suppress_sublimation/=1)return
    if(parameters%melt_coefficient<0d0.or.forcing%potential_soil_evaporation<0d0)return
    if(phase%deficit_clipped)then
      phase%status=SNOW_PHASE18_CLIPPED;return
    endif
    if(min(phase%total0_cm,phase%total1_cm,phase%liquid0_cm,phase%liquid1_cm, &
      phase%ice0_cm,phase%ice1_cm,phase%ice_melt_cm,phase%liquid_drainage_cm,phase%liquid_export_cm, &
      phase%sublimation_cm,phase%snowfall_cm,phase%rain_cm)<0d0)return
    phase%ice_mass_residual_cm=real(phase%ice1_cm,real128)-real(phase%ice0_cm,real128) &
      -real(phase%snowfall_cm,real128)+real(phase%sublimation_cm,real128)+real(phase%ice_melt_cm,real128)
    phase%liquid_mass_residual_cm=real(phase%liquid1_cm,real128)-real(phase%liquid0_cm,real128) &
      -real(phase%rain_cm,real128)-real(phase%ice_melt_cm,real128)+real(phase%liquid_export_cm,real128)
    ! Explicit water-equivalent representational guard; the SI caloric ledger
    ! remains final mass/energy authority after the declared depth/mass binding.
    if(max(abs(phase%ice_mass_residual_cm),abs(phase%liquid_mass_residual_cm))>1.e-13_real128)then
      phase%status=SNOW_PHASE18_MASS;return
    endif
    phase%available=.true.;phase%status=SNOW_PHASE18_OK
  end subroutine observe_snow_phase18
'''

def generate():
    original=subprocess.check_output(['git','cat-file','blob',BASE+':'+TARGET],cwd=ROOT).decode();s=original;edits=[]
    def replace(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new,1);edits.append((old,new))
    replace('use iso_fortran_env, only: real64, int64','use iso_fortran_env, only: real64, int64, real128\n  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite')
    replace('  public :: evaluate_snow_reference_call\n',TYPES+'\n  public :: evaluate_snow_reference_call, evaluate_snow_phase_reference_call\n')
    replace('contains\n','contains\n'+WRAPPERS)
    # Rename only the original body. The separate default entry retains its ABI.
    old='  pure subroutine evaluate_snow_reference_call(parameters, committed_state, forcing, t0, t1, &\n                                                candidate_state, fluxes, diagnostics)\n    type(snow_parameters_t), intent(in) :: parameters\n    type(snow_state_t), intent(in) :: committed_state\n    type(snow_forcing_t), intent(in) :: forcing\n    real(real64), intent(in) :: t0, t1\n'
    replace(old,old.replace('evaluate_snow_reference_call','evaluate_snow_core18',1).replace('candidate_state, fluxes, diagnostics)','candidate_state, fluxes, diagnostics, phase, capture_phase)',1))
    replace('    real(real64) :: maximum_liquid_storage, liquid_drainage\n','    type(snow_phase_observation18_t), intent(out) :: phase\n    logical, intent(in) :: capture_phase\n    real(real64) :: maximum_liquid_storage, liquid_drainage\n')
    replace('    diagnostics = snow_diagnostics_t()\n','    diagnostics = snow_diagnostics_t()\n    phase = snow_phase_observation18_t()\n')
    for code in ('SNOW_INVALID_INTERVAL','SNOW_UNADMITTED_DURATION'):
        replace('      diagnostics%status = '+code+'\n','      diagnostics%status = '+code+'\n      phase%status=SNOW_PHASE18_DURATION\n')
    replace('      fluxes%melt = forcing%snowfall_input\n','      fluxes%melt = forcing%snowfall_input\n      phase%warm_soil_bypass=.true.\n      phase%ice_melt_cm=fluxes%melt\n')
    replace('      fluxes%melt = max(0.0_real64, smelt + smeltr)\n','      fluxes%melt = max(0.0_real64, smelt + smeltr)\n      phase%ice_melt_cm=fluxes%melt\n      phase%degree_day_potential_melt_cm=smelt\n      phase%rain_potential_melt_cm=smeltr\n')
    replace('      fluxes%melt = fluxes%melt + liquid_drainage\n','      fluxes%melt = fluxes%melt + liquid_drainage\n      phase%liquid_drainage_cm=liquid_drainage\n')
    replace('  end subroutine evaluate_snow_reference_call\n\nend module mod_snow_process','    if(capture_phase)call observe_snow_phase18(parameters,committed_state,forcing,candidate_state,fluxes,diagnostics,phase)\n  end subroutine evaluate_snow_core18\n'+OBSERVER+'\nend module mod_snow_process')
    restored=s
    for old,new in reversed(edits):assert restored.count(new)==1;restored=restored.replace(new,old,1)
    assert restored==original
    return s.encode(),dict(baseline=BASE,target=TARGET,original_sha256=H(original.encode()),target_sha256=H(s.encode()),complete_inverse=True,old_public_entry_signature_and_type_layouts_unchanged=True,one_original_numerical_body=True,edits=[dict(old=a,new=b) for a,b in edits])

if __name__=='__main__':
    b,proof=generate();(ROOT/TARGET).write_bytes(b)
    (ROOT/'integration/nomacro-energy18/SNOW_SOURCE_INVERSE_V1.json').write_text(json.dumps(proof,indent=2)+'\n',encoding='utf8')
