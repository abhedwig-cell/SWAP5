"""Independent original HTTP byte reader; no compiler or model executions."""
import io
import json
from pathlib import Path
import zipfile
from app.soil_energy08.protocol import frames
from tests.nomacro_energy26.reference import local_reader, native_state
from tests.nomacro_science111.ledger import audit as prefix_audit
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science112.inspect import LogicalPath
from tests.nomacro_science71.git_bytes import git, H, RetainedArchive
from tests.nomacro_science122.inspect_application import inspect as application_read


def same(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


class ImagePath122(LogicalPath):
    def __truediv__(self, name):
        return ImagePath122(self.reader, (self.path + '/' + str(name)).strip('/'))


def inspect(read, head, system):
    q = json.loads(read('NATIVE122.json'))
    assert q['actual_source'] == head and q['host'] == system
    assert q['status'] == 'NATIVE122_ORIGINAL_PRECOMMIT_NATIVE_ABORT_ACCEPTED_PUBLICATION_RETRY_COLD_AND_COMPLETE_DECLARED_ENERGY_PASS'
    assert q['old_physics_compiles'] == q['original_full_periods_reexecuted'] == q['excluded_pair_actual_selections'] == 0
    assert q['actual_original_worker_children'] == q['actual_changed_model_day_trials'] == 8
    assert q['actual_new_kernel_children'] == q['accepted_changed_suffix_days'] == 6
    assert q['new_physical_units_compiled'] == 0 and q['C_publisher_test_compiles'] == 2
    assert not q['whole_SWAP_energy_qualified'] and not q['all_legacy_private_heap_qualified']
    material = q['reused_original_inputs']['original112']
    pin = material['retained']
    original = Archive(pin)
    original_body = original.read('original-http/' + str(pin['original_artifact_id']) + '.zip')
    assert H(original_body) == pin['original_HTTP_sha256']
    z = zipfile.ZipFile(io.BytesIO(original_body))
    assert z.testzip() is None
    def old(name):
        assert name.startswith('local/')
        return z.read(name.removeprefix('local/'))
    for row in material['materialized'].values():
        body = z.read(row['original_HTTP_member'])
        assert len(body) == row['bytes'] and H(body) == row['sha256']
    kernels = q['reused_original_inputs']['original116']
    ka = RetainedArchive(kernels['retained'])
    kzips = {}
    for name, row in kernels['files'].items():
        logical = row['archive_logical']
        if logical not in kzips:
            kzips[logical] = zipfile.ZipFile(io.BytesIO(ka.read(logical)))
            assert kzips[logical].testzip() is None
        body = kzips[logical].read(row['member'])
        assert len(body) == row['bytes'] and H(body) == row['sha256']
    def image(name):
        prefix = 'work/science121-retained-energy112-cache-v1/'
        if name.startswith(prefix):
            key = name.removeprefix(prefix)
            if key == 'MATERIALIZATION116.json':
                return json.dumps(material).encode()
            if key in material['materialized']:
                row = material['materialized'][key]
                return z.read(row['original_HTTP_member'])
        return read(name)
    app = application_read(ImagePath122(image, 'work'),
        ImagePath122(image, 'work/science122-original-application-raw-v1'), original_read=old)
    expected = q['independent_energy_and_native']
    normalize = lambda v: {k: x for k, x in v.items() if k != 'actual_reader_source'}
    assert same(normalize(app), normalize(expected))
    assert same(expected, json.loads(read('INDEPENDENT_APPLICATION122.json')))
    for label, produced in q['application'].items():
        binding = produced['actual_control_binding']
        sources = binding['build']['joint_native122']['sources']
        assert set(sources) == {'app/joint_native122/native.py', 'app/joint_native122/host.py'}
        for path, digest in sources.items():
            assert H(git('show', head + ':' + path).replace(b'\r\n', b'\n')) == digest
        assert produced['actual_source'] == head
        assert produced['kernel_pid'] > 0 and produced['original_worker_pid'] > 0
    local, _, _ = local_reader()
    cold = json.loads(read('work/science122-original-application-raw-v1/COLD122.json'))
    assert same(cold, q['fresh_cold']) and cold['actual_source'] == head
    cold_contexts = {}
    for opt in ['O0', 'O2']:
        base = 'work/science122-original-application-raw-v1/'
        origin = ImagePath122(image, base + 'publication-' + opt + '/application/accepted-column-1-day-2.zip')
        final = ImagePath122(image, base + 'cold-' + opt + '/accepted-column-1-day-3.zip')
        directory = ImagePath122(image, base + 'cold-' + opt + '/original')
        report = cold['contexts'][opt]
        assert H(origin.read_bytes()) == report['new_native_origin_sha256']
        with zipfile.ZipFile(origin) as package:
            assert json.loads(package.read('checkpoint.json'))['binding'] == report['origin_binding_preserved']
        teacher = old(f'local/{opt}/public/application/selected/full/accepted-column-1-day-3.zip')
        assert H(teacher) == report['original_teacher']['sha256']
        with zipfile.ZipFile(final) as current, zipfile.ZipFile(io.BytesIO(teacher)) as previous:
            for name in ['result.end', 'macro.bin']:
                assert current.read(name) == previous.read(name)
        actual = list(frames(directory / 'energy08-trace.txt'))
        original_frames = list(frames(LogicalPath(old, f'local/{opt}/public/application/selected/full/original/energy08-trace.txt')))
        assert actual and actual == [v for v in original_frames if actual[0][0] <= v[0] <= actual[-1][0]]
        energy = prefix_audit(directory, origin, final)
        leaf = local(directory, initial_temperature=native_state(origin)[1])
        assert same(energy, report['energy']) and same(leaf, report['local'])
        cold_contexts[opt] = dict(thermal_prefixes=len(actual), energy=energy, local=leaf,
                                 complete_native_equal_original=True)
    faults = q['actual_publisher_faults']
    assert same(faults, json.loads(read('work/science122-publisher-faults-raw-v1/PUBLISHER_FAULTS122.json')))
    assert faults['physical_compiler_executions'] == faults['model_executions'] == 0
    for opt, report in faults['contexts'].items():
        assert H(read('work/science122-publisher-' + opt + '-v1/' + ('publisher122.dll' if system == 'Windows' else 'publisher122.so'))) == report['library_sha256']
        source = git('show', head + ':app/support/restart_publish.c')
        lf = source.replace(b'\r\n', b'\n')
        assert report['c_source_sha256'] in {H(source), H(lf), H(lf.replace(b'\n', b'\r\n'))}
        assert set(report['stages']) == set(map(str, range(2, 6 if system == 'Windows' else 7)))
        for stage, control in report['stages'].items():
            assert control['same_pair_durably_republished'] and control['physical_reexecutions'] == 0
            assert control['replacement_before_failure'] == (stage == '6')
            native = read(f'work/science122-publisher-faults-raw-v1/{opt}-stage-{stage}/accepted-column-1-day-2.zip')
            assert H(native) == control['package_sha256']
    runtime = json.loads(read('work/science122-runtime-seam-raw-v1/RUNTIME_DRIVER122.json'))
    assert same(runtime, q['runtime_seam']) and sum(v['control_count'] for v in runtime['profiles'].values()) == 24
    total = app['actual_original_thermal_prefixes'] + sum(v['thermal_prefixes'] for v in cold_contexts.values())
    assert total == q['actual_original_thermal_prefixes']
    return dict(status='INDEPENDENT_ACTUAL_HTTP_ORIGINAL_NATIVE_PREPARATION_ABORT_PUBLICATION_RETRY_COLD_FULL_DECLARED_ENERGY_PASS',
        actual_native_source=head, host=system, actual_application=app, cold=cold_contexts,
        runtime_controls=24, actual_publisher_failure_stages=sum(len(v['stages']) for v in faults['contexts'].values()),
        actual_original_thermal_prefixes=total, accepted_changed_suffix_days=6,
        actual_preparation_aborts=2, actual_accepted_publication_failures_and_retries=2,
        compiler_executions=0, model_executions=0, whole_SWAP_energy_qualified=False)
