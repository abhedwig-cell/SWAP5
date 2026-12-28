"""Verify current executables' recorded tests separately from the INT12-C owner."""
import hashlib
import io
import json
from pathlib import Path
import tarfile
import verify_scope as scope

ACTOR = '1f384abf336a2a344b95475b1e1c889df8ee2b24'
OWNER = 'f2e825d99006e5ab160f130f207903518e1efd4a'
ARCHIVE = '46d5b24784888d6f6d2102e76a419fcc789f94e16771c2b4a1e0903c7c20d4ac'
WINDOW = '98e323ef612c82510d6dd3e5741c4d51b324051db7c13a6846d14798ed194717'
DRIVERS = (
    'tests/fpm/test_f_mig431_int12_c.f90',
    'tests/fpm/test_f_mig431_int12_p0.f90',
    'tests/fapp/test_fapp03_pmdirect_swetr0_process.f90',
    'tests/fapp/test_fapp04_pmdirect_typed_bindings.f90',
    'tests/fapp/test_fapp04_pmdirect_dynamic_top_binding.f90',
)
APPLICATION = {'endpoint', 'test_ppa_wu01_production_application_bootstrap',
               'test_ppa_wu03_common_forcing_adapter', 'test_rutter_output_binding',
               'test_ppa_wu04a_black_process', 'test_ppa_wu04a_black_runtime',
               'test_ppa_wu04b_boesten_process', 'test_ppa_wu04b_boesten_runtime'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_archive(raw):
    assert digest(raw) == ARCHIVE, 'Changed GNU14 evidence archive'
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:xz') as archive:
        members = archive.getmembers()
        assert len(members) == len(set(archive.getnames()))
        assert all(m.isfile() and '..' not in Path(m.name).parts and not Path(m.name).is_absolute()
                   for m in members)
        files = {m.name: archive.extractfile(m).read() for m in members}
    assert json.loads(files.pop('FILES.json')) == {p: digest(data) for p, data in files.items()}
    return files


def verify(files, read):
    def record(name):
        return json.loads(files[name])
    original = record('int12-owner-result.json')
    assert original['qualified'] and original['hyd_successor'] and original['int12c_successor']
    assert original['source_tree'] == scope.git('rev-parse', OWNER + ':src').decode().strip()
    assert files['int12-owner-controls.log'].count(b'=PASS') == 33
    assert ('INT12C_OUTPUT_SHA256=' + WINDOW).encode() in files['int12-owner-window.log']
    actor_tree = scope.git('rev-parse', ACTOR + '^{tree}').decode().strip()
    assert record('verifiedlocal.json')['actual_tree'] == actor_tree
    assert record('verifiedlocal.json')['actual_head'] == ACTOR
    # Raw member hashes protect output identity. The literal scope check also
    # covers scripts, uncompiled inputs and omitted paths in sparse checkouts.
    compiled = record('int12real/compile_sources.json')
    assert len(compiled) == len({row['path'] for row in compiled}) == 290
    for row in compiled:
        data = read(row['path'])
        assert digest(data) == row['sha256'] and scope.entry(data).split()[-1] == row['git_blob']
    runs = record('int12real/results.json')
    assert len(runs) == 16 and {(r['driver'], r['optimization']) for r in runs} == {
        (driver, opt) for driver in APPLICATION for opt in (0, 2)}
    assert all(r['returncode'] == 0 and not r['missing_markers'] for r in runs)
    for driver in APPLICATION:
        prefix = 'int12real/' + ('' if driver == 'endpoint' else driver + '-')
        data = files[prefix + 'o0.txt']
        assert data and data == files[prefix + 'o2.txt'], driver
        if driver == 'endpoint':
            for marker in ('TWO_COLUMN_ROLLBACK_AND_RETRY', 'EXACT_ONCE_SOURCE_MASS',
                           'PHYSICAL_AND_COMPANION_COMMIT', 'PREFLIGHT_AND_STALE_CURSOR_NONMUTATION'):
                assert ('INT12C_REAL_APPLICATION_' + marker + '=PASS').encode() in data
        else:
            assert b'PASS' in data, driver
    for path in DRIVERS:
        assert read(path) == scope.git('show', OWNER + ':' + path)
        outputs = []
        for opt in ('O0', 'O2'):
            prefix = 'combined-' + opt + '/'
            report = record(prefix + 'REPORT.json')
            linked = record(prefix + 'ADDITIONAL_' + Path(path).stem + '.json')
            assert report['source_head'] == linked['source_head'] == ACTOR
            assert report['status'] == 'ALL_PASS' and linked['new_model_run_not_inherited']
            assert linked['driver'] == path and linked['driver_source_sha256'] == digest(read(path))
            assert linked['optimization'] == report['optimization'] == opt
            assert linked['link']['returncode'] == linked['run']['returncode'] == 0
            assert linked['source_dependencies_rechecked'] == report['source_sha256']
            assert linked['object_dependencies_rechecked'] == report['object_sha256']
            for source, expected in report['source_sha256'].items():
                assert digest(read(source)) == expected, source
            for extra in linked['additional_compiles']:
                assert extra['command']['returncode'] == 0
                assert digest(read(extra['path'])) == extra['source_sha256']
            outputs.append(linked['run']['stdout'].encode())
        assert outputs[0] and outputs[0] == outputs[1], path
        if path == DRIVERS[0]:
            assert digest(outputs[0]) == WINDOW


def rejection_controls(raw, files, read):
    def reject(check):
        try:
            check()
        except AssertionError:
            return
        raise AssertionError('Modified evidence was accepted')

    reject(lambda: read_archive(raw[:-1] + bytes([raw[-1] ^ 1])))
    def corrupt(path):
        return lambda p: read(p) + (b'!' if p == path else b'')
    provider = json.loads(files['int12real/compile_sources.json'])[0]['path']
    for path in (provider, DRIVERS[0], scope.BALANCE32_HEAD):
        reject(lambda: verify(files, corrupt(path)))
    for path in ('int12real/o2.txt', 'int12real/test_ppa_wu04a_black_runtime-o2.txt',
                 'int12real/test_ppa_wu04b_boesten_runtime-o2.txt'):
        reject(lambda: verify({**files, path: files[path] + b'!'}, read))
    path = 'combined-O2/ADDITIONAL_test_f_mig431_int12_c.json'
    for field, value in [('source_head', OWNER), ('object_dependencies_rechecked', {}),
                         ('new_model_run_not_inherited', False)]:
        row = dict(json.loads(files[path]), **{field: value})
        reject(lambda: verify({**files, path: json.dumps(row).encode()}, read))
    return 10


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    source = scope.check()
    raw = Path(__file__).with_name('MOD28_JOINT_GNU14.tar.xz').read_bytes()
    files = read_archive(raw)
    # The archived runs predate the HeadCalc line-search change. Verify
    # their exact source and independently bind the live replacement.
    # This never qualifies the current executable.
    def read(path):
        current = (scope.R / path).read_bytes()
        if path == scope.BALANCE32_HEAD:
            assert scope.entry(current) == scope.BALANCE32[path]
            return scope.git('show', ACTOR + ':' + path)
        return current
    verify(files, read)
    controls = rejection_controls(raw, files, read)
    print(json.dumps(dict(status='MODULAR_INT12C_RECORDED_OUTPUTS_VERIFIED',
                          negative_controls=controls, head=source['actual_head'], tested_actor=ACTOR, old_owner=OWNER,
                          historical_headcalc=ACTOR, current_headcalc=scope.BALANCE32[scope.BALANCE32_HEAD],
                          current_native_execution_in_this_check=False, archive_sha256=ARCHIVE,
                          full_scientific_equivalence=False)))


if __name__ == '__main__':
    main()
