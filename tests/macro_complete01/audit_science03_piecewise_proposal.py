"""Bounded fixed-trial assessor and pre-seam default-owner regression.

Assessor work is independent of the refused proposal. It cannot admit the step.
"""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import time
from run_science03 import sha
from run_science03_piecewise_water import RAW as PREVIOUS
import run_science03_prepared_history as regression

RAW=PREVIOUS.parent/'piecewise-proposal-audit';RAW.mkdir(exist_ok=True)


def child(opt,mode):
    begin=time.monotonic()
    if mode=='regression':
        original=regression.RAW;regression.RAW=RAW;regression.child(opt)
        assert (RAW/(opt+'-final.bin')).read_bytes()==(original/(opt+'-final.bin')).read_bytes()
        result=dict(optimization=opt,mode=mode,seconds=time.monotonic()-begin,
            old_complete_fifth_native_exact=True,current_preparation_source_sha256=sha(Path(__file__).with_name('science03_prepared_history.py')),
            current_kink_source_sha256=sha(Path(__file__).with_name('science03_flux_kink_control.py')),
            scope='Same physical fifth pre-seam native result after pure past-clock memoization and default derivative hooks. No new phase admission.')
    else:
        from science03_original_soil import Soil
        from science03_prepared_history import PreparedHistoryWater
        from science03_piecewise_water import PiecewiseWater
        from run_science03_stable_retention_fit import StableSoil,RAW as BUILDS
        from run_science03_common_contact_reference import SOILS
        from run_science03 import RECORD
        from run_science03_prepared_retention_gate import RAW as OLD
        from run_science03_continuing_water import RAW as ANCHOR
        case=json.loads((PREVIOUS/(opt+'-result.json')).read_text());trace=case['trace']
        assert case['status']=='REFUSED' and case['work']==20001 and len(trace)==2
        native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text())
        cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
        anchor_hash=json.loads((ANCHOR/(opt+'-result.json')).read_text())['anchor_sha256']
        old_model=PreparedHistoryWater(Soil(native,1),cal,anchor_hash)
        old=old_model.restore((OLD/(opt+'-sixth.bin')).read_bytes())
        model=PiecewiseWater(StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1),cal,anchor_hash)
        checkpoint=model.native(old);used,tick=model.reference.budget(20000)
        end=.53515625;model.prepare_step(old,end,tick)
        structure,_=model.structure(old,end,tick)
        residual,state,info=model.full(old,end,trace[-1]['head'],tick)
        darcy_residual,darcy_info=model.basis(old,end,trace[-1]['head'],tick)
        darcy_derivative=model.basis_derivative(old,end,trace[-1]['head'],tick)
        assert residual==trace[-1]['residual'] and abs(residual)>2e-15
        assert model.native(old)==checkpoint
        result=dict(optimization=opt,mode=mode,seconds=time.monotonic()-begin,work=used[0],
            proposal_source_native_sha256=sha(OLD/(opt+'-sixth.bin')),end=end,trial_state=asdict(state),
            trial_diagnostics=info,structure=structure,host_native_unchanged=True,accepted=False,
            darcy_residual=darcy_residual,darcy_diagnostics=darcy_info,darcy_derivative=darcy_derivative.record(),
            absorption_excess_above_Darcy=darcy_residual-residual,
            kernel_sha256=sha(Path(__file__).with_name('science03_piecewise_water.py')),
            scope='One separately budgeted fixed physical trial assessor. Does not extend, pool, reset or bypass the refused whole-proposal budget; trial residual is not admissible and host remains unchanged.')
    result['source_sha256']=sha(Path(__file__))
    (RAW/(opt+'-'+mode+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result.get(k) for k in ('optimization','mode','seconds','work','old_complete_fifth_native_exact','accepted')}))


if __name__=='__main__':
    if len(sys.argv)==3:child(*sys.argv[1:])
    else:
        for opt in ('O0','O2'):
            for mode in ('regression','fixed-trial'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,mode],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+mode+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
