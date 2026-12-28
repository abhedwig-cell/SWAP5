"""Recover the independent day-one measurement after a failed contact run.

The preceding CI step stays failed. Never change its inputs, artifacts, return
code or qualification record. Use only a complete build from this checkout.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def replay(out, optimization):
    def git(*args):
        return subprocess.check_output(['git', *args], text=True).strip()

    report = json.loads((out / 'RESULT.json').read_bytes())
    head = git('rev-parse', 'HEAD')
    require(report['measurement_commit'] == head, 'different build commit')
    require(report['optimization'] == optimization, 'different optimization')
    require('status' not in report and (out / 'contact-0').is_dir(), 'expected an unfinished contact run')
    require(not (out / 'actual-prefix').exists(), 'preserve the original prefix')
    events = report['events']
    require(events[-1]['label'] == 'link' and all(e['returncode'] == 0 for e in events),
            'expected a successful link before contact')
    sources = report['source_git_blob']
    require('tests/dataqual15/qualify_nonlinear_native_contact.py' in sources and
            len(sources) == report['provider_count'] + 8, 'incomplete native manifest')
    entries = git('ls-tree', '-r', head, '--', *sources).splitlines()
    require({s.split('\t')[1]: s.split('\t')[0].split()[-1] for s in entries} == sources,
            'source identity changed')
    require(not git('diff', '--name-only', 'HEAD', '--', *sources), 'dirty native inputs')
    exe = out / 'build/native.exe'
    require(not exe.is_symlink() and digest(exe.read_bytes()) == report['executable_sha256'],
            'different native executable')
    archive = Path('integration/dataqual15/ANDELST_CONTACT_DIAGNOSTIC.tar.xz')
    require(digest(archive.read_bytes()) == '0e0c5a80e4481e98a4e74632a06cbdc813e8514a76508716c4d131f445b470e4',
            'changed historical input')
    # Day one starts without a checkpoint. Do not copy the failed trajectory.
    inputs = ('input.nml', 'input.swp', 'macro.nml', 'input.bbc', 'input.dra')
    with tarfile.open(archive) as tar:
        data = {n: tar.extractfile('run/' + n).read() for n in inputs}
    for name in inputs:
        require((out / 'contact-0' / name).read_bytes() == data[name], 'changed contact input ' + name)
    binding = digest(data['input.nml'] + data['input.swp'] + data['macro.nml'] +
                     report['executable_sha256'].encode())
    prefix = out / 'independent-prefix'
    prefix.mkdir()
    for name, raw in data.items():
        (prefix / name).write_bytes(raw)
    command = [exe, 'input.nml', '-', '1', 'input.swp', 'macro.nml', binding, '1.0',
               'anchored-cauchy', '0.0001', 'experimental', 'source-surface-demand',
               'perched-jacobian', 'conservative-macro-storage']
    with (prefix / 'stdout').open('wb') as stdout, (prefix / 'stderr').open('wb') as stderr:
        subprocess.run(command, cwd=prefix, stdout=stdout, stderr=stderr, timeout=90,
                       env=dict(os.environ, SWAP5_RESEARCH_CONTACT='0'), check=True)
    require(b'NATIVE_WATER_ACCEPTED day=1 ' in (prefix / 'stdout').read_bytes(), 'day one not accepted')
    result = dict(head=head, optimization=optimization, exe_sha256=report['executable_sha256'],
                  binding=binding, thermal_sha256=digest((prefix / 'actual-thermal.csv').read_bytes()),
                  contact_qualified=False, full_energy_balance_complete=False)
    (prefix / 'measurement.json').write_text(json.dumps(result, indent=2) + '\n')
    print('Independent day-one data collected. Contact remains failed. Thermal analysis follows.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--optimization', choices=('O0', 'O2'), required=True)
    args = parser.parse_args()
    replay(args.output.resolve(), args.optimization)
