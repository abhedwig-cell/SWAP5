"""Preserve PERF01's historical Reference evidence at its exact owning tree."""
import argparse
from contextlib import ExitStack
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import zipfile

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
MOD25_ACTOR = 'bba87aad94c5c2c389d43cfa91cb274a8da9ef65'
MOD25_PREDECESSOR = '790cd7ad2e952a9ef4453a9966c0f815e68b3c71'
MOD25_EVIDENCE = 'tests/performance/PERF01_MOD25_EVIDENCE.zip'
MOD25_DRIFT = {
    'src/process/macropore/mod_ppa_wu05a6_sorptivity_rate.f90',
    'src/runtime/mod_fmr_serialized_reference_backend.f90',
    'src/runtime/mod_macropore_single_column_runtime.f90',
    'src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90',
    'tools/solute/build_project.py',
}
ENDPOINTS = ('state.csv', 'temperature.csv', 'endpoint.csv', 'restart.bin')
OUTPUTS = (*ENDPOINTS, 'budget.csv', 'checkpoint.bin')
READER_FIELD = re.compile(rb'(?m)^! fallow_reader_sha256=[0-9a-f]{64}$')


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


def verified_run(receipt, directory, source, opt, day, compiler):
    manifest = json.loads(receipt.read(directory + '/manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['returncode'] == 0
    assert manifest['build_candidate'] == source and manifest['flags'][0] == '-' + opt
    assert manifest['compiler'] == compiler
    files = {name: receipt.read(directory + '/' + name) for name in manifest['files']}
    assert all(hashlib.sha256(body).hexdigest() == manifest['files'][name] for name, body in files.items())
    assert manifest['input_sha256'] == manifest['files']['input.nml']
    assert manifest['swp_sha256'] == manifest['files']['input.swp']
    rows = list(csv.DictReader(io.StringIO(files['budget.csv'].decode())))
    assert rows and float(rows[-1]['t1_day']) == day
    if day == 120 and manifest['parent_restart_sha256'] is None:
        assert len(rows) == 121
    assert all(math.isfinite(float(value)) for row in rows for value in row.values())
    assert max(abs(float(row['water_residual_cm'])) for row in rows) < 1e-10
    assert max(abs(float(row['solute_residual_mg_cm2'])) for row in rows) < 1e-10
    return manifest, files


def verify_mod25_candidate(live, candidate, drift):
    assert set(drift) == MOD25_DRIFT, ('Current candidate changes retained PERF01 inputs', sorted(drift))
    tested = literal_tree(MOD25_ACTOR)
    prefixes = ('src/', 'app/', 'tools/solute/', 'reference/swap-4.3.1/projects/')
    assert {p: v for p, v in candidate.items() if p.startswith(prefixes)} == {
        p: v for p, v in tested.items() if p.startswith(prefixes)}
    for path in MOD25_DRIFT:
        assert candidate[path] == tested[path], path
    git('merge-base', '--is-ancestor', MOD25_ACTOR, live)
    historical = tarfile.open(fileobj=io.BytesIO(content(HISTORICAL, CAPSULE)), mode='r:xz')
    with historical, zipfile.ZipFile(io.BytesIO(content(live, MOD25_EVIDENCE))) as package:
        index = json.loads(package.read('INDEX.json'))
        assert set(package.namelist()) == {'INDEX.json', *index.keys()}
        assert set(index) == {f'{role}-{opt}.zip' for role in (
            'historical-compiler', 'restart', 'current', 'predecessor') for opt in ('O0', 'O2')}
        for opt in ('O0', 'O2'):
            with ExitStack() as stack:
                def receipt(role):
                    name = f'{role}-{opt}.zip'
                    raw = package.read(name)
                    assert hashlib.sha256(raw).hexdigest() == index[name]['sha256'], name
                    return stack.enter_context(zipfile.ZipFile(io.BytesIO(raw)))

                historical_role = 'O0-120' if opt == 'O0' else 'O2-full120'
                historical_prefix = 'model/' + historical_role + '/'
                old_manifest = json.load(historical.extractfile(historical_prefix + 'manifest.json'))
                compiler_run = receipt('historical-compiler')
                compiler_result = json.loads(compiler_run.read('RESULT.json'))
                assert compiler_result['status'] == 'ACTUAL_CURRENT_HISTORICAL_COMPILER_120_ENDPOINT_MATCH'
                _, compiled = verified_run(compiler_run, 'run', MOD25_ACTOR, opt, 120, old_manifest['compiler'])
                for name in ENDPOINTS:
                    assert compiled[name] == historical.extractfile(historical_prefix + name).read(), (opt, name)
                assert compiled['input.swp'] == historical.extractfile(historical_prefix + 'input.swp').read()
                old_input = historical.extractfile(historical_prefix + 'input.nml').read()
                assert len(READER_FIELD.findall(old_input)) == len(READER_FIELD.findall(compiled['input.nml'])) == 1
                assert READER_FIELD.sub(b'', compiled['input.nml']) == READER_FIELD.sub(b'', old_input)

                current = receipt('current')
                predecessor = receipt('predecessor')
                restart = receipt('restart')
                result = json.loads(restart.read('RESULT.json'))
                assert result['status'] == 'ACTUAL_SAME_OPT_120_AND_ORIGINAL_COLD_RESTART_PASS'
                assert result['source'] == MOD25_ACTOR and result['predecessor'] == MOD25_PREDECESSOR
                assert result['opt'] == opt and '15.2.0' in result['compiler']
                compiler = result['compiler']
                _, prior = verified_run(predecessor, 'candidate-run', MOD25_PREDECESSOR, opt, 120, compiler)
                full, full_files = verified_run(current, 'full120', MOD25_ACTOR, opt, 120, compiler)
                five, _ = verified_run(current, 'five', MOD25_ACTOR, opt, 5, compiler)
                direct = current if 'direct30/manifest.json' in current.namelist() else restart
                direct30, direct30_files = verified_run(direct, 'direct30', MOD25_ACTOR, opt, 30, compiler)
                cold30, cold30_files = verified_run(restart, 'restart30', MOD25_ACTOR, opt, 30, compiler)
                cold120, cold120_files = verified_run(restart, 'restart120', MOD25_ACTOR, opt, 120, compiler)
                assert all(prior[name] == full_files[name] for name in OUTPUTS)
                assert prior['input.swp'] == full_files['input.swp']
                assert READER_FIELD.sub(b'', prior['input.nml']) == READER_FIELD.sub(b'', full_files['input.nml'])
                assert not any(m['parent_restart_sha256'] for m in (five, direct30, full))
                assert cold30['parent_restart_sha256'] == five['files']['restart.bin']
                assert cold120['parent_restart_sha256'] == cold30['files']['restart.bin']
                for m in (five, direct30, cold30, cold120):
                    for field in ('input_sha256', 'swp_sha256', 'executable_sha256'):
                        assert m[field] == full[field], (opt, field)
                assert all(direct30_files[name] == cold30_files[name] for name in ENDPOINTS)
                assert all(full_files[name] == cold120_files[name] for name in ENDPOINTS)
    return index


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
    evidence = verify_mod25_candidate(live, candidate, drift) if drift else {}
    result = dict(status=('HISTORICAL_PERF01_AND_CURRENT_MOD25_HUPSEL_PRESERVATION_PASS' if evidence
                          else 'HISTORICAL_PERF01_AND_LITERAL_CURRENT_DEPS_PASS'),
                  historical_commit=HISTORICAL, historical_tree=HISTORICAL_TREE,
                  historical_capsule_sha256=archive, canonical=CANONICAL,
                  current_commit=live, current_tree=proof['actual_tree'],
                  literal_dependency_entries={path: candidate[path] for path in sorted(paths)},
                  changed_dependency_entries=drift,
                  historical_authority_and_self_tests_pass=True,
                  current_source_identity_verified=True,
                  current_numerical_preservation=('MOD25_HUPSEL_ORIGINAL_120_AND_COLD_RESTART' if evidence
                                                  else 'IDENTICAL_LITERAL_DEPENDENCIES'),
                  current_hupsel_evidence=evidence,
                  contemporary_cross_opt_byte_parity_claimed=False,
                  current_scientific_qualification_granted=False,
                  current_native_model_executed=False)
    (args.output / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(result['status'])


if __name__ == '__main__':
    main()
