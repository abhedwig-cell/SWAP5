"""Compare actual current production emissions with earlier full water producers."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water')]
from daily_host import build
from experimental_project import load
from corrected_tspack import POLICY
import user_prepare


def main():
    parser=argparse.ArgumentParser()
    for name in ['reference-work','input','baseline-O0','baseline-O2','work','output']:
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    assert args.work.exists() and not list(args.work.iterdir()) and not args.output.exists()
    project=load(args.input,soil_table_policy=POLICY,original_output=True)
    assert not project.solute and not project.macro
    prepared=user_prepare.validate(args.reference_work)
    contexts=[]
    for opt,base in [('O0',args.baseline_O0),('O2',args.baseline_O2)]:
        old=json.loads((base/'BUILD.json').read_text())
        assert old['inputs']==dict(project.input_inventory)
        (args.work/opt).mkdir()
        emitted=build(args.reference_work,args.work/opt,budget_retry=True,runtime_checkpoint=True,
                      kernel_opt=opt,project=project,donor_opt=opt,source_only=True)
        assert emitted['actual_head']==head and not emitted['implicit_tabular_witness_selected']
        assert emitted['generated']==old['identity']['donor_generated']
        for key in ['donor_flags','donor_modules','ttutil_modules','ttutil_library']:
            assert emitted[key]==old['identity'][key],key
        assert emitted['unchanged_donor_objects']==old['identity']['donor_objects']
        for name,digest in old['identity']['kernel_sources']:
            assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest
        for key,name in [('adapter','donor_adapter.f90'),('driver','main.f90')]:
            assert hashlib.sha256((R/'app/hybrid_water'/name).read_bytes()).hexdigest()==old['identity'][key]
        assert old['identity']['compiler_sha256']==prepared['toolchain']['gfortran']['sha256']
        contexts.append(dict(optimization=opt,actual_source_emission=emitted,
                             actual_earlier_BUILD_sha256=hashlib.sha256((base/'BUILD.json').read_bytes()).hexdigest(),
                             earlier_build_root=str(base),old_BUILD_identity_rebound=False))
    assert git('rev-parse','HEAD').decode().strip()==head
    assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    result=dict(status='ACTUAL_CURRENT_WATER_EMISSIONS_AND_COMPILER_SDK_DEPENDENCIES_EXACT_TO_EARLIER_FULL_PRODUCERS',
                actual_current_observer=head,contexts=contexts,compiler_executions=0,model_executions=0,
                original_model_producers_rebound=False,current_observer_claimed_as_full_model_producer=False,
                new_full_model_PASS=False,canonical_admission=False)
    with args.output.open('x',encoding='utf8') as stream:
        json.dump(result,stream,indent=2);stream.write('\n')
    print(result['status'],flush=True)


if __name__=='__main__':main()
