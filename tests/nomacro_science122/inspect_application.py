"""Independent original-native bytes and complete unchanged warm energy read."""
import argparse
import io
import json
from pathlib import Path
import zipfile
from app.soil_energy08.protocol import frames
from tests.nomacro_energy26.reference import local_reader, native_state
from tests.nomacro_science111.ledger import audit as prefix_audit
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science112.inspect import LogicalPath
from tests.nomacro_science71.git_bytes import git, H


def inspect(work, raw, output=None, original_read=None):
    assert not git('status', '--porcelain')
    cache = work / 'science121-retained-energy112-cache-v1'
    material = json.loads((cache / 'MATERIALIZATION116.json').read_bytes())
    read = original_read or Archive(material['retained']).read
    local, _, _ = local_reader()
    q = dict(actual_reader_source=git('rev-parse', 'HEAD').decode().strip(), contexts={},
             model_executions=0, compiler_executions=0, whole_SWAP_energy_qualified=False,
             all_legacy_private_heap_qualified=False, historical_scientific_equivalence='NOT_QUALIFIED',
             excluded_pair_actual_selections=0, root_task_active=True)
    for opt in ['O0', 'O2']:
        original = list(frames(LogicalPath(read, f'local/{opt}/public/application/selected/full/original/energy08-trace.txt')))
        teacher = read(f'local/{opt}/public/application/selected/full/accepted-column-1-day-2.zip')
        for mode in ['preparation', 'publication']:
            base = raw / (mode + '-' + opt)
            producer = json.loads((base / 'APPLICATION122.json').read_bytes())
            assert producer['status'] == 'ACTUAL_ORIGINAL_NATIVE_PREPARATION_ABORT_OR_PUBLICATION_RETRY_PASS'
            checkpoint = base / 'application/accepted-column-1-day-2.zip'
            assert H(checkpoint.read_bytes()) == producer['accepted_checkpoint_sha256']
            with zipfile.ZipFile(checkpoint) as a, zipfile.ZipFile(io.BytesIO(teacher)) as b:
                for name in ['result.end', 'macro.bin']:
                    assert a.read(name) == b.read(name)
                manifest = json.loads(a.read('checkpoint.json'))
            assert manifest['receipt'] == producer['accepted_receipt']
            assert manifest['binding'] == producer['actual_control_binding']
            assert producer['after']['revision'] == producer['before']['revision'] + 1
            names = ['recovered-1-1', 'original'] if mode == 'preparation' else ['original']
            contexts = {}
            for name in names:
                directory = base / 'application' / name
                actual = list(frames(directory / 'energy08-trace.txt'))
                assert actual and actual == [v for v in original if actual[0][0] <= v[0] <= actual[-1][0]]
                initial = cache / opt / 'accepted-day1.zip'
                energy = prefix_audit(directory, initial, checkpoint)
                leaf = local(directory, initial_temperature=native_state(initial)[1])
                assert energy['prefix111']['thermal_prefixes'] == len(actual)
                assert energy['prefix111']['fixed_prefix_and_local_gate_J_cm2'] == '1e-9'
                contexts[name] = dict(thermal_prefixes=len(actual), unchanged_original_frames=True,
                    accepted_native_role='TENTATIVE_PHYSICS_NATIVE_ENVELOPE_REFUSED' if mode == 'preparation' and name == 'original' else 'ACCEPTED_NATIVE_EQUAL_ORIGINAL',
                    energy=energy, local=leaf)
            if mode == 'preparation':
                r = producer['preparation_abort']
                assert r['kernel_before'] == r['kernel_after'] == producer['before']
                assert r['worker_trial_aborted'] and not r['committed']
                assert producer['preparation_failure']['before_kernel_submission']
                assert producer['recovery']['kernel_before'] == producer['recovery']['kernel_after'] == producer['before']
                old = (base / 'application/original/BEFORE_NATIVE_CLOCK_FAULT122.bin').read_bytes()
                bad = (base / 'application/original/macro.bin').read_bytes()
                assert old != bad and old[:12] == bad[:12] and old[20:] == bad[20:]
            else:
                assert producer['accepted_before_durable_publication'] == producer['after']
                assert producer['pending_receipt'] == producer['accepted_receipt']
                assert producer['publication_retry']['accepted_pair_sha256'] == producer['pending_pair_sha256']
                assert producer['publication_retry']['model_reexecuted'] is False
            q['contexts'][mode + '-' + opt] = dict(actual_producer_source=producer['actual_source'],
                complete_native_equal_original=True, physical_contexts=contexts)
    q.update(status='INDEPENDENT_ORIGINAL_NATIVE_PREPARATION_ABORT_PUBLICATION_RETRY_AND_FULL_DECLARED_PREFIX_ENERGY_PASS',
        accepted_changed_suffix_days=4, tentative_native_refused_days=2,
        actual_original_thermal_prefixes=sum(v['thermal_prefixes'] for c in q['contexts'].values() for v in c['physical_contexts'].values()))
    if output is not None:
        output.write_text(json.dumps(q, indent=2) + '\n')
        print(json.dumps({k: v for k, v in q.items() if k != 'contexts'}))
    return q


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['work', 'raw', 'output']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    inspect(a.work, a.raw, a.output)
