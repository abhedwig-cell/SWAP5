"""Explicit corrected physical reference; original production generator untouched."""
from pathlib import Path
import argparse, hashlib, json, os, subprocess, sys, threading, time

R=Path(__file__).resolve().parents[2]
W=Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600')
E=W/'evidence/audit-response-spatial01/block-F-v2'
B=W/'evidence/audit-response-spatial01/block-B-v2'
P=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider')
S=Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren')
TASK='01a1e8b4-228b-75f1-8ac4-b07ca1e15713'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def child(label):
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import daily_host as h
    from experimental_project import load
    request=json.loads((E/(label+'-REQUEST.json')).read_text());factor=request['factor'];opt=request['opt']
    dest=E/label;dest.mkdir();bundle=Path(request['allocation'])/'bundle';bundle.mkdir()
    inp=B/f'grass-g{factor}-input';project=load(inp,time_step_policy=h.NO_MACRO_TIME_POLICY)
    report=dict(request=request,scope='CORRECTED_PHYSICAL_REFERENCE_NOT_ORIGINAL_NOT_ADMISSION',status='BUILDING')
    def save():(dest/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n')
    changed=[];originalrun=h.subprocess.run
    def hook(args,*positional,**kw):
        if '-c' in list(map(str,args)) and any(Path(str(v)).name=='MOD_cropdevelopment.f90' for v in args):
            path=Path(kw['cwd'])/'MOD_cropdevelopment.f90';before=path.read_bytes()
            pairs=[(b'wroot_node(1) / dz(1) - wroot_node_top(2) / dz(2)',b'wroot_node(1) / dz(1) - wroot_node_top(2)'),
                   (b'wroot_node_top(1:noddrz) * 1.0d-4 / (1.0d-2 * dz(1:noddrz))',b'wroot_node_top(1:noddrz) * 1.0d-4 / 1.0d-2')]
            after=before
            for old,new in pairs:
                assert after.count(old)==1;after=after.replace(old,new)
            restored=after
            for old,new in reversed(pairs):restored=restored.replace(new,old)
            assert restored==before and not changed
            (dest/'generated-crop-before.f90').write_bytes(before);(dest/'generated-crop-corrected-reference.f90').write_bytes(after)
            path.write_bytes(after);changed.append(dict(before_sha256=SHA(before),after_sha256=SHA(after),actual_compile_argv=list(map(str,args))))
        return originalrun(args,*positional,**kw)
    save();start=time.perf_counter()
    try:
        h.subprocess.run=hook
        try:
            donor,kernel,case,inputs,identity=h.build(P,bundle,budget_retry=False,shared_pond_transfer=False,refresh_macro_final=False,
                runtime_checkpoint=True,kernel_opt=opt,donor_opt=opt,project=project)
        finally:h.subprocess.run=originalrun
        assert len(changed)==1
        binding=h.checkpoint_identity(inputs,identity,project=project,budget_retry=False,shared_pond_transfer=False,refresh_macro_final=False)
        (dest/'ACTUAL_RESEARCH_BUILD.json').write_text(json.dumps(dict(inputs=inputs,identity=identity,binding=binding,
            donor_sha256=SHA(donor.read_bytes()),kernel_sha256=SHA(kernel.read_bytes()),two_expression_correction=changed,
            production_generator_modified=False),indent=2)+'\n')
        report.update(status='BUILT',build_seconds=time.perf_counter()-start);save()
        workers=[];expired=threading.Event();originalstart=h.start_process
        def track(*args,**kw):
            process,log=originalstart(*args,**kw);workers.append(process);return process,log
        def stop():
            expired.set()
            for p in workers:
                if p.poll() is None:p.kill()
        def run_model(name,**kw):
            out=dest/name;out.mkdir();timer=threading.Timer(60,stop);t=time.perf_counter();h.start_process=track;timer.start()
            try:result=h.run(donor,kernel,case,out,31,runtime=True,model=project.model,project=project,**kw)
            finally:
                timer.cancel();h.start_process=originalstart
                for p in workers:
                    if p.poll() is None:p.kill()
                    p.wait(timeout=5)
                workers.clear()
            assert not expired.is_set(),'MODEL_WALL_CAP_REACHED_NO_PROMOTION'
            result.update(seconds=time.perf_counter()-t,wall_cap_seconds=60)
            (out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
            assert result['first_refusal'] is None,result
            return result
        report['primary']=run_model('primary',checkpoint_day=0,publish_day=30,checkpoint_binding=binding);save()
        package=dest/'primary/accepted-column-1-day-30.zip';beforehash=SHA(package.read_bytes())
        origin=dest/'verified-origin';receipt=h.verify_checkpoint(package,30,binding,origin)
        report['cold']=run_model('cold',checkpoint_day=30,origin=origin,origin_receipt=receipt,checkpoint_binding=binding);save()
        full=[json.loads(l) for l in (dest/'primary/daily.jsonl').read_text().splitlines()]
        cold=[json.loads(l) for l in (dest/'cold/daily.jsonl').read_text().splitlines()]
        assert len(full)==31 and len(cold)==1 and full[-1]==dict(cold[0],revision=cold[0]['revision']+30)
        assert SHA(package.read_bytes())==beforehash
        report.update(status='CORRECTED_REFERENCE_31_DAYS_AND_FRESH_DAY31_EXACT',checkpoint_sha256=beforehash,
            primary_journal_sha256=SHA((dest/'primary/daily.jsonl').read_bytes()),cold_journal_sha256=SHA((dest/'cold/daily.jsonl').read_bytes()),
            cold_day31_exact=True,caller_discard_rollback='NOT_QUALIFIED_BY_THIS_BLOCK')
    except Exception as exc:report.update(status='FAILED_OR_CENSORED_NOT_PROMOTED',error=repr(exc));raise
    finally:save()

def main():
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='1')
    os.environ['PATH']='C:/msys64/ucrt64/bin;'+os.environ['PATH']
    p=argparse.ArgumentParser();p.add_argument('--child');a=p.parse_args()
    if a.child:return child(a.child)
    assert not E.exists();E.mkdir(parents=True)
    head=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','rev-parse','HEAD'],cwd=R).decode().strip()
    report=dict(source=head,protocol_commit='c0ee93cb3e',scope='CORRECTED_RESEARCH_REFERENCE_NOT_PRODUCTION',cases=[],status='RUNNING')
    def save():(E/'EXECUTION.json').write_text(json.dumps(report,indent=2)+'\n')
    try:
        for opt in ['O0','O2']:
            for factor in [1,2,4]:
                label=f'grass-g{factor}-{opt}'
                if opt=='O0' and factor==1:
                    prior=W/'evidence/audit-response-spatial01/block-F-v1'/label
                    actual=json.loads((prior/'RESULT.json').read_text())
                    full=[json.loads(l) for l in (prior/'primary/daily.jsonl').read_text().splitlines()]
                    cold=[json.loads(l) for l in (prior/'cold/daily.jsonl').read_text().splitlines()]
                    assert len(full)==31 and len(cold)==1 and full[-1]==dict(cold[0],revision=cold[0]['revision']+30)
                    package=prior/'primary/accepted-column-1-day-30.zip'
                    report['cases'].append(dict(label=label,status='RETAINED_ACTUAL_EXECUTION_INDEPENDENTLY_MATCHES_EXISTING_REVISION_OFFSET_CONTRACT',
                        actual_evidence_directory=str(prior),original_controller_status=actual['status'],
                        original_controller_failure_retained=True,actual_source=json.loads((prior.parent/(label+'-REQUEST.json')).read_text())['source'],
                        original_result_sha256=SHA((prior/'RESULT.json').read_bytes()),checkpoint_sha256=SHA(package.read_bytes()),
                        exact_original_process_revision=full[-1]['revision'],exact_fresh_process_revision=cold[0]['revision'],physical_fields_exact=True,new_model_executions=0))
                    save();continue
                raw=subprocess.check_output([sys.executable,'-B',S/'tools/storage/cleanup.py','allocate','--task',TASK,'--kind','build','--name','spatialF-'+label+'-v2','--variant',opt,'--source-ref',head,'--recipe','Actual production build/run APIs with two-line research root concentration reference; exact hook/source/binding/argv at protected block-F-v2'],cwd=S)
                (E/(label+'-allocation.json')).write_bytes(raw)
                request=dict(label=label,factor=factor,opt=opt,allocation=json.loads(raw)['path'],source=head)
                (E/(label+'-REQUEST.json')).write_text(json.dumps(request,indent=2)+'\n')
                event=dict(label=label,command=[sys.executable,'-B',str(Path(__file__)),'--child',label],status='RUNNING');report['cases'].append(event);save();start=time.perf_counter()
                with (E/(label+'.stdout')).open('wb') as stdout,(E/(label+'.stderr')).open('wb') as stderr:
                    actual=subprocess.run(event['command'],cwd=R,stdout=stdout,stderr=stderr,timeout=420)
                event.update(returncode=actual.returncode,seconds=time.perf_counter()-start,
                    stdout_sha256=SHA((E/(label+'.stdout')).read_bytes()),stderr_sha256=SHA((E/(label+'.stderr')).read_bytes()))
                save();assert actual.returncode==0,label
                event['status']=json.loads((E/label/'RESULT.json').read_text())['status'];save()
        report['status']='SIX_CORRECTED_REFERENCE_ONSET_AND_COLD_CONTINUATIONS_EXECUTED'
    except Exception as exc:report.update(status='FAILED_OR_CENSORED_NOT_PROMOTED',error=repr(exc));raise
    finally:save()
    print(report['status'])

if __name__=='__main__':main()
