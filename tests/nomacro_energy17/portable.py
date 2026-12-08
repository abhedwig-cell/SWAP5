"""One coherent affected pond-energy and original-reference qualification."""
import argparse,importlib.util,json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(name):
    spec=importlib.util.spec_from_file_location('pond17_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def run(output,opt,energy12):
    output.mkdir(exist_ok=False);start=time.monotonic()
    component=load('run').run(output/'component',opt)
    state=load('state').run(output/'state',output/'component',opt)
    provider=load('prepare_provider').prepare(output/'compatible-provider',opt,energy12)
    meteo=load('meteo').run(output/'meteo',output/'compatible-provider',opt)
    command=[sys.executable,'-B',str(ROOT/'tests/nomacro_energy17/water.py'),'--output',str(output/'water'),'--opt',opt]
    q=subprocess.run(command,cwd=ROOT,capture_output=True,timeout=60);(output/'water.stdout').write_bytes(q.stdout);(output/'water.stderr').write_bytes(q.stderr);assert q.returncode==0,(q.stdout,q.stderr)
    application=load('native').run(output/'native',opt,energy12)
    rollback=load('rollback').run(output/'rollback',output/'native/energy',output/'compatible-provider',opt)
    assert component['positive_controls']==22 and component['negative_controls']==18 and component['same_process_retries']==22
    assert state['trajectory_steps']==6 and state['malformed_native_refusals']==8 and state['independent_valid_codec_cases']==32
    assert len(meteo['observations'])==8 and application['complete_result_end_and_macro_bin_exact']
    assert application['wrong_model_only_refusal'] and rollback['managed_refusals']==5
    result=dict(status='ACTUAL_FINITE_POND_ENERGY_WATER_CLOSURE_ROLLBACK_AND_COMPLETE_NATIVE_COLD_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,component=component,state=state,meteorology=meteo,application=application,rollback=rollback,numerical_policy='ENERGY17_WATER_CLOSURE_V1',original_B1_source_changed=False,old_model_periods_repeated=0,all_physical_acceptance_limits_unchanged=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('component','state','meteorology','application','rollback')}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--provider-energy12',action='store_true');a=p.parse_args();run(a.output.resolve(),a.opt,a.provider_energy12)
