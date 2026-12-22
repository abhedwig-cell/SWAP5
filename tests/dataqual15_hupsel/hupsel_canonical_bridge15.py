"""Run exact historical Hupsel authorities and test the current native seam."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from contextlib import contextmanager

from film_runtime import inputs as materialize_inputs
from production_diagnostic_native import app_refusals

ROOT = Path(__file__).resolve().parents[2]
CANONICAL = '2478f7a770519604740b775ba6b7552ca31294d7'
HISTORY = {
    'logical': ('c5614ec899f4be76a129ecbd565aeb319f024130',
                '957c528471467300714b30e2fbbe1a92330c42f4'),
    'writer': ('81e12363af9d72991126b10cca60fc0f838d9e0d',
               '26df5c96c6a42358743acaca5cac8a765b0311cb'),
}
JOINT = 'src/adapter/mod_crop_soil_n_joint_restart_file.f90'
CODEC = 'src/adapter/mod_wofost_crop_native_codec.f90'
PRODUCTION = {
    JOINT, CODEC,
    'src/runtime/mod_fmr_parallel_pool_publication.f90',
    'src/runtime/mod_fmr_parallel_root_uptake_pool.f90',
    'src/runtime/mod_fmr_parallel_worker_pool.f90',
}
BUILD_PATHS = ('/src/', '/app/', '/tests/dataqual15_hupsel/', '/tools/', '/reference/',
               '/integration/audits/evidence/SWAP431_B111_AUTHORITY.tar.gz.b64',
               '/integration/audits/evidence/SWAP431_TTUTIL_AUTHORITY.zip.b64', '/.gitattributes')
HISTORY_STATUS = {
    'logical': 'ORIGINAL_LOGICAL_REFUSALS_AND_RETAINED_WINDOWS_POSIX_EVIDENCE_PASS',
    'writer': 'EXACT_CURRENT_PHASE_DEPLOYED_WRITERS_AND_COMPLETE_PRIOR_ADMISSION_PASS',
}
OUTPUTS = ('checkpoint.bin', 'budget.csv', 'crop.csv')
ENV = {**os.environ, 'OMP_NUM_THREADS': '1', 'PYTHONDONTWRITEBYTECODE': '1'}
ENV.pop('SWAP5_DIAG_PREDECESSOR', None)


def git(*args, cwd=ROOT, data=None):
    return subprocess.check_output(['git', *args], cwd=cwd, input=data).decode().strip()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def save(path, result):
    path.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')


@contextmanager
def view(path, commit, *, sparse=()):
    assert path.is_absolute() and not path.exists()
    git('worktree', 'add', '--detach', '--no-checkout', path, commit)
    try:
        # Keep the retained authorities intact. Sparse selection applies only
        # to the canonical native-build reference, which has large unrelated
        # repository archives.
        if sparse:
            git('sparse-checkout', 'set', '--no-cone', '--stdin',
                cwd=path, data=('\n'.join(sparse) + '\n').encode())
        else:
            git('sparse-checkout', 'disable', cwd=path)
        git('read-tree', '--reset', '-u', 'HEAD', cwd=path)
        assert git('rev-parse', 'HEAD', cwd=path) == commit
        assert not git('status', '--porcelain', cwd=path)
        yield path
    finally:
        git('worktree', 'remove', path)


def call(cwd, out, label, *args, timeout=600):
    command = [str(x) for x in args]
    with (out / (label + '.stdout')).open('wb') as stdout, (
            out / (label + '.stderr')).open('wb') as stderr:
        result = subprocess.run(command, cwd=cwd, env=ENV, stdout=stdout, stderr=stderr,
                                timeout=timeout)
    if result.returncode:
        print((out / (label + '.stderr')).read_text(errors='replace')[-6000:], file=sys.stderr)
        raise RuntimeError(f'{label} failed ({result.returncode})')


def historical(out):
    evidence = {}
    for role, (commit, tree) in HISTORY.items():
        assert git('rev-parse', commit + '^{tree}') == tree
        git('merge-base', '--is-ancestor', commit, CANONICAL)
        with view(out / ('source-' + role), commit) as source:
            if role == 'logical':
                for script in ('test_production_crop_logical.py', 'production_crop_logical_evidence.py'):
                    call(source, out, script[:-3], sys.executable, '-B',
                         source / 'tests/dataqual15_hupsel' / script)
                result = 'ORIGINAL_LOGICAL_REFUSALS_AND_RETAINED_WINDOWS_POSIX_EVIDENCE_PASS'
            else:
                result_dir = out / 'writer-admission'
                call(source, out, 'original-writer-admission', sys.executable, '-B',
                     source / 'tests/dataqual15/verify_current_native_admission.py',
                     '--output', result_dir, timeout=1200)
                admission = read(result_dir / 'RESULT.json')
                assert admission['status'] == 'EXACT_CURRENT_PHASE_DEPLOYED_WRITERS_AND_COMPLETE_PRIOR_ADMISSION_PASS'
                assert admission['head'] == commit
                result = admission['status']
            assert not git('status', '--porcelain', cwd=source)
            assert result == HISTORY_STATUS[role]
            evidence[role] = dict(commit=commit, tree=tree, result=result)
    save(out / 'HISTORY.json', dict(status='EXACT_HISTORICAL_HUPSEL_AUTHORITIES_PASS',
                                    evidence=evidence))


def run_native(exe, inputs, out, label, day, origin=None):
    case = out / label
    case.mkdir()
    for path in inputs.iterdir():
        if path.suffix.lower() in ('.swp', '.crp', '.dra', '.met', '.nml'):
            shutil.copyfile(path, case / path.name)
    ends, = re.findall(r'^ends_day=(.*)$', (case / 'input.nml').read_text(), re.M)
    stop, = [index for index, value in enumerate(ends.split(','), 1)
             if value.strip() and float(value) == day]
    old = sha(origin) if origin else None
    call(case, case, 'native', exe, 'input.nml', origin or '-', stop, 'swap.swp', 'maize.crp',
         timeout=120)
    assert not origin or sha(origin) == old
    assert (case / 'checkpoint.bin').read_bytes()[:8] == b'S5HR0004'
    return case


def build_inventory(path, repo):
    record = read(path / 'BUILD.json')
    assert record['status'] == 'BUILT' and record['build_mode'] == 'clean-source'
    assert record['candidate'] == git('rev-parse', 'HEAD', cwd=repo)
    sources = {}
    for name, digest in record['source_sha256'].items():
        source = Path(name)
        assert sha(source) == digest
        key = source.relative_to(repo).as_posix() if source.is_relative_to(repo) else (
            'generated/' + source.relative_to(path).as_posix())
        assert key not in sources
        sources[key] = digest
    return record, sources


def current(out, compiler, opt, evidence):
    history = read(evidence)
    assert history['status'] == 'EXACT_HISTORICAL_HUPSEL_AUTHORITIES_PASS'
    assert set(history['evidence']) == set(HISTORY)
    for role, (commit, tree) in HISTORY.items():
        assert history['evidence'][role]['commit'] == commit
        assert history['evidence'][role]['tree'] == tree
        assert history['evidence'][role]['result'] == HISTORY_STATUS[role]
    call(ROOT, out, 'literal-current-scope', sys.executable, '-B',
         ROOT / 'integration/architecture-modularity01/verify_scope.py',
         '--output', out / 'SOURCE.json')
    head = git('rev-parse', 'HEAD')
    proof = read(out / 'SOURCE.json')
    assert proof['actual_head'] == head and proof['actual_tree'] == git('rev-parse', 'HEAD^{tree}')
    changed = set(git('diff', '--name-only', CANONICAL, head, '--', 'src', 'app', 'reference').splitlines())
    assert changed == PRODUCTION
    results = {}
    native = {}
    inputs = materialize_inputs(out / 'inputs')
    with view(out / 'canonical-reference', CANONICAL, sparse=BUILD_PATHS) as baseline:
        for role, source in (('canonical', baseline), ('current', ROOT)):
            destination = out / role
            destination.mkdir()
            build = destination / 'build'
            call(source, destination, 'build', sys.executable, '-B',
                 source / 'tests/dataqual15_hupsel/build_and_run.py', '--compiler', compiler,
                 '--optimization', opt, '--end', 2, '--output', build)
            record, inventory = build_inventory(build, source)
            results[role] = dict(compiler=record['compiler'], archive=record['archive_sha256'],
                                 sources=inventory, original_inputs=record['original_input_sources_sha256'],
                                 flags=[arg for arg in record['flags'] if not arg.startswith(('-I', '-J'))],
                                 production=git('rev-parse', 'HEAD:src', cwd=source))
            executable = build / ('swap5_hupsel_germination.exe' if os.name == 'nt'
                                  else 'swap5_hupsel_germination')
            assert sha(executable) == record['executable_sha256']
            first = run_native(executable, inputs, destination, 'day1', 1)
            direct = run_native(executable, inputs, destination, 'direct2', 2)
            cold = run_native(executable, inputs, destination, 'cold2', 2, first / 'checkpoint.bin')
            assert sha(direct / 'checkpoint.bin') == sha(cold / 'checkpoint.bin')
            app_refusals(executable, direct, destination / 'app-refusals')
            refusals = read(destination / 'app-refusals/RESULT.json')
            assert len(refusals['events']) == 11
            native[role] = {case.name: {name: sha(case / name) for name in OUTPUTS}
                            for case in (first, direct, cold)}
    left, right = results['canonical'], results['current']
    assert left['compiler'] == right['compiler'] and left['flags'] == right['flags']
    assert left['original_inputs'] == right['original_inputs']
    assert set(left['sources']) == set(right['sources'])
    changed_providers = {path for path in left['sources'] if left['sources'][path] != right['sources'][path]}
    save(out / 'PROVIDERS.json', dict(compiled_changes=sorted(changed_providers),
                                     joint_codec_linked=JOINT in right['sources']))
    # The standalone Hupsel route links the WOFOST codec. The joint crop/N
    # restart adapter has its separate ARCH15 execution gate.
    assert changed_providers == {CODEC} and JOINT not in right['sources']
    assert native['canonical'] == native['current']
    save(out / 'RESULT.json', dict(status='CURRENT_HUPSEL_NATIVE_AND_HISTORICAL_AUTHORITIES_PASS',
        head=head, tree=proof['actual_tree'], canonical=CANONICAL, optimization=opt,
        historical_evidence_sha256=sha(evidence), native=native, build=results,
        changed_compiled_providers=sorted(changed_providers), full_season=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--history', type=Path)
    parser.add_argument('--compiler', type=Path)
    parser.add_argument('--opt', choices=('O0', 'O2'))
    args = parser.parse_args()
    args.output = args.output.resolve()
    args.output.mkdir()
    if args.history:
        assert args.opt and args.compiler
        current(args.output, args.compiler.resolve(), args.opt, args.history.resolve())
    else:
        assert not args.opt and not args.compiler
        historical(args.output)
