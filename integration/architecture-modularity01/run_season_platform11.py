"""Fresh per-platform annual science qualification with bounded native requests."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

R=Path(__file__).resolve().parents[2]
D=R/'integration/architecture-modularity01'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--provider',type=Path,required=True)
    p.add_argument('--work',type=Path,required=True)
    p.add_argument('--opt',choices=('O0','O2'),required=True)
    a=p.parse_args();w=a.work;w.mkdir();out=w/('arch-mod11-season-'+a.opt);out.mkdir()
    report=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),opt=a.opt,events=[])
    def save():(w/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
    def run(label,script,*args):
        argv=[sys.executable,'-B',str(D/script),*map(str,args)];tick=time.monotonic()
        row=dict(label=label,argv=argv,status='RUNNING');report['events'].append(row);save()
        with (w/(label+'.stdout')).open('wb') as stdout,(w/(label+'.stderr')).open('wb') as stderr:
            q=subprocess.run(argv,cwd=R,stdout=stdout,stderr=stderr,timeout=900,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
        row.update(returncode=q.returncode,seconds=time.monotonic()-tick,status='PASS' if q.returncode==0 else 'ACTUAL_FAILURE_RETAINED');save()
        if q.returncode:raise RuntimeError((label,q.returncode))
    save()
    try:
        original=a.provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth';analytic=w/'analytic-input'
        run('analytic-input','make_analytic_season11.py','--source',original,'--output',analytic)
        argv=[sys.executable,'-B',str(R/'tools/solute/run_water.py'),'--model','HYBRID_NOMACRO_WATER','--experimental-project',str(original),'--original-output',
              '--private-state-policy','original-private-crop-root-heat-v1','--reference-work',str(a.provider),'--kernel-opt',a.opt,'--donor-opt',a.opt,'--build-only','--output',str(out/'numeric-bundle01')]
        with (w/'primary-build.stdout').open('wb') as stdout,(w/'primary-build.stderr').open('wb') as stderr:
            q=subprocess.run(argv,cwd=R,stdout=stdout,stderr=stderr,timeout=180)
        report['events'].append(dict(label='primary-build',argv=argv,returncode=q.returncode));save();assert q.returncode==0
        run('other-builds','build_season_bundles11.py','--provider',a.provider,'--output',out,'--analytic-case',analytic,'--opt',a.opt)
        for mode,case in [('numeric',original),('analytic',analytic)]:
            bundle=out/(mode+'-bundle01')
            run(mode+'-year1','observe_season11.py','--provider',a.provider,'--bundle',bundle,'--case-path',case,'--days',366,'--opt',a.opt,'--output',out/(mode+'-year1'))
            run(mode+'-annual','annual_seasons11.py','--provider',a.provider,'--bundle',bundle,'--case',case,'--first-year',out/(mode+'-year1/actual'),'--opt',a.opt,'--output',out/(mode+'-annual01'))
            warm=out/('numeric-native-warm04' if a.opt=='O0' and mode=='numeric' else 'numeric-native03' if mode=='numeric' else 'analytic-native-warm01')
            run(mode+'-warm','native_season_witness11.py','--provider',a.provider,'--bundle',bundle,'--case',case,'--annual-warm','--output',warm)
            reference_bundle=out/('reference-'+mode+'-bundle01')
            run(mode+'-original-reference','native_season_witness11.py','--provider',a.provider,'--bundle',reference_bundle,'--case',case,'--annual-warm','--output',out/('reference-'+mode+'-native01'))
            if a.opt=='O0' and mode=='analytic':
                for selected_opt in ('O0','O2'):
                    run('original-temperature-control-'+selected_opt,'native_season_witness11.py','--provider',a.provider,'--bundle',reference_bundle,'--case',case,
                        '--annual-warm','--original-temperature-opt',selected_opt,'--output',out/('reference-analytic-temperature-'+selected_opt+'-native02'))
            start=366;origin=out/(mode+'-year1/actual/accepted-column-1-day-366.zip')
            for year,end in zip(range(1981,1985),(731,1096,1461,1827)):
                run(mode+'-cold-'+str(year),'native_season_witness11.py','--provider',a.provider,'--bundle',bundle,'--case',case,'--first',start,'--last',end,'--origin',origin,'--output',out/(mode+'-cold-state-'+str(year)))
                start=end;origin=out/(mode+'-annual01')/str(year)/f'accepted-column-1-day-{end}.zip'
            run(mode+'-late-owner','probe_private_owner10.py','--provider',a.provider,'--bundle',bundle,'--case',case,'--day',1000,'--output',out/(mode+'-late-owner01'))
            # The existing full fresh owner probe and the local authenticated
            # object-reuse probe execute the same native refusal/retry oracles.
            # Record the actual fresh role; the auditor accepts both names.
            run(mode+'-public-rollback','external_season11.py','--provider',a.provider,'--bundle',bundle,'--case',case,'--origin',out/(mode+'-year1/actual/accepted-column-1-day-366.zip'),
                '--trajectory',out/(mode+'-annual01/ALL_DAYS.jsonl'),'--day',366,'--output',out/(mode+'-external-year02'))
            for label,selected in [(mode,bundle),('reference-'+mode,reference_bundle)]:
                run('emission-'+label,'verify_season_emission11.py','--provider',a.provider,'--bundle',selected,'--case',case,'--opt',a.opt,'--source-cache',w/'reference-source-cache',
                    '--output',w/('emission-'+label))
        run('final-audit','audit_seasons11.py','--work',w,'--opt',a.opt,'--output',w/'audit')
        report['status']='ACTUAL_FULL_SEASON_PLATFORM_QUALIFICATION_PASS'
    except Exception as error:
        report.update(status='ACTUAL_FAILURE_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()
    print(report['status'],a.opt)


if __name__=='__main__':main()
