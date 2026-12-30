"""Replay a retained native refusal with terminal-only, unadmitted diagnostics."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def refusal_clock(path):
    text = path.read_text(errors='replace')
    matches = re.findall(r'OPERATIONAL_B2_BOUNDARY_REFUSAL\s+([^\s]+)', text)
    return matches[-1] if matches else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('build', type=Path)
    parser.add_argument('failed_case', type=Path)
    parser.add_argument('new_output', type=Path)
    parser.add_argument('--host-timeout-seconds', type=int, default=600)
    args = parser.parse_args()
    assert args.host_timeout_seconds > 0
    build = json.loads((args.build / 'BUILD_OPERATIONAL.json').read_text())
    prior = json.loads((args.failed_case / 'run_receipt.json').read_text())
    assert build['status'] == 'BUILT' and prior['status'] == 'GENUINE_NATIVE_FAILURE'
    exe = Path(build['executable'])
    assert sha(exe) == build['executable_sha256'] == prior['executable_sha256']
    manifest = json.loads((args.failed_case / 'input_manifest.json').read_text())
    master = json.loads((args.failed_case / 'MASTER_CASE_MANIFEST.json').read_text())
    names = dict(manifest['input_sha256'])
    names.update({'operational_b2_' + n: master['files'][n] for n in ('case.in', 'phase.in', 'forcing.in')})
    for name, digest in names.items():
        assert Path(name).name == name and sha(args.failed_case / name) == digest
    args.new_output.mkdir(parents=True, exist_ok=False)
    for name in (*names, 'input_manifest.json', 'MASTER_CASE_MANIFEST.json'):
        shutil.copyfile(args.failed_case / name, args.new_output / name)
    report = dict(status='STARTING', scope='TERMINAL_UNADMITTED_TRACE_NOT_PRODUCTION',
                  script_sha256=sha(Path(__file__)), original_case=str(args.failed_case),
                  executable_sha256=sha(exe), prior_receipt_sha256=sha(args.failed_case / 'run_receipt.json'),
                  input_sha256=names, expected_refusal_clock=refusal_clock(args.failed_case / 'stdout.txt'))
    report['host_timeout_seconds'] = args.host_timeout_seconds
    def save():
        target = args.new_output / 'TRACE_RECEIPT.json'
        partial = target.with_suffix('.partial')
        partial.write_text(json.dumps(report, indent=2) + '\n')
        partial.replace(target)
    env = dict(os.environ, OMP_NUM_THREADS='1', SWAP_OPERATIONAL_B2='1',
               SWAP_OPERATIONAL_TRACE='0', SWAP_OPERATIONAL_FAILURE_TRACE='1')
    env['PATH'] = 'C:/msys64/ucrt64/bin' + os.pathsep + env['PATH']
    started = time.monotonic()
    with (args.new_output / 'stdout.txt').open('wb') as stdout, (args.new_output / 'stderr.txt').open('wb') as stderr:
        process = subprocess.Popen([str(exe)], cwd=args.new_output, env=env, stdout=stdout, stderr=stderr)
        report.update(status='RUNNING', pid=process.pid)
        save()
        try:
            process.wait(timeout=args.host_timeout_seconds)
            timed_out = False
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            timed_out = True
    report.update(returncode=process.returncode, seconds=time.monotonic() - started, timed_out=timed_out,
                  inputs_unchanged=all(sha(args.new_output / n) == digest for n, digest in names.items()),
                  observed_refusal_clock=refusal_clock(args.new_output / 'stdout.txt'))
    report['accepted_prefix_byte_parity'] = {name: sha(args.new_output / name) == sha(args.failed_case / name)
        for name in ('operational_b2_boundary.csv', 'operational_b2_daily.csv')}
    identical = (not timed_out and report['inputs_unchanged'] and
                 process.returncode == prior['returncode'] and
                 report['observed_refusal_clock'] == report['expected_refusal_clock'] and
                 all(report['accepted_prefix_byte_parity'].values()))
    report['status'] = 'IDENTICAL_REFUSAL_DIAGNOSTIC_ONLY' if identical else 'REPLAY_DIFFERS_DO_NOT_PROMOTE'
    save()
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
