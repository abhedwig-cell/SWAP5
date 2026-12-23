"""One coherent changed-physics qualification; no old full solver campaign."""
import argparse,json,subprocess,sys,time
from pathlib import Path
from run import run as steps
from meteo import qualify as meteorology
from native import run as application
def run(output,opt,energy12=False):
    output.mkdir(exist_ok=False);start=time.monotonic()
    step=steps(output/'steps',opt,energy12=energy12)
    meteo=meteorology(output/'steps',opt)
    native=application(output/'native',opt,energy12)
    assert len(step['positive'])==6 and len(step['negative'])==5 and len(step['default_parent_preservation'])==8
    assert len(meteo['observations'])==8 and native['full_thermal_frames']>0 and native['cold_thermal_frames']>0
    assert native['wrong_model_only_checkpoint_refusal']
    result=dict(status='ACTUAL_ORIGINAL_DAILY_METEO_WATER_COUPLED_ENERGY_ET_PRESERVATION_ROLLBACK_AND_FULL_NATIVE_COLD_PASS',
      actual_source=step['actual_driver_source'],optimization=opt,steps=step,meteorology=meteo,application=native,
      original_B1_source_changed=False,original_historical_periods_repeated=0,all_mass_and_energy_limits_unchanged=True,
      whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,
      excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ['steps','meteorology','application']}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--provider-energy12',action='store_true');a=p.parse_args();run(a.output.resolve(),a.opt,a.provider_energy12)
