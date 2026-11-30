"""Own current implicit tabular composition and preserve genuine admitted M18.

Old owners run only their stateless archive readers, at their real producer
identities. No source namespace, HEAD, BUILD or scientific receipt is rebound.
"""
import hashlib,io,json,re,zipfile
from contextlib import ExitStack
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from implicit_tabular_source_inverse import R,PARENT,git,audit as inverse
from implicit_tabular_archive_science import audit as science,PRODUCER
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files,materialized
from ci_checkout_scope07_inherited_custody import original_git_payload

SEALED='dd21e1a57809a75f770b3412b52bd0e7de4d9daa'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_drainage/implicit_tabular_verify.py'
SHA=lambda raw:hashlib.sha256(raw).hexdigest()


def data_source():return GitArchiveSource(R,git('rev-parse','HEAD').decode().strip())


def source():
    head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
    current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys()
    tracked=tracked_working_files();metadata={PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json'}
    pending=[];observed=0
    for path,(mode,kind,digest) in current.items():
        assert mode!='120000' and kind=='blob' and tracked[path][1:]==(mode,digest)
        if path not in metadata|{SELF}:assert current[path]==frozen[path],'Changed actual frozen dependency: '+path
        if not materialized(path,tracked):continue
        raw=(R/path).read_bytes()
        if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=digest:pending.append((path,digest,SHA(raw)))
        observed+=1
    pattern=br"(?m)^SEALED='[0-9a-f]{40}'$"
    after,n=re.subn(pattern,b"SEALED='SOURCE_ANCHOR'",git('show','HEAD:'+SELF))
    before,m=re.subn(pattern,b"SEALED='SOURCE_ANCHOR'",git('show',SEALED+':'+SELF))
    assert n==m==1 and after==before,'Changed source-owner body'
    eols,commands=actual_eol_inventory([path for path,_,_ in pending])
    for path,digest,original in pending:
        raw=(R/path).read_bytes();assert SHA(raw)==original;original_git_payload(raw,path,digest,eols)
    physical=inverse()
    assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
    return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_working_files_checked=observed,
                actual_Git_eol_batch_commands=commands,physical_source_inverse=physical,projected_identity=False)


def parent_admission():
    data=data_source();name='HISTORICAL_TSPACK_STATE18_MERGE_RECEIPT_V1.json';raw=(data/name).read_bytes()
    assert raw==git('show','df182d7cfee69bf02778f95ed7d5b81697b147b3:'+PREFIX+name)
    q=json.loads(raw);assert q['actual_merge']==PARENT and q['canonical_admission'] is True
    assert q['coadmission']['contexts']==1076
    assert git('rev-parse',PARENT+'^{tree}').decode().strip()==q['whole_tree']
    assert git('show','-s','--format=%P',PARENT).decode().split()==q['ordered_parents']
    with ExitStack() as stack:
        store=Archive(data,'HISTORICAL_TSPACK_STATE18_ADMISSION_RAW_V1',stack)
        assert store.record['sha256']==q['admission_archive_sha256']=='9a038d886351bb4d8ed63bed34a2e2bd4d9bc1e0106b7219ee5e18cec000f8e5'
        for member in store.names:store.get(member)
        observations=[]
        for role in ('PUBLIC','PUBLICATION'):
            stem='HISTORICAL_TSPACK_STATE18_ACTUAL_MERGE1_'+role+'_V1'
            actual=json.loads(store.get(stem+'.json'));out=store.get(stem+'.stdout.txt')
            assert actual['returncode']==0 and actual['error'] is None and actual['before']['head']==PARENT
            assert actual['before']['tree']==q['whole_tree'] and not store.get(stem+'.stderr.txt')
            stated=q['actual_public_observations'][stem]
            assert len(out)==stated['stdout_bytes'] and SHA(out)==stated['stdout_sha256']
            observations.append(dict(role=role,actual_head=PARENT,stdout_sha256=SHA(out)))
    return dict(admitted_parent=PARENT,inherited_admitted_contexts=1076,actual_original_public_observations=observations,
                scientific_producers_rebound=False,periods_replayed=False)


def custody():
    with ExitStack() as stack:
        store=Archive(data_source(),'HISTORICAL_TABULAR_IMPLICIT_STATE19_ORIGINAL_PORTABLE_CI_RAW_V1',stack)
        assert store.record['sha256']=='6066d57960940623a8cecabb1cfde42291189ca4ce8702f0f50ab9b912c595b0'
        for member in store.names:store.get(member)
        stem='HISTORICAL_TABULAR_IMPLICIT_STATE19_FIRST_PORTABLE'
        q=json.loads(store.get(stem+'_CUSTODY_V1.json'));assert q['actual_producer']==PRODUCER and q['run']==46407732744
        assert len(q['logs'])==len(q['artifacts'])==2
        run=json.loads(store.get(stem+'_RUN_ORIGINAL_API_V1.json'))
        assert run['head_sha']==PRODUCER and run['conclusion']=='success'
        for job in q['logs']:
            raw=store.get(job['log']);assert len(raw)==job['bytes'] and SHA(raw)==job['sha256'] and job['actual_producer']==PRODUCER
        return dict(original_successful_run=q['run'],actual_scientific_producer=PRODUCER,original_successful_logs=2,
                    raw_sha256=store.record['sha256'])


def transactions():
    with ExitStack() as stack:
        store=Archive(data_source(),'HISTORICAL_TABULAR_IMPLICIT_STATE19_TRANSACTION_RAW_V1',stack)
        assert store.record['sha256']=='266b864f379b503a18124f2e7ca5d2cfbbecd8f753ee0072b56e6268ee2cf84e'
        primary=Archive(data_source(),'HISTORICAL_TABULAR_IMPLICIT_STATE19_WINDOWS_RAW_V1',stack)
        captured=Archive(data_source(),'HISTORICAL_TSPACK_STATE18_ACTUAL_SOURCE_BYTES_V1',stack)
        assert captured.record['sha256']=='d53b78374ec7daf3182e29e5a72dcd2ab987284e791e66ae491c10bbb4a052fa'
        controller='tests/nomacro_scheduled_subsurface/cde_clock_controls.py'
        original_controller=captured.get(controller)
        controller_blob=captured.names[controller]['git_blob']
        assert git('rev-parse','HEAD:'+controller).decode().strip()==controller_blob
        controller_identity=controller_payload_identity(original_controller,controller_blob,
            git('show','HEAD:'+controller),(R/controller).read_bytes())
        for member in store.names:store.get(member)
        reports=[]
        for opt in ('O0','O2'):
            q=json.loads(store.get(opt+'/RESULT.json'))
            assert q['status']=='ACTUAL_IMPLICIT_TABULAR_CDE_DISCARD_REPLAY_ACCEPT_AND_RECOVERY_PASS'
            assert all(value is True for value in q['transactions'].values()) and q['compiler_executions']==q['full_periods_replayed']==0
            # The Windows producer's raw bytes stay bound to the actual retained
            # Windows snapshot. Current Git and checkout EOL identities are
            # checked separately; source() also enforces actual Git EOL policy.
            assert q['literal_controller_sha256']==controller_identity['original_raw_sha256']
            rows=[json.loads(line) for line in primary.get('observations/implicit-tabular19-full-soil-tables-'+opt+'-v2/trajectory/daily.jsonl').splitlines()]
            bundle='closure19-implicit-table-CDE-O0-v4' if opt=='O0' else 'closure19-implicit-table-CDE-O2-v1'
            meta=json.loads(primary.get('compiled/'+bundle+'/bundle/BUILD.json'))
            epoch=meta['identity']['original_output']['original_output_epoch']
            origin=primary.get('observations/implicit-tabular19-full-soil-tables-'+opt+'-v2/trajectory/accepted-column-1-day-4.zip')
            payloads=[]
            for file,day in [('external/trial-1/accepted-column-1-day-5.zip',5),('external/trial-2/accepted-column-1-day-5.zip',5),
                             ('external/accepted-column-1-day-5.zip',5),('recovered/trial-1/accepted-column-1-day-6.zip',6)]:
                with zipfile.ZipFile(io.BytesIO(store.get(opt+'/actual/'+file))) as z:
                    receipt=json.loads(z.read('checkpoint.json'));row=receipt['receipt']
                    if file=='external/accepted-column-1-day-5.zip':
                        assert row['coupling']==dict(id='original-output',revision=1,origin_revision=0,
                            origin_sha256=SHA(origin),origin_day=4,window_day1900=[epoch+4,epoch+5],forcing='original-project')
                        assert set(row)==set(rows[day-1])|{'coupling'}
                    else:assert set(row)==set(rows[day-1])
                    assert row['revision']==1 and rows[day-1]['revision']==day
                    assert all(row[k]==rows[day-1][k] for k in rows[day-1] if k!='revision')
                    for name,digest in receipt['files'].items():assert SHA(z.read(name))==digest
                    payloads.append({name:z.read(name) for name in ('macro.bin','result.end')})
            assert payloads[0]==payloads[1]==payloads[2]
            assert all(value['macro.bin'][:8]==b'S5TIC001' for value in payloads)
            reports.append(dict(optimization=opt,discard_and_replay_complete_native_exact=True,published_accept_complete_native_exact=True,
                                recovered_following_day_exact_to_original_full_ledger=True,actual_binary_producer=q['actual_binary_producer']))
        return dict(actual_active_CDE_transaction_contexts=2,reports=reports,
                    original_and_current_controller_identity=controller_identity,
                    compiler_executions=0,full_periods_replayed=0)


def controller_payload_identity(original,declared_blob,current_git,current_working):
    """Keep actual original bytes distinct from declared Git text conversions."""
    blob=lambda raw:hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    assert blob(current_git)==declared_blob
    assert original in (current_git,current_git.replace(b'\n',b'\r\n'))
    assert current_working in (current_git,current_git.replace(b'\n',b'\r\n'))
    return dict(original_raw_sha256=SHA(original),current_git_blob=declared_blob,
                current_Git_bytes_sha256=SHA(current_git),current_working_sha256=SHA(current_working),
                original_raw_bytes_normalized_or_relabelled=False)


def guard_previous_source():
    source();parent_admission();custody();return True


def publication_dependencies_unchanged():return guard_previous_source()


def strip_current_evidence(text):
    from historical_tspack_verify import strip_current_evidence as previous_strip
    return previous_strip(text)


def verify():
    current=source();parent=parent_admission();logs=custody();revision=current['actual_head']
    local=science(revision,'Windows');portable=science(revision,'Ubuntu');active=transactions()
    assert local['primary_days']==portable['primary_days']==4384
    assert local['exact_cold_windows']==portable['exact_cold_windows']==16
    return dict(status='BOUNDED_ORIGINAL_IMPLICIT_TABULAR_SOURCE_RAW_NATIVE_TRANSACTION_AND_INHERITED_ADMISSION_PASS',
                actual_current_source=current,inherited_real_canonical=parent,actual_original_CI_custody=logs,
                Windows=local,Ubuntu=portable,active_transactions=active,new_contexts=8,new_primary_days=8768,new_exact_cold_windows=32,
                new_policy='original-implicit-tabular-constant-regions-existing-state-v1',
                qualified_selector_surface='original actual SWKMEAN2 SWBOTB6 SWDRA1 monthly water/CDE table projects',
                old_BUILD_identity_rebound=False,physical_parameters_or_tolerances_changed=False,
                B1_snapshot_admission_claimed=False,canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',
                functional_completion='PARTIAL',whole_scientific_equivalence='NOT_QUALIFIED',
                global_family_and_gap_counts='UNKNOWN',RC3_changed=False,compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(verify(),indent=2))
