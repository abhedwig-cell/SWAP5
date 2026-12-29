"""Independent actual-byte energy, native and failed-trial custody reader."""
import argparse,io,json,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_energy26.reference import local_reader,native_state
from tests.nomacro_science111.ledger import audit as prefix_audit
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science112.inspect import LogicalPath
from app.soil_energy08.protocol import frames

R=Path(__file__).resolve().parents[2]

def inspect(work,raw,*,original_read=None,original_pin=None):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    cache=work/'science116-retained-energy112-cache-v1'
    pin=json.loads((R/'integration/nomacro-science112/CURRENT_CUSTODY_V1.json').read_bytes())['local112']
    if original_read is None:original_read=Archive(pin).read
    else:pin=original_pin
    local,source,inverse=local_reader()
    q=dict(status='BEFORE_INDEPENDENT_REAL_COUPLED_RECOVERY_READ',actual_reader_source=actor,
           original_retained=pin,contexts={},model_executions=0,compiler_executions=0,
           whole_SWAP_energy_qualified=False,same_legacy_worker_private_heap_restored=False,
           historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,root_task_active=True)
    for opt in ['O0','O2']:
        clean=json.loads((raw/f'CLEAN_{opt}116.json').read_bytes());retry=json.loads((raw/f'RECOVERY_{opt}116.json').read_bytes())
        assert retry['status']=='REAL_WARM_CDE_THERMAL_REFUSAL_SAME_KERNEL_ABORT_NATIVE_WORKER_REPLACEMENT_AND_DIRECT_RETRY_PASS'
        initial=cache/opt/'accepted-day1.zip';final=Path(retry['accepted_checkpoint'])
        assert H(final.read_bytes())==retry['accepted_checkpoint_sha256']
        with zipfile.ZipFile(io.BytesIO(original_read(f'local/{opt}/public/application/selected/full/accepted-column-1-day-2.zip'))) as old,zipfile.ZipFile(final) as current:
            native={}
            for name in ['result.end','macro.bin']:
                a=current.read(name);assert a==old.read(name);native[name]=dict(bytes=len(a),sha256=H(a),equal_original112=True)
        clean_dir=raw/f'clean-{opt}/original';retry_dir=raw/f'recovery-{opt}/recovered-1-1';failed=raw/f'recovery-{opt}/original'
        physical={}
        for name in ['energy08-trace.txt','energy24-surface.txt','energy24-original-input.txt','energy24-inventory.txt','energy26-export.txt']:
            a=(clean_dir/name).read_bytes();assert (retry_dir/name).read_bytes()==a
            physical[name]=H(a)
        witness=(failed/'REJECTED_ROOT_OBSERVER116.txt').read_bytes();v=witness.decode().split()
        assert v[:2]==['2','2006'] and float(v[2])!=0 and float(v[3])==2*float(v[2])
        assert H(witness)==retry['actual_thermal_refusal_witness']['sha256']
        assert 'ENERGY08_REFUSAL 2006' in (failed/'donor.stdout').read_text()
        assert not (raw/f'recovery-{opt}/accepted-column-1-day-3.zip').exists()
        assert retry['abort_receipt']['kernel_before']==retry['abort_receipt']['kernel_after']==clean['before']
        assert retry['recovery_receipt']['kernel_before']==retry['recovery_receipt']['kernel_after']==clean['before']
        assert retry['retry_receipt']==clean['receipt'] and retry['kernel_pid']==retry['recovery_receipt']['kernel_pid']
        assert retry['rejected_worker_pid']!=retry['recovery_receipt']['replacement_worker_pid']
        omitted=json.loads((raw/f'OMITTED_RESTORE_{opt}116.json').read_bytes())
        assert omitted['status']=='ACTUAL_OMITTED_NATIVE_RESTORE_REJECTED_BEFORE_COMMIT_KERNEL_UNCHANGED'
        assert omitted['kernel_before']==omitted['kernel_after']==clean['before']
        assert omitted['accepted_suffix_days']==0 and omitted['accepted_origin_sha256']==H(initial.read_bytes())
        assert H(Path(omitted['omission']['held']).read_bytes())==omitted['omission']['sha256']
        assert not Path(omitted['omission']['original']).exists()
        assert 'subsequent_step_refused' in omitted
        energy=prefix_audit(retry_dir,initial,final)
        leaf=local(retry_dir,initial_temperature=native_state(initial)[1])
        assert energy==prefix_audit(clean_dir,initial,Path(clean['accepted_checkpoint']))
        original_frames=list(frames(LogicalPath(original_read,f'local/{opt}/public/application/selected/full/original/energy08-trace.txt')))
        actual=list(frames(retry_dir/'energy08-trace.txt'))
        assert actual and actual==[f for f in original_frames if actual[0][0]<=f[0]<=actual[-1][0]]
        q['contexts'][opt]=dict(native=native,physical_trace_sha256=physical,energy=energy,local=leaf,
                               thermal_refusal=2006,same_kernel=True,fresh_worker=True,unchanged_original112_thermal_frames=len(actual),
                               omitted_native_restore_refused_before_commit=True)
    q.update(status='INDEPENDENT_REAL_WARM_CDE_ABORT_RECOVERY_ENERGY_NATIVE_AND_ORIGINAL112_BYTE_PRESERVATION_PASS')
    (raw/'INDEPENDENT_RECOVERY116.json').write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps(dict(status=q['status'],profiles=list(q['contexts']),model_executions=0)))
    return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);a=p.parse_args();inspect(a.work,a.raw)
