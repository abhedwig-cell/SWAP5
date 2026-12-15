"""Compile the existing real two-cell inner-coupled native driver; cold/refusals."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

R = Path(__file__).resolve().parents[2]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build', type=Path, required=True)
    a = p.parse_args()
    out = a.build.resolve()
    subprocess.run([sys.executable, '-B', str(R / 'integration/architecture-modularity01/run_linked_probe.py'),
        '--build', str(out), '--driver', 'tests/macro_core/priority04_core_case.f90', '--name', 'native_cold',
        '--args', 'cold-write', 'native-origin.bin', 'native-direct.bin'], cwd=R, check=True)
    added = json.loads((out / 'ADDITIONAL_native_cold.json').read_text())
    assert added['link']['returncode'] == 0 and added['run']['returncode'] == 0
    exe = out / ('native_cold.exe' if os.name == 'nt' else 'native_cold')
    origin = out / 'native-origin.bin'
    before = hashlib.sha256(origin.read_bytes()).hexdigest()
    events = []
    for mode in ('cold-read', 'cold-wrong-parameter', 'cold-wrong-template', 'cold-wrong-forcing',
                 'cold-unsupported', 'cold-existing-owner', 'cold-existing-file'):
        name = 'native-restored.bin' if mode == 'cold-read' else 'refused-' + mode + '.bin'
        start = time.monotonic()
        q = subprocess.run([str(exe), mode, str(origin), str(out / name)], cwd=out, capture_output=True,
                           timeout=20, env={**os.environ, 'OMP_NUM_THREADS': '1'})
        events.append({'mode': mode, 'returncode': q.returncode, 'seconds': time.monotonic() - start,
            'stdout': q.stdout.decode(errors='replace'), 'stderr': q.stderr.decode(errors='replace')})
        assert q.returncode == 0, events[-1]
    assert (out / 'native-direct.bin').read_bytes() == (out / 'native-restored.bin').read_bytes()
    assert hashlib.sha256(origin.read_bytes()).hexdigest() == before
    result = {'status': 'PASS', 'source_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip(),
        'events': events, 'complete_direct_vs_fresh_cold_native_byte_exact': True,
        'origin_preserved_through_actual_refusals': True, 'runtime_grid_nodes': 2, 'legacy_bridge_grid_nodes': 4,
        'endpoint_sha256': hashlib.sha256((out / 'native-direct.bin').read_bytes()).hexdigest(),
        'native_schema': 'Original standard native2; no Andelst native4 or field-equivalence claim'}
    (out / 'NATIVE_CHECKS.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print('ARCH_MOD01_REAL_NATIVE_COLD_AND_SIX_REFUSALS=PASS')


if __name__ == '__main__':
    main()
