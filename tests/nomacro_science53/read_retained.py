"""Independent read of literal original refusal observations; no model replay."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import math
import struct
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
DATA = 'eb85c6ec985106f71ac93c6e1d7f86564eee303e'
PATH = 'integration/nomacro-science53/RAW/SCIENCE53_ORIGINAL_STATE_AUDIT_RAW_V1.zip'
PIN = '5397fb5156a46d30275b3e930e7bea996232d1ccbeafe9c3e4898f45397cdcda'
H = lambda b: hashlib.sha256(b).hexdigest()


def observe(images):
    n, = struct.unpack_from('<q', images['accepted-origin.bin'])
    assert n == 34
    rows = {}
    for name, body in images.items():
        assert struct.unpack_from('<q', body) == (n,)
        assert len(body) == 8*(8*n+10)
        rows[name] = struct.unpack_from('<'+str(8*n+9)+'d', body, 8)
        assert all(map(math.isfinite, rows[name]))
    a = rows['accepted-origin.bin']
    trial = rows['dirty-trial.bin']
    b = rows['original-refusal.bin']
    c = rows['caller-restored.bin']
    limit = 2*n+2
    assert all(v == -4400 for v in a[:n])
    assert a[2*n:limit] == (999, 0)
    assert a[limit:limit+2] == (.025, .025)
    assert any(v != w for v,w in zip(a[:2*n], trial[:2*n]))
    assert b[:limit] == c[:limit] == a[:limit]
    assert b[limit:] == c[limit:] == trial[limit:]
    assert b[limit:] != a[limit:]
    assert images['root-revalidated.bin'] == images['accepted-origin.bin']
    return dict(physical_origin_restored_exact=True, actual_dirty_root_survives=True,
        explicit_root_revalidation_observed_image_exact=True,
        max_root_vector_change_cm_day=max(abs(v-w) for v,w in zip(b[limit:], a[limit:])),
        root_components=6*n+7)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    raw = subprocess.check_output(['git', 'show', DATA+':'+PATH], cwd=ROOT)
    assert H(raw) == PIN
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        manifest = json.loads(z.read('MANIFEST.json'))
        def read(name):
            pin = manifest['files'][name]
            body = z.read(pin['member'])
            assert len(body) == pin['bytes'] and H(body) == pin['sha256']
            return body
        for name in manifest['files']:
            read(name)
        results = []
        rejected_controls = 0
        for opt, version in [('O0', 'v2'), ('O2', 'v1')]:
            prefix = f'science53-real-newton-root-{opt}-{version}/case/'
            images = {name:read(prefix+name) for name in ['accepted-origin.bin',
                'dirty-trial.bin', 'original-refusal.bin', 'caller-restored.bin',
                'root-revalidated.bin']}
            assert read(prefix+'actual-refusal.txt').split()[0:2] == [b'T', b'2']
            result = observe(images)
            producer = json.loads(read(prefix.removesuffix('case/')+'RESULT.json'))
            assert producer['actual_root_output_max_change'] == result['max_root_vector_change_cm_day']
            # Falsify the claimed physical reset, surviving root and repair in
            # turn. Each mutation must be rejected independently of a producer.
            mutants = []
            corrupted = bytearray(images['caller-restored.bin'])
            corrupted[8] ^= 1
            mutants.append({**images, 'caller-restored.bin':bytes(corrupted)})
            mutants.append({**images, 'original-refusal.bin':images['accepted-origin.bin']})
            mutants.append({**images, 'root-revalidated.bin':images['original-refusal.bin']})
            for mutant in mutants:
                try:
                    observe(mutant)
                except AssertionError:
                    rejected_controls += 1
                else:
                    raise AssertionError('False rollback/repair observation accepted')
            results.append(dict(headcalc_optimization=opt,
                actual_binary_source=producer['actual_binary_source'],
                actual_method_source=producer['actual_method_source'], **result))
        assert rejected_controls == 6
        first = read('science53-real-newton-root-O0-v1/component.stderr')
        assert b'S_CONC' in first
        assert 'science53-real-newton-root-O0-v1/case/actual-refusal.txt' not in manifest['files']
    report = dict(status='INDEPENDENT_RETAINED_REAL_NEWTON_ROOT_RESIDUE_AND_REVALIDATION_READBACK_PASS',
        actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
        data_commit=DATA, archive_sha256=PIN, logical_files=len(manifest['files']),
        contexts=results, falsified_claims_rejected=rejected_controls,
        original_CSV_initialization_failure_preserved_not_scientific_result=True,
        production_rollback_repaired=False, whole_private_rollback_qualified=False,
        actual_B1_heat_defect_established=False, compiler_executions=0,
        model_executions=0, excluded_pair_actual_selections=0,
        historical_scientific_equivalence='NOT_QUALIFIED')
    args.output.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['status'], 'contexts=2, false-claims-rejected=6, replay=0')


if __name__ == '__main__':
    main()
