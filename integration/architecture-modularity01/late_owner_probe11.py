"""Execute late-season owner refusal/retry using authenticated unchanged10 objects."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import traceback

R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('provider','bundle','prior-probe','prior-bundle','case','output','work'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--day',type=int,default=1000)
    a=p.parse_args();out=a.output.resolve();out.mkdir()
    manifest=json.loads((R/'integration/architecture-modularity01/PRIVATE_PROCESS10_DEFINED_RAW.json').read_text())
    old=json.loads((a.prior_bundle/'BUILD.json').read_text())['identity'];new=json.loads((a.bundle/'BUILD.json').read_text())['identity']
    keys=['donor_generated','donor_flags','donor_objects','donor_modules','ttutil_modules','ttutil_library','kernel_sources','kernel_flags','adapter','driver']
    assert all(old[k]==new[k] for k in keys)
    assert H(shutil.which('gfortran'))==new['compiler_sha256']
    prior=json.loads((a.prior_probe/'REPORT.json').read_text());assert prior['status']=='ACTUAL_OWNER_ROLLBACK_ENGINE_REFUSAL_AND_INDEPENDENT_RETRY_PASS'
    source_path='integration/architecture-modularity01/private_owner_probe10.f90'
    assert subprocess.check_output(['git','show',prior['head']+':'+source_path],cwd=R)==subprocess.check_output(['git','show','HEAD:'+source_path],cwd=R)
    report=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),day=a.day,
                original_probe_head=prior['head'],all_compiled_source_flags_and_dependencies_literal=True,reused_objects={},events=[],scope='Actual late-season original owner calls and existing engine refusal; zero-stock process fixture, not a second water solve')
    def save():(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
    def authentic(path):
        path=Path(path);digest=H(path)
        try:locator=path.relative_to(a.work).as_posix()
        except ValueError:raise AssertionError(path)
        if locator in manifest['members']:assert digest==manifest['members'][locator]['sha256']
        elif path.parent==a.provider/'build/swap-obj':assert digest==new['donor_objects'][path.name]
        elif path.name=='libttutil.a':assert digest==new['ttutil_library']
        else:raise AssertionError(('Unmapped reused compiler input',path))
        report['reused_objects'][str(path)]=dict(sha256=digest,accepted_locator=locator)
    def execute(label,argv):
        q=subprocess.run(list(map(str,argv)),cwd=out,capture_output=True,timeout=60)
        (out/(label+'.stdout')).write_bytes(q.stdout);(out/(label+'.stderr')).write_bytes(q.stderr)
        report['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode));save()
        assert q.returncode==0,(label,q.returncode)
    save()
    try:
        for folder in (a.prior_probe,a.prior_bundle):
            for f in folder.glob('*.mod'):authentic(f)
        main=(a.prior_probe/'swap_main.f90').read_text(encoding='cp1252');authentic(a.prior_probe/'swap_main.f90')
        anchor='if(window==150)call run_owner_probe10()';assert main.count(anchor)==1
        (out/'swap_main.f90').write_text(main.replace(anchor,f'if(window=={a.day})call run_owner_probe10()'),encoding='cp1252')
        compile=next(e['argv'] for e in prior['events'] if e['label']=='main');execute('main',compile)
        link=next(e['argv'] for e in prior['events'] if e['label']=='link');argv=[]
        for item in link:
            if item==str(a.prior_probe/'swap_main.o'):item=str(out/'swap_main.o')
            elif item==str(a.prior_probe/'private_owner_probe.exe'):item=str(out/'private_owner_probe.exe')
            elif Path(item).suffix in ('.o','.a'):authentic(item)
            argv.append(item)
        execute('link',argv);executable=out/'private_owner_probe.exe'
        for mode in ('retry','direct'):
            run=out/mode;shutil.copytree(a.case,run);text=''.join(f'{d} -1\n' for d in range(1,a.day+1));tick=time.monotonic()
            with (out/(mode+'.stdout')).open('wb') as stdout,(out/(mode+'.stderr')).open('wb') as stderr:
                q=subprocess.run([str(executable)],cwd=run,input=text.encode(),stdout=stdout,stderr=stderr,timeout=20,env={**os.environ,'PVT10_MODE':mode})
            report['events'].append(dict(label=mode,returncode=q.returncode,seconds=time.monotonic()-tick));save();assert q.returncode==0
            assert 'PVT10_REAL_ENGINE_REFUSAL' in (out/'retry.stdout').read_text() if mode=='retry' else True
        retry=out/'retry';direct=out/'direct'
        origin=(retry/'owner-origin.bin').read_bytes()
        assert origin==(retry/'owner-rollback.bin').read_bytes()==(retry/'owner-after-engine-refusal.bin').read_bytes()
        assert origin!=(retry/'owner-mutated.bin').read_bytes()
        assert (retry/'owner-end.bin').read_bytes()==(direct/'owner-end.bin').read_bytes()
        assert (retry/'owner-public-qrot.bin').read_bytes()==(direct/'owner-public-qrot.bin').read_bytes()
        assert (retry/'owner-heap-seed.bin').read_bytes()==(retry/'owner-heap-rollback.bin').read_bytes()==(direct/'owner-heap-cold.bin').read_bytes()
        report.update(status='ACTUAL_LATE_SEASON_OWNER_REFUSAL_ROLLBACK_INDEPENDENT_RETRY_PASS',owner_image_bytes=len(origin))
    except Exception as error:
        report.update(status='ACTUAL_FAILURE_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()
    print(report['status'])


if __name__=='__main__':main()
