"""Exercise the normal builder API and ordinary CLI with the explicit typed interface."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

R=Path(__file__).resolve().parents[2]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--opt',choices=('O0','O2'),required=True)
    p.add_argument('--reuse-typed',type=Path)
    p.add_argument('--build-bundle',type=Path)
    a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import daily_host as host
    from experimental_project import load
    from original_typed_build import INTERFACE
    case=a.cache/'independent-water';reference=a.cache/'provider'
    project=load(case,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',
        tillage_reference='tillage-saturated-redistribution-reference48-v1',
        water_polish_policy='tillage-strict-water-1e-12-pond-jacobian48-v2')
    record=dict(status='RUNNING',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),
        optimization=a.opt,events=[],normal_builder_api=True,ordinary_public_build_bundle_CLI=True,
        HeadCalc_source_injection=False,qualification_or_admission_claim=False)
    bundle=a.build_bundle.resolve() if a.build_bundle else out/'bundle'
    def save():(out/'PUBLIC_TYPED.json').write_text(json.dumps(record,indent=2)+'\n')
    def run(label,extra):
        command=[sys.executable,'-B',str(R/'tools/solute/run_water.py'),'--model',project.model,
            '--experimental-project',str(case),'--original-output','--reference-work',str(reference),
            '--experimental-time-step-policy',project.time_step_policy,
            '--experimental-tillage-reference',project.tillage_reference,
            '--experimental-water-polish-policy',project.water_polish_policy,
            '--experimental-hydraulic-interface',INTERFACE,
            '--build-bundle',str(bundle),'--output',str(out/label),'--timeout-seconds','20',*map(str,extra)]
        tick=time.monotonic()
        with (out/(label+'.stdout')).open('wb') as stdout,(out/(label+'.stderr')).open('wb') as stderr:
            q=subprocess.run(command,cwd=R,stdout=stdout,stderr=stderr,timeout=60,
                env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
        record['events'].append(dict(label=label,argv=command,returncode=q.returncode,seconds=time.monotonic()-tick));save()
        assert q.returncode==0,(label,q.returncode)
        actual=json.loads((out/label/'RESULT.json').read_text())
        assert actual['first_refusal'] is None
        assert actual['committed_days']==actual['requested_days']-(actual['origin_day'] or 0)
    save()
    try:
        if a.build_bundle:
            from daily_coupling import validate_bundle
            validate_bundle(bundle,reference,project)
            record.update(new_builder_invoked=False,unchanged_existing_bundle=str(bundle),
                          original_BUILD_sha256=host.sha(bundle/'BUILD.json'))
        else:
            bundle.mkdir();tick=time.monotonic()
            donor,kernel,actual_case,inputs,identity=host.build(reference,bundle,budget_retry=True,
                runtime_checkpoint=True,kernel_opt=a.opt,donor_opt=a.opt,project=project,hydraulic_interface=INTERFACE,
                typed_reuse_record=a.reuse_typed)
            binding=host.checkpoint_identity(inputs,identity,project=project,budget_retry=True,
                shared_pond_transfer=False,refresh_macro_final=False)
            meta=dict(project=dict(case=project.case,model=project.model,start_date=project.start_date,
                nodes=project.nodes,water_tolerance=project.water_tolerance),inputs=inputs,identity=identity,binding=binding,
                executable_sha256={'donor':host.sha(donor),'kernel':host.sha(kernel)})
            (bundle/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n')
            record['events'].append(dict(label='normal-builder',seconds=time.monotonic()-tick,returncode=0));save()
        run('direct',['--days',35,'--checkpoint-at',35])
        run('prefix',['--days',2,'--checkpoint-at',2])
        origin=out/'prefix/accepted-column-1-day-2.zip'
        before=host.sha(origin)
        run('cold',['--days',35,'--checkpoint-at',35,'--restart',origin,'--restart-day',2])
        assert host.sha(origin)==before
        import zipfile
        with zipfile.ZipFile(out/'direct/accepted-column-1-day-35.zip') as x,zipfile.ZipFile(out/'cold/accepted-column-1-day-35.zip') as y:
            assert all(x.read(n)==y.read(n) for n in host.CHECKPOINT_FILES)
        record.update(status='NORMAL_PUBLIC_TYPED35_AND_OWN_COLD_PASS',complete_native_byte_exact=True,
            original_accepted_origin_preserved=True)
        if a.build_bundle:assert host.sha(bundle/'BUILD.json')==record['original_BUILD_sha256']
    except Exception as error:
        record.update(status='ACTUAL_NORMAL_PUBLIC_TYPED_FAILURE_RETAINED',error=repr(error),traceback=traceback.format_exc())
        raise
    finally:save()
    print(record['status'])


if __name__=='__main__':main()
