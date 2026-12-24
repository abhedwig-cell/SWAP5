"""Preserve PERF01's historical Reference evidence at its exact owning tree."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[2]
CANONICAL = '2478f7a770519604740b775ba6b7552ca31294d7'
HISTORICAL = '5b03f3587d983606f854596b84edc767ea853b5b'
HISTORICAL_TREE = '0904e76db4f778b6a8031d9aeffba47f00da6e9c'
STATUS = 'integration/dataqual12/STATUS.json'
CAPSULE = 'integration/dataqual12/EVIDENCE.tar.xz'
PERF_INPUTS = {
    'src/legacy/b1_10_port/headcalc.f90',
    'src/runtime/mod_fmr_serialized_reference_backend.f90',
    'integration/performance/authority.py',
    'integration/audits/verify_dataqual12_current.py',
    STATUS, CAPSULE,
}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def content(rev, path):
    return git('show', rev + ':' + path)


def literal_tree(rev):
    raw = git('ls-tree', '-r', '-z', rev)
    return dict((path.decode(), entry.decode()) for entry, path in
                (row.split(b'\t', 1) for row in raw.split(b'\0') if row))


def inputs():
    status = json.loads(content(HISTORICAL, STATUS))
    data = content(HISTORICAL, CAPSULE)
    digest = hashlib.sha256(data).hexdigest()
    assert digest == status['evidence_sha256']
    compiled = set()
    original_inputs = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:xz') as archive:
        for role in ('O0-5', 'O2-5', 'O2-30', 'O2-restart30', 'O2-120', 'O2-full120', 'O0-120'):
            manifest = archive.extractfile(f'model/{role}/manifest.json')
            record = json.load(manifest)
            assert record['status'] == 'COMPLETE' and record['returncode'] == 0
            for path, digest_before in record['build_input_sha256'].items():
                observed = original_inputs.get(path)
                if observed is None:
                    observed = hashlib.sha256(content(HISTORICAL, path)).hexdigest()
                    original_inputs[path] = observed
                assert observed == digest_before, path
                compiled.add(path)
    assert len(compiled) == 199
    return compiled | set(status['source_files']) | PERF_INPUTS, digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--historical-worktree', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir()
    history = args.historical_worktree.resolve()
    observed = subprocess.check_output(['git', 'rev-parse', 'HEAD', 'HEAD^{tree}'],
                                       cwd=history, text=True).splitlines()
    assert observed == [HISTORICAL, HISTORICAL_TREE]
    git('merge-base', '--is-ancestor', HISTORICAL, CANONICAL)
    live = git('rev-parse', 'HEAD').decode().strip()
    git('merge-base', '--is-ancestor', CANONICAL, live)
    assert not git('status', '--porcelain')
    # Bind the original live predecessor invocation at its exact source, then
    # independently authenticate the current finite successor.
    authority = history / 'integration/performance/authority.py'
    for label, options in (('authority', ()), ('self-test', ('--self-test',))):
        with (args.output / (label + '.stdout')).open('wb') as stdout, (
                args.output / (label + '.stderr')).open('wb') as stderr:
            process = subprocess.run([sys.executable, '-B', authority, *options],
                                     cwd=history, stdout=stdout, stderr=stderr)
        if process.returncode:
            print((args.output / (label + '.stderr')).read_text(errors='replace')[-6000:],
                  file=sys.stderr)
            process.check_returncode()
    historical = json.loads((args.output / 'authority.stdout').read_bytes())
    assert historical['new_original_projects_executed'] == 1
    assert historical['longest_new_project_days'] == 120
    assert not subprocess.check_output(['git', 'status', '--porcelain'], cwd=history)

    paths, archive = inputs()
    baseline, candidate = literal_tree(CANONICAL), literal_tree(live)
    assert paths <= baseline.keys() and paths <= candidate.keys()
    drift = {path: {'canonical': baseline[path], 'current': candidate[path]}
             for path in sorted(paths) if baseline[path] != candidate[path]}
    subprocess.run([sys.executable, '-B',
                    ROOT / 'integration/architecture-modularity01/verify_scope.py',
                    '--output', args.output / 'CURRENT_SOURCE.json'], cwd=ROOT, check=True)
    proof = json.loads((args.output / 'CURRENT_SOURCE.json').read_bytes())
    assert proof['actual_head'] == live
    assert proof['actual_tree'] == git('rev-parse', live + '^{tree}').decode().strip()
    result = dict(status=('HISTORICAL_PERF01_PASS_CURRENT_PRESERVATION_UNPROVEN' if drift
                          else 'HISTORICAL_PERF01_AND_LITERAL_CURRENT_DEPS_PASS'),
                  historical_commit=HISTORICAL, historical_tree=HISTORICAL_TREE,
                  historical_capsule_sha256=archive, canonical=CANONICAL,
                  current_commit=live, current_tree=proof['actual_tree'],
                  literal_dependency_entries={path: candidate[path] for path in sorted(paths)},
                  changed_dependency_entries=drift,
                  historical_authority_and_self_tests_pass=True,
                  current_source_identity_verified=True,
                  current_numerical_preservation=('SEPARATE_PROOF_REQUIRED' if drift
                                                  else 'IDENTICAL_LITERAL_DEPENDENCIES'),
                  current_scientific_qualification_granted=False,
                  current_native_model_executed=False)
    (args.output / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(result['status'])
    assert not drift, ('Current candidate changes retained PERF01 inputs', sorted(drift))


if __name__ == '__main__':
    main()
