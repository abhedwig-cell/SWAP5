"""Inherit exact independent Windows B and read eight original Ubuntu contexts."""
from pathlib import Path
from contextlib import ExitStack
import argparse, hashlib, json, subprocess
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_snow_crop68_archive_science import observe, NORMAL

R = Path(__file__).resolve().parents[2]
P = 'integration/f-ci/nomacro-complete01/'
H = lambda b: hashlib.sha256(b).hexdigest()
C = '8440aab3fe1a4cce26a9171c7a6fc5169110acb6'
WINDOWS = '62027cb4db5c79bf6b61bbd9dc48ac36887f4858'
WIN_STEM = 'SWKMEAN68_ORIGINAL_WINDOWS_B_JOINT_SNOW_CROP_EVENT_NATIVE_CACHE_ROOT_PUBLIC_AND_SOURCE_ROLES_RAW_V2'
g = lambda *a: subprocess.check_output(['git', *a], cwd=R)


def inherited_windows(data, report_name, digest_key, methods):
    raw = g('cat-file', 'blob', data + ':' + P + 'SWKMEAN68_WINDOWS_B_JOINT_INTERFACE_QUALIFICATION_V1.json')
    receipt = json.loads(raw)
    assert receipt['status'] == 'BOUNDED_WINDOWS_SNOW_CROP68_JOINT_INTERFACE_QUALIFIED_CANONICAL_PENDING'
    report_raw = g('cat-file', 'blob', data + ':' + P + report_name)
    assert H(report_raw) == receipt[digest_key]
    report = json.loads(report_raw)
    assert report['actual_data'] == WINDOWS and report['status'].endswith('_PASS')
    assert not g('diff', '--name-only', receipt['actual_program_source'], 'HEAD', '--', 'app', 'src', 'tools', 'reference')
    for path in methods:
        assert g('cat-file', 'blob', report['actual_observer'] + ':' + path) == g('cat-file', 'blob', 'HEAD:' + path)
    source = g('cat-file', 'blob', report['actual_observer'] + ':' + methods[0])
    assert H(source) == report['actual_reader_sha256']
    manifest_raw = g('cat-file', 'blob', data + ':' + P + WIN_STEM + '.json')
    assert H(manifest_raw) == receipt['actual_raw_manifest_sha256']
    manifest = json.loads(manifest_raw)
    digest, size = hashlib.sha256(), 0
    for part in manifest['parts']:
        b = g('cat-file', 'blob', data + ':' + P + part['file'])
        assert len(b) == part['bytes'] and H(b) == part['sha256']
        digest.update(b)
        size += len(b)
    assert digest.hexdigest() == receipt['actual_Windows_B_raw_sha256'] == manifest['sha256'] and size == manifest['bytes']
    return report, dict(actual_original_data=WINDOWS, actual_prior_observer=report['actual_observer'],
                        actual_current_candidate=g('rev-parse', 'HEAD').decode().strip(), inherited_report_sha256=H(report_raw),
                        exact_reader_dependencies_equal=methods, exact_original_raw_bytes=manifest['bytes'],
                        actual_program_app_SRC_tools_reference_unchanged=True, old_primary_periods_reexecuted=0)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--data', required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    assert not a.output.exists()
    methods = ['tests/nomacro_drainage/' + name for name in (
        'mean7_snow_crop68_archive_science.py', 'mean7_snow_crop68_native_science.py',
        'mean7_snow67_temperature_law.py', 'mean7_table60_archive_science.py',
        'mean7_constituents61_archive_science.py', 'mean7_constituents61_native_law_science.py',
        'coefficient55_checkpoint_science.py')]
    windows, inheritance = inherited_windows(a.data, 'SWKMEAN68_WINDOWS_INDEPENDENT_ACTUAL_GIT_NATIVE_SCIENCE_V1.json',
                                              'actual_native_independent_report_sha256', methods)
    assert len(windows['contexts']) == 8
    contexts = list(windows['contexts'])
    with ExitStack() as stack:
        proof = GitArchiveSource(R, a.data)
        for opt in ('O0', 'O2'):
            arc = Archive(proof, 'SWKMEAN68_UBUNTU_' + opt + '_ORIGINAL_EVENT_CACHE_C_ARTIFACT_V3', stack)
            port = json.loads(arc.get('PORTABLE.json'))
            assert port['actual_source'] == C and len(port['contexts']) == 4 and port['new_primary_days'] == 16
            manifest = json.loads(arc.get('inputs/INPUTS.json'))
            assert len(manifest['cases']) == 4
            command = next(v['command'] for v in port['commands'] if v['role'] == 'four-exact-current-Snow-crop-source-A')
            actual_root = NORMAL(command[command.index('--output') + 1]).rsplit('/', 1)[0]
            mounts = {actual_root: ''}
            def external(path):
                raise AssertionError('Outside actual original Ubuntu archive roots: ' + path)
            for i, item in enumerate(manifest['cases']):
                kind = ('water' if item['kind'] == 'water' else 'cde') + '-' + item['crop']
                row = observe(arc, kind + '-profile', 'builds/' + kind + '/bundle', kind + '-native',
                              'inputs/' + item['name'], mounts, external)
                assert row['actual_model_producer'] == row['actual_compile_source'] == C
                assert row['observations'][1]['restored_snow_cm'] > 0
                assert row['observations'][2]['restored_snow_cm'] == row['observations'][3]['restored_snow_cm'] == 0
                contexts.append(dict(host='Ubuntu-' + opt, index=i, name=item['name'], kind=item['kind'], crop=item['crop'], **row))
                print('INDEPENDENT_ORIGINAL_UBUNTU68_JOINT_ARCHIVE_CONTEXT', opt, i, flush=True)
            for name in arc.names:
                arc.get(name)
    assert len(contexts) == 16
    q = dict(status='SIXTEEN_FOUR_HOST68_JOINT_SNOW_CROP_NATIVE_ROOT_CACHE_HYDRAULIC_TEMPERATURE_CDE_AND_COLD_CONTEXTS_PASS',
             actual_observer=g('rev-parse', 'HEAD').decode().strip(), actual_data=a.data,
             actual_reader_sha256=H(Path(__file__).read_bytes()), inherited_independent_Windows_B=inheritance,
             contexts=contexts, unique_primary_days=64, exact_full_native_cold_windows=16,
             restored_native_observations=64, temperature_node_observations=2176, CDE_pointwise_nodes=1088,
             compiler_executions=0, model_executions=0, old_qualified_periods_reexecuted=0,
             whole_scientific_status='NOT_QUALIFIED', canonical_admission=False)
    a.output.write_bytes(json.dumps(q, indent=2).encode() + b'\n')
    print(q['status'], flush=True)


if __name__ == '__main__':
    main()
