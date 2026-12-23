"""Continue an actually censored RC Andelst campaign; never replay accepted days.

Original reports are immutable. Native/solver acceptance and20s budgets stay fixed.
Only the orchestration watchdog is corrected after measured runtime diagnosis.
"""
import argparse,hashlib,json,math,os,subprocess,sys,time,traceback,zipfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--physical-source',type=Path,required=True)
    p.add_argument('--original-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    source=a.physical_source.resolve();old=a.original_root.resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    sys.path.insert(0,str(source/'app/hybrid_water'));from source_identity import source_commit
    from native_inventory import read_native
    original=json.loads((old/'RESULT.json').read_text());assert original['status']=='FAILED_ORIGINAL_EVIDENCE_PRESERVED'and'TimeoutExpired'in original['error']
    assert source_commit(source)==original['source_commit'];opt=original['optimization'];bundle=old/f'macro-release06-{opt}/build006';prefix=old/'macro-release06-evidence/public-run';capsule=prefix/'latest-accepted.zip'
    prefix_report=json.loads((prefix/'RESULT.json').read_text());old_report_bytes=(old/'RESULT.json').read_bytes();old_period_bytes=(prefix/'RESULT.json').read_bytes();origin_bytes=capsule.read_bytes()
    with zipfile.ZipFile(capsule)as z:checkpoint=json.loads(z.read('record.json'))
    start=checkpoint['day'];assert 0<start<481 and start==prefix_report['accepted_day']==len(checkpoint['rows'])
    assert len(prefix_report['day_routes'])==start and all(r['returncode']==0 and not r['censored']and r['seconds']<=r['limit_seconds']==20 for r in prefix_report['day_routes'])
    result=dict(status='RUNNING_ONLY_PREVIOUSLY_MISSING_SUFFIX',actual_physical_source=original['source_commit'],orchestrator_sha256=H(Path(__file__).read_bytes()),start_accepted_day=start,selected_new_days=[start+1,481],old_accepted_days_reexecuted=0,native_limit_seconds=20,controller_limit_seconds=7200,original_failed_report_sha256=H(old_report_bytes),original_period_report_sha256=H(old_period_bytes),original_capsule_sha256=H(origin_bytes),events=[])
    def save():(out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    def call(label,script,args,limit=7200):
        command=[sys.executable,'-B',str(source/script),*map(str,args)];t=time.monotonic()
        with(out/(label+'.stdout')).open('wb')as stdout,(out/(label+'.stderr')).open('wb')as stderr:r=subprocess.run(command,cwd=source,capture_output=False,stdout=stdout,stderr=stderr,timeout=limit,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
        result['events'].append(dict(label=label,command=command,returncode=r.returncode,seconds=time.monotonic()-t));save()
        if r.returncode:raise RuntimeError(label+' '+(out/(label+'.stderr')).read_text(errors='replace')[-2000:])
    save()
    try:
        new=out/'continued-full';launcher='tools/solute/run_water.py'
        args=['--macro-v5-water','--build-bundle',bundle,'--restart',capsule,'--output',new]
        for day in(232,365,480,481):
            if day>start:args+=['--checkpoint-at',day]
        call('missing-primary-suffix',launcher,args)
        current=json.loads((new/'RESULT.json').read_text());assert current['status']=='FULL_ORIGINAL_PERIOD_COMPLETED'and current['accepted_day']==481
        rows=[json.loads(line)for line in(new/'daily.jsonl').read_text().splitlines()];assert rows[:start]==checkpoint['rows']and len(rows)==481
        routes=prefix_report['day_routes']+current['day_routes'];assert len(routes)==481 and[r['day']for r in routes]==list(range(1,482))
        assert all(r['returncode']==0 and not r['censored']and r['seconds']<=r['limit_seconds']==20 for r in routes)
        material=(bundle/'input/native-input/material.bin').read_bytes();previous=None;origin=None;incoming=[];outgoing=[];maximum=0.;peak=0.;component=0.
        for day,row in enumerate(rows,1):
            folder=(prefix if day<=start else new)/f'day-{day:04d}';before=read_native((folder/'native.bin-initial.bin').read_bytes(),material);after=read_native((folder/'native.bin').read_bytes(),material)
            assert before['clock']==day-1 and after['clock']==day and after['sha256']==row['native_sha256']
            if previous is not None:assert before['sha256']==previous['sha256']
            else:origin=before['stock_cm']
            assert before['stocks_cm']==row['stocks_start_cm']and after['stocks_cm']==row['stocks_end_cm'];incoming.append(row['in_cm']);outgoing.append(row['out_cm'])
            error=math.fsum([after['stock_cm'],-before['stock_cm'],-row['in_cm'],row['out_cm']]);total=math.fsum([after['stock_cm'],-origin,-math.fsum(incoming),math.fsum(outgoing)])
            c=row['components_cm'];m=math.fsum([c[0],-c[2],-c[4],-c[5],-c[6]]);w=math.fsum([c[1],-c[3],-c[7],c[8],c[9]])
            assert max(abs(error),abs(total),abs(m),abs(w),abs(math.fsum(c[2:4])))<=1e-9
            maximum=max(maximum,abs(error));peak=max(peak,abs(total));component=max(component,abs(m),abs(w));previous=after
        for cut,end in((2,3),(232,233),(365,366),(480,481)):
            parent=prefix if cut<=start else new;expected=prefix if end<=start else new;folder=out/('cold-'+str(cut))
            call('cold-'+str(cut),launcher,['--macro-v5-water','--build-bundle',bundle,'--restart',parent/f'accepted-day-{cut}.zip','--days',end,'--output',folder])
            assert(folder/f'day-{end:04d}/native.bin').read_bytes()==(expected/f'day-{end:04d}/native.bin').read_bytes()
            assert(folder/'daily.csv').read_bytes().splitlines()==(new/'daily.csv').read_bytes().splitlines()[:end+1]
        call('public-refusals','tests/macro_release06/public_refusals.py',['--bundle',bundle,'--checkpoint',prefix/'accepted-day-2.zip','--output',out/'preflight-refusals'])
        call('accepted-output','tests/macro_release06/accepted_output_controls.py',['--root',old,'--opt',opt])
        call('independent-output','tests/macro_release06/accepted_output_controls.py',['--root',old,'--opt',opt,'--label','independent009','--independent'])
        assert(old/'RESULT.json').read_bytes()==old_report_bytes and(prefix/'RESULT.json').read_bytes()==old_period_bytes and capsule.read_bytes()==origin_bytes
        result.update(status='MISSING_SUFFIX_COMPLETE_WITHOUT_ACCEPTED_DAY_REPLAY',complete_days=481,prefix_days=start,new_primary_days=481-start,maximum_daily_water_cm=maximum,maximum_original_initial_water_cm=peak,maximum_component_water_cm=component,all_complete_native_cold_and_history_exact=True,all481_native_budgets_unchanged=True,original_failed_roles_unchanged=True)
    except Exception as error:result.update(status='FAILED_CONTINUATION_RAW_PRESERVED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()
    print(result['status'],flush=True)

if __name__=='__main__':main()
