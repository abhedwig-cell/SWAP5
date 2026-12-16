"""Normal public builds for unchanged default references and valid analytic heat."""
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
    for n in ('provider','output','analytic-case'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--reference-cache',type=Path)
    p.add_argument('--opt',choices=('O0','O2'),required=True)
    a=p.parse_args();out=a.output;report_path=out/'BUILD_OTHER11.json';assert not report_path.exists()
    original=a.provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth'
    report=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),events=[])
    def save():report_path.write_text(json.dumps(report,indent=2)+'\n')
    save()
    try:
        for label,case,private in [('reference-numeric',original,False),('analytic',a.analytic_case,True),('reference-analytic',a.analytic_case,False)]:
            target=out/(label+'-bundle01')
            argv=[sys.executable,'-B',str(R/'tools/solute/run_water.py'),'--model','HYBRID_NOMACRO_WATER',
                  '--experimental-project',str(case),'--original-output','--reference-work',str(a.provider),
                  '--kernel-opt',a.opt,'--donor-opt',a.opt,'--build-only','--output',str(target)]
            if private:argv+=['--private-state-policy','original-private-crop-root-heat-v1']
            row=dict(label=label,argv=argv,status='RUNNING');report['events'].append(row);save();tick=time.monotonic()
            with (out/(label+'-build.stdout')).open('wb') as stdout,(out/(label+'-build.stderr')).open('wb') as stderr:
                q=subprocess.run(argv,cwd=R,stdout=stdout,stderr=stderr,timeout=180,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
            row.update(returncode=q.returncode,seconds=time.monotonic()-tick,status='ACTUAL_NORMAL_BUILD_PASS' if q.returncode==0 else 'ACTUAL_BUILD_FAILURE_RETAINED');save()
            if q.returncode:raise RuntimeError((label,q.returncode))
            if label=='reference-numeric' and a.reference_cache is not None:
                old=json.loads((a.reference_cache/(a.opt+'-BUILD.json')).read_text())['identity']
            elif label=='analytic' and (out.parent/('arch-mod10-defined-'+a.opt)/'analytic02/bundle/BUILD.json').exists():
                old=json.loads((out.parent/('arch-mod10-defined-'+a.opt)/'analytic02/bundle/BUILD.json').read_text())['identity']
            else:old=None
            if old:
                new=json.loads((target/'BUILD.json').read_text())['identity']
                keys=['donor_generated','donor_flags','donor_objects','donor_modules','ttutil_modules','ttutil_library','kernel_sources','kernel_flags','adapter','driver']
                assert all(old[k]==new[k] for k in keys),label
                row['actual_compiled_source_flags_and_provider_objects_literal_to10']=True;save()
            print('BUILT',a.opt,label,flush=True)
        report['status']='ACTUAL_NORMAL_REFERENCE_AND_ANALYTIC_BUILDS_PASS'
    except Exception as error:
        report.update(status='ACTUAL_FAILURE_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()


if __name__=='__main__':main()
