"""Continue actual corrected reference packages; no rebuilds or input mutation."""
from pathlib import Path
import argparse, hashlib, json, os, subprocess, sys, threading, time

R=Path(__file__).resolve().parents[2]
W=Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600')
ROOT=W/'evidence/audit-response-spatial01'
E=ROOT/'block-G-v1';F=ROOT/'block-F-v2';B=ROOT/'block-B-v2'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def child(label):
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import daily_host as h
    from experimental_project import load
    request=json.loads((E/(label+'-REQUEST.json')).read_text());prior=Path(request['actual_prior_directory'])
    meta=json.loads((prior/'ACTUAL_RESEARCH_BUILD.json').read_text());build=Path(request['original_allocation'])/'bundle'
    donor=build/'day_donor.exe';kernel=build/'day_kernel.exe'
    assert SHA(donor.read_bytes())==meta['donor_sha256'] and SHA(kernel.read_bytes())==meta['kernel_sha256']
    project=load(B/f"grass-g{request['factor']}-input",time_step_policy=h.NO_MACRO_TIME_POLICY)
    output=E/label;output.mkdir();origin=output/'verified-origin'
    package=prior/'primary/accepted-column-1-day-30.zip';package_sha=SHA(package.read_bytes())
    receipt=h.verify_checkpoint(package,30,meta['binding'],origin)
    report=dict(request=request,scope='CORRECTED_PHYSICAL_REFERENCE_NOT_ORIGINAL_NOT_ADMISSION',
        immutable_day30_package_sha256=package_sha,status='RUNNING',model_wall_cap_seconds=60)
    def save():(output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n')
    workers=[];expired=threading.Event();originalstart=h.start_process
    def track(*args,**kw):
        process,log=originalstart(*args,**kw);workers.append(process);return process,log
    def stop():
        expired.set()
        for p in workers:
            if p.poll() is None:p.kill()
    h.start_process=track;timer=threading.Timer(60,stop);start=time.perf_counter();save();timer.start()
    try:
        report.update(h.run(donor,kernel,B/f"grass-g{request['factor']}-input",output,400,checkpoint_day=30,origin=origin,
            origin_receipt=receipt,runtime=True,publish_day=400,checkpoint_binding=meta['binding'],model=project.model,project=project))
        assert SHA(package.read_bytes())==package_sha
        report['status']='EXECUTED_370_CORRECTED_REFERENCE_DAYS' if report['first_refusal'] is None else 'MODEL_REFUSED_NOT_PROMOTED'
        if report['first_refusal'] is None:
            assert report['committed_days']==370
            report['accepted_day400_package_sha256']=SHA((output/'accepted-column-1-day-400.zip').read_bytes())
    except Exception as exc:
        report.update(status='MODEL_WALL_CAP_CENSORED' if expired.is_set() else 'FAILED_REFERENCE_CONTINUATION_NOT_PROMOTED',error=repr(exc))
        raise
    finally:
        timer.cancel();h.start_process=originalstart
        for p in workers:
            if p.poll() is None:p.kill()
            p.wait(timeout=5)
        report.update(seconds=time.perf_counter()-start)
        if (output/'daily.jsonl').exists():report['actual_journal_sha256']=SHA((output/'daily.jsonl').read_bytes())
        save()

def main():
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='1')
    os.environ['PATH']='C:/msys64/ucrt64/bin;'+os.environ['PATH']
    parser=argparse.ArgumentParser();parser.add_argument('--child');a=parser.parse_args()
    if a.child:return child(a.child)
    assert not E.exists();E.mkdir(parents=True)
    f=json.loads((F/'EXECUTION.json').read_text());assert f['status']=='SIX_CORRECTED_REFERENCE_ONSET_AND_COLD_CONTINUATIONS_EXECUTED'
    head=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','rev-parse','HEAD'],cwd=R).decode().strip()
    report=dict(source_controller=head,protocol='PROTOCOL_G_V1.md',compiler_executions=0,cases=[],status='RUNNING')
    def save():(E/'EXECUTION.json').write_text(json.dumps(report,indent=2)+'\n')
    try:
        for case in f['cases']:
            label=case['label'];prior=Path(case.get('actual_evidence_directory',str(F/label)))
            pr=json.loads((prior/'RESULT.json').read_text());request=pr['request'];request=dict(request,actual_prior_directory=str(prior),original_allocation=request['allocation'])
            (E/(label+'-REQUEST.json')).write_text(json.dumps(request,indent=2)+'\n')
            event=dict(label=label,actual_producer_source=request['source'],command=[sys.executable,'-B',str(Path(__file__)),'--child',label],status='RUNNING')
            report['cases'].append(event);save();start=time.perf_counter()
            with (E/(label+'.stdout')).open('wb') as stdout,(E/(label+'.stderr')).open('wb') as stderr:
                try:
                    p=subprocess.run(event['command'],cwd=R,stdout=stdout,stderr=stderr,timeout=90);event['returncode']=p.returncode
                except Exception as exc:event['exception']=repr(exc)
            event.update(seconds=time.perf_counter()-start,stdout_sha256=SHA((E/(label+'.stdout')).read_bytes()),stderr_sha256=SHA((E/(label+'.stderr')).read_bytes()))
            resultpath=E/label/'RESULT.json'
            event['status']=json.loads(resultpath.read_text())['status'] if resultpath.exists() else 'FAILED_NO_RESULT_NOT_PROMOTED'
            save()
        report['status']='SIX_CORRECTED_CONTINUATIONS_OBSERVED_WITH_ORIGINAL_FAILURE_ROLES'
    finally:save()
    print(report['status']);print([(v['label'],v['status']) for v in report['cases']])

if __name__=='__main__':main()
