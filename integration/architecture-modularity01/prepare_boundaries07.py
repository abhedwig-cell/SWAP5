"""Materialize source-bound bottom variants and observe the actual public boundary."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import traceback

R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--emit',choices=('none','reference','typed'),default='none');p.add_argument('--complete-input',action='store_true');a=p.parse_args()
    out=a.output.resolve();out.mkdir(exist_ok=True);base=a.cache/'independent-water'
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import daily_host as host
    from experimental_project import load,inspect
    from original_typed_build import require_project,INTERFACE
    record={'source_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),'mode':a.emit,'cases':{},'manufactured_input_not_new_authentic_field':True,'compiler_or_model_executions':0}
    for bottom in (2,7):
        case=out/('bottom'+str(bottom))
        if not case.exists():shutil.copytree(base,case)
        before=(base/'swap.bbc').read_bytes();pattern=rb'(?mi)^([ \t]*SWBOTB[ \t]*=[ \t]*)6\b';assert len(re.findall(pattern,before))==1
        after=re.sub(pattern,lambda m:m[1]+str(bottom).encode(),before)
        if a.complete_input and bottom==2:
            # Literal original readswap schema: SW2=1 is a sinusoidal flux.
            # A zero amplitude supplies an explicit constant outward0.01cm/day.
            # Do not silently borrow dormant values from a different field.
            after+=b'\r\n* Explicit manufactured original regional-flux control\r\nSW2 = 1\r\nSINAVE = -0.01\r\nSINAMP = 0.0\r\nSINMAX = 0.0\r\n'
        (case/'swap.bbc').write_bytes(after)
        original={p.relative_to(base).as_posix():H(p) for p in base.rglob('*') if p.is_file()}
        actual={p.relative_to(case).as_posix():H(p) for p in case.rglob('*') if p.is_file()}
        assert set(actual)==set(original) and [p for p in actual if actual[p]!=original[p]]==['swap.bbc']
        project=load(case,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference='tillage-saturated-redistribution-reference48-v1',water_polish_policy='tillage-strict-water-1e-12-pond-jacobian48-v2')
        selected=inspect(case);assert selected['boundary']['SWBOTB']==bottom
        row={'case':str(case),'original_bbc_sha256':H(base/'swap.bbc'),'new_bbc_sha256':H(case/'swap.bbc'),'only_input_change':'BBC: SWBOTB6→'+str(bottom)+(' plus explicit SW2=1, SINAVE=-0.01, SINAMP=0, SINMAX=0' if a.complete_input and bottom==2 else ''),'new_inputs':actual,'selectors':selected['selectors'],'boundary':selected['boundary'],'project_case':project.case,'original_readswap_sha256':H(a.cache/'provider/build/swap-selected/readswap.f90'),'complete_input_variant':a.complete_input}
        try:require_project(project,INTERFACE,True);row['typed_precompile_boundary']='ACCEPTED_INPUT_ONLY_NO_MODEL_CLAIM'
        except ValueError as e:row['typed_precompile_boundary']='ACTUAL_PRECOMPILE_REFUSAL';row['refusal']=str(e)
        if a.emit!='none':
            target=out/(a.emit+'-emission-bottom'+str(bottom));target.mkdir()
            try:row['actual_emission']=host.build(a.cache/'provider',target,budget_retry=True,runtime_checkpoint=True,kernel_opt='O0',donor_opt='O0',project=project,source_only=True,**({'hydraulic_interface':INTERFACE} if a.emit=='typed' else {}))
            except Exception as e:row['actual_emission_failure']={'error':repr(e),'traceback':traceback.format_exc()}
        record['cases'][str(bottom)]=row
    name='BOUNDARIES07_'+a.emit.upper()+'.json';(out/name).write_text(json.dumps(record,indent=2)+'\n')
    print({k: {key:v[key] for key in ('typed_precompile_boundary',) if key in v} | ({'emission':'PASS' if 'actual_emission' in v else v.get('actual_emission_failure')} if a.emit!='none' else {}) for k,v in record['cases'].items()})

if __name__=='__main__':main()
