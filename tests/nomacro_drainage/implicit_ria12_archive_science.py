"""Read original stage20 archives at their genuine producer identities."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,io,json,subprocess,tarfile,zipfile
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from implicit_ria12_science import observe

R=Path(__file__).resolve().parents[2]
PRODUCER='be314a2e7ec0aca5bdb33d00d9e554d93b45df30'
PARENT='ca03da410b291a4b278d545cf84b73873b9dbcd3'
WINDOWS='65ce8a454e5355c4ebeadc0f9f6376fa901092876b79dfc11f1d9e0c5aaf550b'
ARTIFACTS={'O0':'bd827ee4ccb5c275ad5534b967c22c14cf66451cf8ea086dc353fd07cf262355','O2':'33e1b5720bd8883c5b1998b2043efd0f11ec4f8cae5c350dcd239e1f8a4d41c6'}
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)


def source_capture(store,stack,producer=PRODUCER,workflow='.github/workflows/nomacro-implicit-ria12-state20-ubuntu.yml'):
    expected={line.split('\t',1)[1]:line.split('\t',1)[0].split()[2] for line in git('ls-tree','-r',producer).decode().splitlines()}
    captured=json.loads(store.get('source/RESULT.json'));raw=store.get('source/actual-producer-source.zip')
    assert captured['producer_head']==producer and len(raw)==captured['bytes'] and SHA(raw)==captured['sha256']
    cap=stack.enter_context(zipfile.ZipFile(io.BytesIO(raw)))
    absent={n for n,item in captured['members'].items() if item.get('checkout')=='ABSENT'}
    assert all(n.startswith('reference/swap-4.3.1/') for n in absent)
    assert set(cap.namelist())==set(captured['members'])-absent
    def check(name,value,item):
        assert len(value)==item['bytes'] and SHA(value)==item['sha256']
        assert item['git_blob']==expected[name]==hashlib.sha1(b'blob '+str(len(value)).encode()+b'\0'+value).hexdigest()
    for name,item in captured['members'].items():
        if name in absent:assert item==dict(git_blob=expected[name],checkout='ABSENT')
        else:check(name,cap.read(name),item)
    controller=json.loads(store.get('controller-source.json'));raw=store.get('controller-source.tar')
    assert controller['producer_head']==producer and len(raw)==controller['bytes'] and SHA(raw)==controller['sha256']
    tar=stack.enter_context(tarfile.open(fileobj=io.BytesIO(raw)));assert {m.name for m in tar.getmembers()}==set(controller['members'])
    for name,item in controller['members'].items():check(name,tar.extractfile(name).read(),item)
    assert store.get('actual-workflow.yml')==git('show',producer+':'+workflow)
    assert store.get('actual-workflow-git-blob.txt').decode().strip()==expected[workflow]
    prepared=json.loads(store.get('provider-PREPARED.json'));assert prepared['original_model_executions']==prepared['active_macro_executions']==0
    for name,digest in prepared['provider_files'].items():
        if name.startswith('build/'):assert SHA(store.get('original-provider-build/'+name[6:]))==digest
    return dict(actual_producer=producer,actual_source_members=len(cap.namelist()),actual_controller_members=len(controller['members']),explicitly_absent_reference_members=len(absent),toolchain=prepared['toolchain'])


def controls(store,prefix,build_digest):
    q=json.loads(store.get(prefix+'/RESULT.json'))
    assert q['status']=='ACTUAL_RIA12_NATIVE_OWN_POSITIVE_AND20_REFUSALS_PASS_ZERO_MODEL_DAYS'
    assert q['genuine_own_positive_ready'] and len(q['refusals'])==20 and q['model_days']==0 and q['actual_BUILD_sha256']==build_digest
    out=store.get(prefix+'/genuine-own-positive/donor.stdout')
    assert b'HYBRID_READY' in out and b'HYBRID_DAY_RETURN' not in out and not store.get(prefix+'/genuine-own-positive/donor.stderr')
    for item in q['refusals']:
        root=prefix+'/'+item['attack'];raw=store.get(root+'/origin/macro.bin')
        assert SHA(raw)==item['mutant_sha256']
        stdout=store.get(root+'/donor.stdout');stderr=store.get(root+'/donor.stderr')
        assert b'HYBRID_READY' not in stdout and b'HYBRID_DAY_RETURN' not in stdout and b'ERROR STOP' in stderr
        assert SHA(stderr)==item['stderr_sha256']
    return dict(own_positive=True,compiled_native_refusals=20,model_days=0)


def transactions(store,prefix,primary,profile):
    q=json.loads(store.get(prefix+'/RESULT.json'))
    assert q['status']=='ACTUAL_RIA12_DISCARD_REPLAY_ACCEPT_AND_RECOVERED_FOLLOWING_DAY_PASS'
    assert q['origin_day']==15 and all(q[k] for k in ['discard_no_day_advance','replay_exact','accept_exact','recovered_next_day_exact','origin_unchanged'])
    origin=primary.get(profile+'/trajectory/accepted-column-1-day-15.zip')
    epoch=json.loads(primary.get(profile+'/trajectory/BUILD.json'))['identity']['original_output']['original_output_epoch']
    rows=[json.loads(line) for line in primary.get(profile+'/trajectory/daily.jsonl').splitlines()]
    data=[]
    for file,day in [('external/trial-1/accepted-column-1-day-16.zip',16),('external/trial-2/accepted-column-1-day-16.zip',16),('external/accepted-column-1-day-16.zip',16),('recovered/trial-1/accepted-column-1-day-17.zip',17)]:
        with zipfile.ZipFile(io.BytesIO(store.get(prefix+'/'+file))) as z:
            envelope=json.loads(z.read('checkpoint.json'));row=envelope['receipt']
            assert row['revision']==1 and rows[day-1]['revision']==day
            if file=='external/accepted-column-1-day-16.zip':
                coupling=row['coupling'];assert coupling['id']=='original-output' and coupling['revision']==1 and coupling['origin_revision']==0
                assert coupling['origin_day']==15 and coupling['origin_sha256']==SHA(origin) and coupling['forcing']=='original-project'
                assert coupling['window_day1900']==[epoch+15,epoch+16]
                assert set(row)==set(rows[day-1])|{'coupling'}
            else:assert set(row)==set(rows[day-1])
            assert all(row[k]==rows[day-1][k] for k in rows[day-1] if k!='revision')
            for name,digest in envelope['files'].items():assert SHA(z.read(name))==digest
            with zipfile.ZipFile(io.BytesIO(primary.get(profile+'/trajectory/accepted-column-1-day-'+str(day)+'.zip'))) as uninterrupted:
                for name in ['macro.bin','result.end']:assert z.read(name)==uninterrupted.read(name)
            data.append({name:z.read(name) for name in ['macro.bin','result.end']})
    assert data[0]==data[1]==data[2]
    return dict(discard_replay_accept_complete_native_exact=True,recovery_next_day_exact_to_original_full_ledger=True)


def audit(revision,platform):
    assert platform in ['Windows','Ubuntu'];retained=GitArchiveSource(R,revision);reports=[];pairs={};sources=[]
    with ExitStack() as stack:
        accepted=Archive(GitArchiveSource(R,PARENT),'RIA12_THERMAL_WINDOWS_RAW_V1',stack)
        assert accepted.record['sha256']=='92072540423ee7142ba1f360761987771b8f34d869c252875bca533c324a1004'
        windows=Archive(retained,'IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1',stack) if platform=='Windows' else None
        if windows:assert windows.record['sha256']==WINDOWS
        for opt in ['O0','O2']:
            store=windows or Archive(retained,'IMPLICIT_RIA12_STATE20_FIRST_UBUNTU_'+opt+'_ORIGINAL_V1',stack)
            if platform=='Ubuntu':
                assert store.record['sha256']==ARTIFACTS[opt] and store.record['actual_scientific_producer']==PRODUCER
                sources.append(source_capture(store,stack))
            for case in ['water-snow0','water-snow1','cde-snow0','cde-snow1']:
                profile='observations/implicit-ria12-state20-full-'+case+'-'+opt+'-v3' if windows else 'current/'+case
                compiled='compiled/closure20-implicit-ria12-full-'+case+'-'+opt+'-v3/bundle' if windows else 'compiled/'+case+'/bundle'
                inputs='observations/implicit-ria12-state20-inputs-v1/'+case if windows else 'inputs/'+case
                rows,report=observe(store.view(profile),store.view(compiled),store.view(inputs))
                assert report['actual_binary_producer']==report['actual_trajectory_observer']
                assert report['actual_binary_producer']==(git('rev-parse','9ae37bed0a').decode().strip() if windows else PRODUCER)
                for name in report['original_input_inventory']:
                    before=accepted.get('evidence/ria12-thermal-snow-inputs-v1/'+case+'/'+name);after=store.get(inputs+'/'+name)
                    if name=='swap.swp':
                        assert len(before)==len(after);changed=[i for i,(a,b) in enumerate(zip(before,after)) if a!=b]
                        assert len(changed)==1 and before[changed[0]:changed[0]+1]==b'0' and after[changed[0]:changed[0]+1]==b'1'
                        assert before[:changed[0]].endswith(b'SWKIMPL = ')
                    else:assert before==after
                digest=SHA(store.get(compiled+'/BUILD.json'))
                native_prefix='observations/implicit-ria12-state20-native-'+case+'-'+opt+'-v4' if windows else 'native-'+case
                native=controls(store,native_prefix,digest)
                tx_prefix='observations/implicit-ria12-state20-transactions-'+case+'-'+opt+'-v1' if windows else 'transactions-'+case
                tx=transactions(store,tx_prefix,store,profile)
                with zipfile.ZipFile(io.BytesIO(store.get(profile+'/trajectory/accepted-column-1-day-35.zip'))) as z:state={n:z.read(n) for n in ['macro.bin','result.end']}
                if case in pairs:assert pairs[case]==(rows,state)
                else:pairs[case]=(rows,state)
                reports.append(dict(science=report,native=native,transactions=tx))
    return dict(status='ORIGINAL_IMPLICIT_RIA12_FULL_INPUT_SOURCE_NATIVE_AND_TRANSACTION_ARCHIVES_PASS',platform=platform,contexts=reports,source_captures=sources,primary_days=280,exact_cold_windows=24,native_own_positives=8,compiled_native_refusals=160,public_transactions=8,O0_O2_all_physical_rows_and_native_exact=True,compiler_executions=0,model_executions=0,canonical_admission=False)
