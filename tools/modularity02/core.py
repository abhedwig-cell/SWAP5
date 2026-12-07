"""Execute the canonical macro core through the existing measured build route.

No macro integration branch, copied physical formula or mock solver is used.
The legacy global fixture supplies four grid nodes; HeadCalc and providers are real.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests/modularity'))
import run_modular_tests as route


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--opt', type=int, choices=(0, 2), required=True)
    p.add_argument('--case', choices=('standard', 'codec'), default='standard')
    a = p.parse_args()
    route.CASES['qualified_macro_core'] = {
        'driver': 'tests/fpm/test_ppa_wu05_perch20_transaction_continuation.f90',
        'marker': 'PPA_WU05_PERCH20_TRANSACTION_CONTINUATION_GATE=PASS',
        'flags': route.COMMON,
    }
    if a.case == 'codec':
        route.CASES['qualified_macro_core'] = {
            'driver': 'tests/modularity/test_composition_macro_disk.f90',
            'marker': 'MACRO_STANDARD_DISK_ALL_FIELDS_REFUSAL_ISOLATION=PASS',
            'flags': route.COMMON,
        }
    session = route.Session(a.output)
    record = session.execute('qualified_macro_core', a.opt)
    route.write(a.output / 'RESULTS.json', {
        'status': 'PASS', 'record': record, 'events': session.events,
        'limits': 'Existing four-node qualified core only; not full macro integration',
    })
    print(json.dumps({k: record[k] for k in (
        'case', 'optimization', 'total_seconds', 'compiler_requests')}), flush=True)


if __name__ == '__main__':
    main()
