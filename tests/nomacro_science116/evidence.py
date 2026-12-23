"""Read retained actual coupled proofs without executing old owners or models."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import RetainedArchive,H,git,blobs
from tests.nomacro_science116.fresh_native import inspect
from tests.nomacro_science116.retained import previous115

def selected(pins):
    prior=previous115(pins);local=RetainedArchive(pins['local_actual_coupled_recovery116'])
    for n in local.manifest['files']:local.read(n)
    oldlocal=local.manifest['independent_read'];assert oldlocal['status']=='INDEPENDENT_REAL_WARM_CDE_ABORT_RECOVERY_ENERGY_NATIVE_AND_ORIGINAL112_BYTE_PRESERVATION_PASS'
    native=RetainedArchive(pins['native_actual_coupled_recovery116'])
    for n in native.manifest['files']:native.read(n)
    original=native.manifest['independent_native_read'];custody=original['original_custody']
    head=custody['actual_source'];assert head=='03e2cd4777d12279ac2a3f98f5a6242e0541ca8c' and custody['run']==49222030163
    app=git('ls-tree','-r','--name-only',head,'app/coupled_recovery116').decode().splitlines()
    before=blobs(head,app);now=blobs('HEAD',app);assert before==now
    hosts={}
    for row in custody['original_HTTPs']:
        name='original-http/'+str(custody['run'])+'/'+str(row['artifact'])+'.zip'
        b=native.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256']
        z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None
        host='Windows' if 'windows' in row['name'] else 'Ubuntu'
        fresh=inspect(z.read,head,host);assert fresh==original['hosts'][host];hosts[host]=fresh
    assert set(hosts)=={'Windows','Ubuntu'}
    return dict(status='CURRENT116_ACTUAL_LOCAL_AND_DUAL_HOST_COUPLED_ABORT_NATIVE_RECOVERY_AND_BOUNDED_ENERGY_BYTES_READ',
       previous115=prior,local_original_independent_read=oldlocal,hosts=hosts,
       actual_native_source=head,current_controller_literal_to_native_source=True,
       actual_local_raw_logical_members_read=len(local.manifest['files']),actual_native_raw_logical_members_read=len(native.manifest['files']),
       affected_profiles=6,actual_thermal_refusals=12,actual_omitted_native_restore_controls=6,
       actual_accepted_suffix_days=12,original_day1_or_full_period_replayed=False,
       local_plus_native_thermal_prefixes=2778,unchanged_completed_export_event_evidence_reused=True,
       same_legacy_worker_private_heap_restored=False,whole_coupled_private_heap_rollback_qualified=False,
       whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
       compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
