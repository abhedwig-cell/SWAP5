"""Joint RC integration through public packaged commands, with original evidence.

Run outside Git from the exact distributed source. Existing criteria are unchanged.
"""
import argparse,copy,hashlib,json,math,os,platform,subprocess,sys,time,traceback,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'app/hybrid_water'),str(ROOT/'tools/solute')]
from source_identity import source_commit

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--phase',choices=('A','B'),required=True)
    p.add_argument('--reference',type=Path);a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    result=dict(status='RUNNING',source_commit=source_commit(ROOT),optimization=a.opt,platform=platform.platform(),phase=a.phase,events=[],outside_git=not(ROOT/'.git').exists(),equations_or_tolerances_changed=False)
    def save():(out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    def run(label,script,args,limit=900):
        cmd=[sys.executable,'-B',str(ROOT/script),*map(str,args)];t=time.monotonic()
        with(out/(label+'.stdout')).open('wb')as stdout,(out/(label+'.stderr')).open('wb')as stderr:
            q=subprocess.run(cmd,cwd=ROOT,stdout=stdout,stderr=stderr,timeout=limit,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
        result['events'].append(dict(label=label,command=cmd,returncode=q.returncode,seconds=time.monotonic()-t));save()
        if q.returncode:raise RuntimeError(label+' failed: '+(out/(label+'.stderr')).read_text(errors='replace')[-2400:])
        print(label,'PASS',flush=True)
    launcher='tools/solute/run_water.py';save()
    try:
        if a.phase=='A':
            args=['--output',out/'three','--optimization',a.opt]
            if a.reference:args+=['--reference',a.reference]
            run('three-full', 'tools/solute/qualify_practical_release06.py',args,1800)
            import qualify_practical_release06 as observer
            reference=a.reference or out/'three/provider';inputs=ROOT/'integration/release-consolidation01/examples/independent-water'
            base=['--model','HYBRID_NOMACRO_WATER','--experimental-project',inputs,'--original-output',
                  '--experimental-time-step-policy','configured-dtmax-physical-growth-v2',
                  '--experimental-tillage-reference','tillage-saturated-redistribution-reference48-v1',
                  '--experimental-water-polish-policy','tillage-strict-water-1e-12-pond-jacobian48-v2','--reference-work',reference]
            run('independent-build',launcher,base+['--build-only','--kernel-opt',a.opt,'--donor-opt',a.opt,'--output',out/'independent-build'])
            use=base+['--build-bundle',out/'independent-build','--timeout-seconds','300']
            run('independent-full',launcher,use+['--days','35','--checkpoint-at','35','--output',out/'independent-full'])
            run('independent-prefix',launcher,use+['--days','14','--checkpoint-at','14','--output',out/'independent-prefix'])
            run('independent-cold',launcher,use+['--days','35','--restart',out/'independent-prefix/accepted-column-1-day-14.zip','--restart-day','14','--checkpoint-at','35','--output',out/'independent-cold'])
            hot,science=observer.audit(out/'independent-full');cold,cold_science=observer.audit(out/'independent-cold')
            physical=lambda r:{k:v for k,v in r.items()if k not in('revision','column','active_tillage_state')}
            assert list(map(physical,hot[14:]))==list(map(physical,cold))
            assert observer.native(out/'independent-full/accepted-column-1-day-35.zip')==observer.native(out/'independent-cold/accepted-column-1-day-35.zip')
            result.update(independent=dict(days=35,science=science,cold_science=cold_science,complete_native_and_physical_suffix_exact=True),three=json.loads((out/'three/QUALIFICATION.json').read_text()))
        else:
            # Keep the existing control runner's exact directory contract.
            root=out;bundle=root/f'macro-release06-{a.opt}/build006';bundle.parent.mkdir()
            run('build',launcher,['--macro-v5-water','--build-only','--input',ROOT/'reference/swap-4.3.1/projects/3.macroporeflow','--output',bundle,'--kernel-opt',a.opt])
            ev=out/'macro-release06-evidence';ev.mkdir();hot=ev/'public-run'
            run('andelst-full',launcher,['--macro-v5-water','--build-bundle',bundle,'--output',hot,*sum((['--checkpoint-at',str(d)]for d in(2,232,365,480,481)),[])],7200)
            run('independent-full-read','tests/macro_release06/audit_public_period.py',['--bundle',bundle,'--run',hot,'--output',out/'FULL_AUDIT.json'])
            for start,end in((2,3),(232,233),(365,366),(480,481)):
                cold=ev/f'cold-{start}';run('cold-'+str(start),launcher,['--macro-v5-water','--build-bundle',bundle,'--restart',hot/f'accepted-day-{start}.zip','--days',end,'--output',cold])
                assert(cold/f'day-{end:04d}/native.bin').read_bytes()==(hot/f'day-{end:04d}/native.bin').read_bytes()
                assert(cold/'daily.csv').read_bytes().splitlines()==(hot/'daily.csv').read_bytes().splitlines()[:end+1]
            run('public-refusals','tests/macro_release06/public_refusals.py',['--bundle',bundle,'--checkpoint',hot/'accepted-day-2.zip','--output',ev/'preflight-refusals'])
            run('rollback-controls','tests/macro_release06/accepted_output_controls.py',['--root',out,'--opt',a.opt])
            run('independent-rollback-controls','tests/macro_release06/accepted_output_controls.py',['--root',out,'--opt',a.opt,'--label','independent009','--independent'])
            project=ROOT/'integration/release-consolidation01/examples/macro-normalized/project.json';normal=out/'normalized-build'
            run('normalized-build',launcher,['--macro-v5-project','--build-only','--input',project,'--output',normal,'--kernel-opt',a.opt,'--reuse-record',bundle/'native-build/BUILD.json'])
            run('normalized-hot',launcher,['--macro-v5-project','--build-bundle',normal,'--output',out/'normalized-hot'])
            run('normalized-cold',launcher,['--macro-v5-project','--build-bundle',normal,'--restart',out/'normalized-hot/accepted-interval-1.zip','--output',out/'normalized-cold'])
            assert(out/'normalized-hot/intervals.csv').read_bytes()==(out/'normalized-cold/intervals.csv').read_bytes()
            assert(out/'normalized-hot/interval-0002/native-final.bin').read_bytes()==(out/'normalized-cold/interval-0002/native-final.bin').read_bytes()
            result.update(andelst=json.loads((out/'FULL_AUDIT.json').read_text()),normalized=dict(complete=True,full_native_and_history_cold_exact=True,scope='Five-cell two-domain manufactured public application, not field validation'))
        result['status']='SELECTED_JOINT_RELEASE_INTEGRATION_PASS'
    except Exception as error:
        result.update(status='FAILED_ORIGINAL_EVIDENCE_PRESERVED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()

if __name__=='__main__':main()
