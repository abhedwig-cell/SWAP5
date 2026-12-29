"""Independent original native HTTP byte, energy and execution binding reader."""
import argparse,io,json,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,blobs
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science112.inspect import LogicalPath,same
from tests.nomacro_science111.ledger import audit as prefix_audit
from tests.nomacro_energy26.reference import local_reader,native_state
from app.soil_energy08.protocol import frames
from app.coupled_recovery116.kernel_source import adapter,driver

R=Path(__file__).resolve().parents[2]

def inspect(read,head,host):
    q=json.loads(read('NATIVE116.json'));assert q['actual_source']==head and q['host']==host
    assert q['status']=='NATIVE116_CURRENT_HOST_O0_O2_REAL_WARM_CDE_ABORT_RECOVERY_ENERGY_NATIVE_AND_OMISSION_PASS'
    assert q['actual_real_worker_children']==10 and q['actual_new_kernel_children']==6 and q['accepted_suffix_days']==4
    assert q['unchanged_B1_or_legacy_units_compiled']==q['original_periods_reexecuted']==q['excluded_pair_actual_selections']==0
    pin=json.loads((R/'integration/nomacro-science112/CURRENT_CUSTODY_V1.json').read_bytes())['native112_'+host.lower()]
    assert same(pin,q['original_native_recovery']['retained'])
    archive=Archive(pin);body=archive.read('original-http/'+str(pin['original_artifact_id'])+'.zip')
    assert H(body)==pin['original_HTTP_sha256'];old=zipfile.ZipFile(io.BytesIO(body));assert old.testzip() is None
    material=q['original_native_recovery']['materialized'];providers=q['original_native_recovery']['provider_materialized']
    for rows in [material,providers]:
        for n,r in rows.items():
            b=old.read(r['original_HTTP_member']);assert len(b)==r['bytes'] and H(b)==r['sha256'] and same(r['retained'],pin)
    raw='work/science116-real-coupled-raw-v1';observed=json.loads(read(raw+'/INDEPENDENT_RECOVERY116.json'))
    local,_,_=local_reader();contexts={};dependencies=0
    for opt in ['O0','O2']:
        clean=json.loads(read(raw+f'/CLEAN_{opt}116.json'));retry=json.loads(read(raw+f'/RECOVERY_{opt}116.json'));omitted=json.loads(read(raw+f'/OMITTED_RESTORE_{opt}116.json'))
        assert clean['actual_source']==retry['actual_source']==omitted['actual_source']==head
        initial=old.read(opt+'/public/application/selected/full/accepted-column-1-day-1.zip')
        donor=old.read(opt+'/build/selected/'+('energy26-donor.exe' if host=='Windows' else 'energy26-donor'))
        assert H(initial)==clean['accepted_day1_sha256']==omitted['accepted_origin_sha256']
        assert H(donor)==clean['actual_donor_sha256']==clean['original_binding']['build']['actual_energy_donor_sha256']
        kbase='work/science116-abort-kernel-'+opt+'-v1/';kernel=read(kbase+('day-abort116.exe' if host=='Windows' else 'day-abort116'))
        assert H(kernel)==clean['actual_kernel_sha256']
        record=json.loads(read('work/science116-protocol-raw-v1/PROTOCOL116.json'))['observations'][opt]
        assert record['executable_sha256']==H(kernel)
        for name,render in [('adapter116.f90',adapter),('main116.f90',driver)]:
            b,inverse=render();assert read(kbase+name)==b and same(record['complete_source_inverses'][name],inverse)
        source=blobs(head,sorted(record['unchanged_kernel_source_sha256']))
        for name,sha in record['unchanged_kernel_source_sha256'].items():
            lf=source[name].replace(b'\r\n',b'\n');assert sha in [H(source[name]),H(lf),H(lf.replace(b'\n',b'\r\n'))]
        obase=f'work/science116-rejected-thermal-observer-{opt}-v1/'
        build=json.loads(read(obase+'OBSERVER_BUILD116.json'));assert build['actual_source']==head
        assert build['actual_compiles']==build['actual_links']==1 and build['numerical_units_compiled']==build['legacy_units_compiled']==0
        assert H(read(obase+'rejected-thermal-observer116.exe'))==build['executable_sha256']==retry['observer_build']['executable_sha256']
        inverse=build['complete_inverse'];b=read(obase+'energy26_temperature.f90');assert H(b)==inverse['generated_sha256']
        for change in reversed(inverse['changes']):
            x,y=change['new'].encode(),change['old'].encode();assert b.count(x)==change['count'];b=b.replace(x,y)
        original=old.read(opt+'/build/selected/energy26_temperature.f90').replace(b'\r\n',b'\n')
        assert b==original and H(b)==build['original_bridge_sha256']
        for name,sha in build['dependencies'].items():
            normalized=name.replace('\\','/')
            if '/science116-retained-energy112-cache-v1/' in normalized:key=normalized.split('/science116-retained-energy112-cache-v1/',1)[1];expected=material[key]['sha256']
            else:
                assert '/science102-public-provider-v1/provider/build/' in normalized
                key=normalized.split('/science102-public-provider-v1/provider/build/',1)[1];expected=providers[key]['sha256']
            assert sha==expected;dependencies+=1
        assert retry['abort_receipt']['kernel_before']==retry['abort_receipt']['kernel_after']==clean['before']
        assert retry['recovery_receipt']['kernel_before']==retry['recovery_receipt']['kernel_after']==clean['before']
        assert retry['kernel_pid']==retry['recovery_receipt']['kernel_pid'] and retry['rejected_worker_pid']!=retry['recovery_receipt']['replacement_worker_pid']
        assert same(retry['retry_receipt'],clean['receipt'])
        assert omitted['status']=='ACTUAL_OMITTED_NATIVE_RESTORE_REJECTED_BEFORE_COMMIT_KERNEL_UNCHANGED' and omitted['accepted_suffix_days']==0
        assert omitted['kernel_before']==omitted['kernel_after']==clean['before'] and 'subsequent_step_refused' in omitted
        assert H(read(raw+f'/omitted-{opt}/recovered-1-1/macro-origin.OMITTED116.bin'))==omitted['omission']['sha256']
        final=read(raw+f'/recovery-{opt}/accepted-column-1-day-2.zip')
        assert H(final)==retry['accepted_checkpoint_sha256']
        with zipfile.ZipFile(io.BytesIO(final)) as z,zipfile.ZipFile(io.BytesIO(old.read(opt+'/public/application/selected/full/accepted-column-1-day-2.zip'))) as o:
            for name in ['result.end','macro.bin']:assert z.read(name)==o.read(name)
        for name in ['energy08-trace.txt','energy24-surface.txt','energy24-original-input.txt','energy24-inventory.txt','energy26-export.txt']:
            assert read(raw+f'/clean-{opt}/original/'+name)==read(raw+f'/recovery-{opt}/recovered-1-1/'+name)
        witness=read(raw+f'/recovery-{opt}/original/REJECTED_ROOT_OBSERVER116.txt');fields=witness.decode().split()
        assert fields[:2]==['2','2006'] and float(fields[2])!=0 and float(fields[3])==2*float(fields[2])
        assert H(witness)==retry['actual_thermal_refusal_witness']['sha256']
        assert b'ENERGY08_REFUSAL 2006' in read(raw+f'/recovery-{opt}/original/donor.stdout')
        directory=LogicalPath(read,raw+f'/recovery-{opt}/recovered-1-1')
        energy=prefix_audit(directory,io.BytesIO(initial),io.BytesIO(final));leaf=local(directory,initial_temperature=native_state(io.BytesIO(initial))[1])
        assert same(energy,q['contexts'][opt]['energy']) and same(leaf,q['contexts'][opt]['local'])
        assert same(q['contexts'][opt],observed['contexts'][opt])
        actual=list(frames(directory/'energy08-trace.txt'))
        oldframes=list(frames(LogicalPath(old.read,opt+'/public/application/selected/full/original/energy08-trace.txt')))
        assert actual==[f for f in oldframes if actual[0][0]<=f[0]<=actual[-1][0]]
        contexts[opt]=dict(energy=energy,local=leaf,actual_thermal_frames=len(actual),actual_thermal_refusal=2006,
                           original_native_bytes_exact=True,same_kernel_abort_and_new_native_worker=True,actual_omitted_restore_rejected=True)
    return dict(status='INDEPENDENT_ORIGINAL_NATIVE116_SOURCE_OBJECTS_ENERGY_NATIVE_ABORT_RECOVERY_AND_OMISSION_PASS',
                actual_native_source=head,host=host,contexts=contexts,actual_reused_files_bound=len(material)+len(providers),
                actual_prelink_dependencies_bound=dependencies,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)

def run(http,output):
    assert not git('status','--porcelain') and not output.exists()
    custody=json.loads((http/'ORIGINAL_HTTP_CUSTODY116.json').read_bytes());assert custody['actual_conclusion']=='success'
    q=dict(status='BEFORE_INDEPENDENT_ORIGINAL_NATIVE116_READ',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_custody=custody,hosts={})
    for row in custody['original_HTTPs']:
        body=(http/(str(row['artifact'])+'.zip')).read_bytes();assert len(body)==row['bytes'] and H(body)==row['sha256']
        z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
        for n,r in json.loads((http/(str(row['artifact'])+'-MEMBERS.json')).read_bytes()).items():b=z.read(n);assert len(b)==r['bytes'] and H(b)==r['sha256']
        host='Windows' if 'windows' in row['name'] else 'Ubuntu';assert host not in q['hosts']
        q['hosts'][host]=inspect(z.read,custody['actual_source'],host);print('Read original native116 '+host,flush=True)
    assert set(q['hosts'])=={'Windows','Ubuntu'}
    q.update(status='INDEPENDENT_ORIGINAL_NATIVE116_FOUR_PROFILES_REAL_COUPLED_ENERGY_ABORT_RECOVERY_NATIVE_AND_OMISSION_PASS',model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False)
    output.write_text(json.dumps(q,indent=2)+'\n');print(q['status']);return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--http-directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.http_directory,a.output)
