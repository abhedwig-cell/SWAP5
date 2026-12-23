"""Fresh public hydraulic/drainage/tillage composition using unchanged admitted owners."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools/solute'))
from qualify_practical_release06 import audit, native, physical


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--opt', choices=('O0', 'O2'), required=True)
    a = p.parse_args()
    cache, out = a.cache.resolve(), a.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    case = cache / 'independent-water'
    ref = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R).decode().strip()
    prefix = 'integration/release-consolidation01/examples/independent-water/'
    inventory = {}
    for path in subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', ref, prefix], cwd=R).decode().splitlines():
        body = subprocess.check_output(['git', 'show', ref + ':' + path], cwd=R)
        target = (case / path[len(prefix):]).resolve()
        assert case in target.parents
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
        inventory[path] = hashlib.sha256(body).hexdigest()
    import experimental_project
    project = experimental_project.load(case, original_output=True,
        time_step_policy='configured-dtmax-physical-growth-v2',
        tillage_reference='tillage-saturated-redistribution-reference48-v1',
        water_polish_policy='tillage-strict-water-1e-12-pond-jacobian48-v2')
    from active_tillage43 import describe, table
    from experimental_project import inspect
    selection = inspect(case)
    text = (case / 'swap.swp').read_text(encoding='cp1252')
    assert selection['selectors']['SWDRA'] == 1 and selection['selectors']['SWTILL'] == 1
    assert selection['boundary']['SWBOTB'] != 9
    result = {'source_head': ref, 'status': 'RUNNING', 'events': [], 'input_sha256': inventory,
        'optimization': a.opt, 'native_provider_optimization': 'O2 unchanged immutable original',
        'selection': selection, 'tillage': describe(case), 'events_prescribed': table(text, 'DATE_TILLAGE'),
        'scope': '35-day manufactured software composition, seven existing tillage events; not an authentic field or public typed-donor unification',
        'new_combinations_specific_production_physics': False, 'changed_tolerances': False}

    def save():
        (out / 'COMPOSITION.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')

    def call(label, args):
        cmd = [sys.executable, '-B', str(R / 'tools/solute/run_water.py'), *map(str, args)]
        start = time.monotonic()
        with (out / (label + '.stdout')).open('wb') as stdout, (out / (label + '.stderr')).open('wb') as stderr:
            q = subprocess.run(cmd, cwd=R, stdout=stdout, stderr=stderr, timeout=360,
                env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
        result['events'].append(dict(label=label, argv=cmd, returncode=q.returncode, seconds=time.monotonic() - start))
        save()
        assert q.returncode == 0, (label, q.returncode)
        print(label, 'PASS', flush=True)

    save()
    try:
        bundle = out / 'build'
        base = ['--model', 'HYBRID_NOMACRO_WATER', '--experimental-project', case, '--original-output',
            '--experimental-time-step-policy', 'configured-dtmax-physical-growth-v2',
            '--experimental-tillage-reference', 'tillage-saturated-redistribution-reference48-v1',
            '--experimental-water-polish-policy', 'tillage-strict-water-1e-12-pond-jacobian48-v2',
            '--reference-work', cache / 'provider']
        call('build', base + ['--build-only', '--kernel-opt', a.opt, '--donor-opt', a.opt, '--output', bundle])
        reuse = base + ['--build-bundle', bundle, '--timeout-seconds', 300]
        call('direct', reuse + ['--days', 35, '--checkpoint-at', 35, '--output', out / 'direct'])
        call('prefix', reuse + ['--days', 2, '--checkpoint-at', 2, '--output', out / 'prefix'])
        origin = out / 'prefix/accepted-column-1-day-2.zip'
        origin_hash = hashlib.sha256(origin.read_bytes()).hexdigest()
        call('cold', reuse + ['--days', 35, '--restart', origin, '--restart-day', 2, '--checkpoint-at', 35, '--output', out / 'cold'])
        rows, science = audit(out / 'direct')
        suffix, cold_science = audit(out / 'cold')
        assert len(rows) == 35 and len(suffix) == 33
        assert list(map(physical, rows[2:])) == list(map(physical, suffix))
        assert native(out / 'direct/accepted-column-1-day-35.zip') == native(out / 'cold/accepted-column-1-day-35.zip')
        assert hashlib.sha256(origin.read_bytes()).hexdigest() == origin_hash
        result.update(status='PASS', independent_direct_ledger=science, independent_cold_ledger=cold_science,
                      exact_physical_suffix=True, exact_complete_result_end_and_process_native=True,
                      origin_preserved=True, fresh_generated_compilation=True)
    except Exception as error:
        result.update(status='FAILED_ACTUAL_EVIDENCE_RETAINED', error=repr(error), traceback=traceback.format_exc())
        raise
    finally:
        save()


if __name__ == '__main__':
    main()
