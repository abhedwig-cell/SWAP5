"""Compare actual default source emission with retained qualified donor bytes."""
import argparse
import json
from pathlib import Path
import sys
import time

R=Path(__file__).resolve().parents[2]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--baseline-build',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--opt',choices=('O0','O2'),required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import daily_host as host
    from experimental_project import load
    project=load(a.cache/'independent-water',original_output=True,
        time_step_policy='configured-dtmax-physical-growth-v2',
        tillage_reference='tillage-saturated-redistribution-reference48-v1',
        water_polish_policy='tillage-strict-water-1e-12-pond-jacobian48-v2')
    before=json.loads((a.baseline_build/'BUILD.json').read_text())
    start=time.monotonic()
    actual=host.build(a.cache/'provider',a.output,budget_retry=True,runtime_checkpoint=True,
        kernel_opt=a.opt,donor_opt=a.opt,project=project,source_only=True)
    assert actual['compiler_executions']==actual['model_executions']==0
    assert actual['generated']==before['identity']['donor_generated']
    assert actual['donor_flags']==before['identity']['donor_flags']
    result=dict(status='DEFAULT_EMITTED_DONOR_SOURCES_AND_FLAGS_LITERAL',seconds=time.monotonic()-start,
        baseline_build=str(a.baseline_build),baseline_build_sha256=host.sha(a.baseline_build/'BUILD.json'),
        actual_source_emission=actual,compiler_executions=0,model_executions=0,
        full_fresh_period_PASS_claim=False)
    (a.output/'DEFAULT_EMISSION.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'])


if __name__=='__main__':main()
