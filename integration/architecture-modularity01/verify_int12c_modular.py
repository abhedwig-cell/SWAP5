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
RETRY_ACTOR = '43cb9f6fc649eb6a8f6d19b5dd4a304f0b39311e'
RETRY_ARCHIVE = '07208fd34b954fed9aaa46c51fc9d112eae5ffef69452db9a5c0df8e27c61646'
CONTEXT = 'src/runtime/mod_fmr_groundwater_application_context.f90'
TRACE_ACTOR = '755fbefe177e9b056f4dd41f198b319740a81def'
TRACE_ARCHIVE = 'ba776b87f5510390ed0fe9e1da3717cb975b1b5fac156be316d971a7f153033b'
BACKEND = 'src/runtime/mod_fmr_serialized_reference_backend.f90'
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


def read_archive(raw, expected=ARCHIVE):
    assert digest(raw) == expected, 'Changed GNU14 evidence archive'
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
    verify_execution(files, read, ACTOR)


def verify_execution(files, read, actor):
    def record(name):
        return json.loads(files[name])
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
            assert report['source_head'] == linked['source_head'] == actor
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
    for path in (provider, DRIVERS[0]):
        reject(lambda: verify(files, corrupt(path)))
    for path in ('int12real/o2.txt', 'int12real/test_ppa_wu04a_black_runtime-o2.txt',
                 'int12real/test_ppa_wu04b_boesten_runtime-o2.txt'):
        reject(lambda: verify({**files, path: files[path] + b'!'}, read))
    path = 'combined-O2/ADDITIONAL_test_f_mig431_int12_c.json'
    for field, value in [('source_head', OWNER), ('object_dependencies_rechecked', {}),
                         ('new_model_run_not_inherited', False)]:
        row = dict(json.loads(files[path]), **{field: value})
        reject(lambda: verify({**files, path: json.dumps(row).encode()}, read))
    return 9


def verify_retry(original, retry, read):
    """Match the new application run to its own sources and the retained oracle."""
    key = 'int12real/compile_sources.json'
    prior = {k: v for k, v in original.items() if k.startswith('int12real/')}
    assert retry.keys() == prior.keys()
    # Includes the generated driver, compiler identity, return codes, markers
    # and all eight raw application outputs for both optimizations.
    for name in prior.keys() - {key}:
        assert retry[name] == prior[name], name
    before, after = json.loads(prior[key]), json.loads(retry[key])
    assert len(before) == len(after) == 290
    assert [a['path'] for a, b in zip(before, after) if a != b] == [CONTEXT]
    for a, b in zip(before, after):
        path = a['path']
        assert path == b['path']
        data = read(path)
        assert digest(data) == b['sha256'] and scope.entry(data).split()[-1] == b['git_blob'], path
        if path == CONTEXT:
            assert data == scope.git('show', RETRY_ACTOR + ':' + path)


def verify_both(raw, files, retry_raw, read):
    # The first archive predates the fix. Its one superseded source must
    # still match the original tested commit. No unmeasured input is allowed.
    def original(path):
        return scope.git('show', ACTOR + ':' + path) if path == CONTEXT else read(path)

    verify(files, original)
    controls = rejection_controls(raw, files, original)
    retry = read_archive(retry_raw, RETRY_ARCHIVE)
    verify_retry(files, retry, read)
    for check in (
        lambda: read_archive(retry_raw[:-1] + bytes([retry_raw[-1] ^ 1]), RETRY_ARCHIVE),
        lambda: verify_retry(files, retry, original),
        lambda: verify_retry(files, retry, lambda p: read(p) + (b'!' if p == CONTEXT else b'')),
        lambda: verify_retry(files, {**retry, 'int12real/o2.txt': b''}, read),
        lambda: verify_retry(files, {**retry, 'int12real/compile_sources.json':
                                     files['int12real/compile_sources.json']}, read),
    ):
        try:
            check()
        except AssertionError:
            controls += 1
        else:
            raise AssertionError('Modified retry evidence was accepted')
    return controls


def verify_trace(retry, current, read):
    # The only changed input in the retry build is the serialized backend.
    # Require all original raw application outputs, markers and compiler ID.
    key = 'int12real/compile_sources.json'
    assert {k: v for k, v in current.items() if k.startswith('int12real/') and k != key} == {
        k: v for k, v in retry.items() if k != key}
    before, after = json.loads(retry[key]), json.loads(current[key])
    assert len(before) == len(after) == 290
    assert [a['path'] for a in before] == [b['path'] for b in after]
    assert [b['path'] for a, b in zip(before, after) if a != b] == [BACKEND]
    assert read(BACKEND) == scope.git('show', TRACE_ACTOR + ':' + BACKEND)
    verify_execution(current, read, TRACE_ACTOR)


def trace_controls(retry, raw, current, read):
    checks = [
        lambda: read_archive(raw[:-1] + bytes([raw[-1] ^ 1]), TRACE_ARCHIVE),
        lambda: verify_trace(retry, current, lambda p: read(p) + (b'!' if p == BACKEND else b'')),
        lambda: verify_trace(retry, {**current, 'int12real/o0.txt': b''}, read),
        lambda: verify_trace(retry, {**current, 'int12real/compile_sources.json':
                                    retry['int12real/compile_sources.json']}, read),
    ]
    name = 'combined-O2/ADDITIONAL_test_f_mig431_int12_c.json'
    for field, value in [('source_head', ACTOR), ('object_dependencies_rechecked', {}),
                         ('new_model_run_not_inherited', False)]:
        row = dict(json.loads(current[name]), **{field: value})
        try:
            verify_trace(retry, {**current, name: json.dumps(row).encode()}, read)
        except AssertionError:
            continue
        raise AssertionError('Changed trace run accepted')
    for check in checks:
        try:
            check()
        except AssertionError:
            continue
        raise AssertionError('Changed trace evidence accepted')
    return len(checks) + 3


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    source = scope.check()
    raw = Path(__file__).with_name('MOD28_JOINT_GNU14.tar.xz').read_bytes()
    files = read_archive(raw)
    def read(path):
        return (scope.R / path).read_bytes()
    retry = Path(__file__).with_name('MOD28_INT12C_RETRY.tar.xz').read_bytes()
    def before_trace(path):
        return scope.git('show', RETRY_ACTOR + ':' + path) if path == BACKEND else read(path)

    controls = verify_both(raw, files, retry, before_trace)
    prior = read_archive(retry, RETRY_ARCHIVE)
    trace = Path(__file__).with_name('MOD28_INT12C_TRACE.tar.xz').read_bytes()
    current = read_archive(trace, TRACE_ARCHIVE)
    verify_trace(prior, current, read)
    controls += trace_controls(prior, trace, current, read)
    print(json.dumps(dict(status='MODULAR_INT12C_RECORDED_OUTPUTS_VERIFIED',
                          trace_actor=TRACE_ACTOR, trace_archive_sha256=TRACE_ARCHIVE,
                          retry_actor=RETRY_ACTOR, retry_archive_sha256=RETRY_ARCHIVE,
                          negative_controls=controls, head=source['actual_head'], tested_actor=ACTOR, old_owner=OWNER,
                          current_native_execution_in_this_check=False, archive_sha256=ARCHIVE,
                          full_scientific_equivalence=False)))


if __name__ == '__main__':
    main()
