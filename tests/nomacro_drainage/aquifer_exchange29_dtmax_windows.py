"""One selected new-policy Windows context; reuse original readers and day5 prefix."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'tests/nomacro_drainage'), str(R / 'app/hybrid_water')]
from aquifer_exchange29_ledger import audit
from ria12_aquifer_dtmax_trial import POLICY
SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def main():
    p = argparse.ArgumentParser()
    for name in ['input', 'reference-work', 'build-root', 'oracle', 'aquifer-oracle', 'output']:
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--optimization', choices=['O0', 'O2'], required=True)
    a = p.parse_args(); a.output.mkdir()
    git = lambda *v: subprocess.check_output(['git', *v], cwd=R)
    head = git('rev-parse', 'HEAD').decode().strip()
    assert not git('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    q = dict(status='RUNNING_GENUINE_NEW_DTMAX_WINDOWS_CONTEXT', actual_source=head,
             actual_controller_sha256=SHA(Path(__file__).read_bytes()), optimization=a.optimization,
             original_input_directory=str(a.input), explicit_water_policy=POLICY,
             original_readers_reused_without_recompilation=True, original_prefix_repeated_days=0,
             canonical_admission=False)
    save = lambda: (a.output / 'RESULT.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
    save(); started = time.perf_counter()
    def run(name, args, label, timeout):
        command = [sys.executable, '-B', str(R / 'tests/nomacro_drainage' / name), *map(str, args)]
        with (a.output / (label + '.stdout')).open('xb') as stdout, (a.output / (label + '.stderr')).open('xb') as stderr:
            child = subprocess.run(command, cwd=R, stdout=stdout, stderr=stderr, timeout=timeout)
        child.check_returncode()
    try:
        first = a.output / 'first5'; native = a.output / 'native'; public = a.output / 'public'; full = a.output / 'full'
        run('aquifer_exchange29_runtime.py', ['--input', a.input, '--reference-work', a.reference_work,
            '--build-root', a.build_root, '--optimization', a.optimization, '--days', 5,
            '--water-polish-policy', POLICY, '--output', first], 'first5', 600)
        q['short_independent'] = audit(first); save()
        run('aquifer_exchange29_native.py', ['--profile', first, '--reference-work', a.reference_work,
            '--oracle', a.oracle, '--aquifer-oracle', a.aquifer_oracle, '--checkpoint-day', 2, '--output', native], 'native', 300)
        run('aquifer_exchange29_transactions.py', ['--profile', first, '--reference-work', a.reference_work,
            '--origin-day', 2, '--output', public], 'public', 300)
        run('aquifer_exchange29_continue.py', ['--profile', first, '--reference-work', a.reference_work,
            '--output', full], 'full', 1500)
        q['full_independent'] = audit(first, full)
        q['native'] = json.loads((native / 'RESULT.json').read_bytes())
        q['public'] = json.loads((public / 'RESULT.json').read_bytes())
        assert q['native']['actual_native_own_positives'] == 2 and q['native']['actual_compiled_native_refusals'] == 65
        assert len(q['public']['complete_public_native_endpoints']) == 4
        q.update(status='GENUINE_NEW_DTMAX_WINDOWS_ORIGINAL1096_FROM5_SEVEN_COLD_NATIVE_PUBLIC_COMPLETE_LEDGERS_PASS',
                 primary_days=1096, exact_cold_windows=7, actual_native_own_positives=2,
                 actual_compiled_native_refusals=65, actual_public_native_endpoints=4)
    except Exception as error:
        q.update(status='FAILED_OR_CENSORED_GENUINE_NEW_DTMAX_WINDOWS_CONTEXT_NOT_QUALIFIED', error=repr(error)); raise
    finally:
        q['seconds'] = time.perf_counter() - started; save()
    assert head == git('rev-parse', 'HEAD').decode().strip()
    assert not git('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    print(q['status'], a.optimization, a.input.name, flush=True)


if __name__ == '__main__': main()
