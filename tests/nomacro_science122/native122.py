"""Affected dual-host native publication controls with exact old executables.

Old preparation functions decode retained original artifacts; no closed owner
or old physical qualification is executed at this source HEAD.
"""
import argparse
import io
import json
import os
from pathlib import Path
import traceback
import zipfile
from tests.nomacro_science71.git_bytes import git, H, RetainedArchive
from tests.nomacro_science116.native116 import prepare as decode_original112
from tests.nomacro_science122.runtime_driver import run as runtime
from tests.nomacro_science122.application_driver import run as application
from tests.nomacro_science122.inspect_application import inspect
from tests.nomacro_science122.publisher_faults import run as publisher_faults
from tests.nomacro_science122.cold_driver import run as cold
from app.soil_energy112.original_project import host as original_host
R = Path(__file__).resolve().parents[2]
BASE = 'ae547e35da99f4f23a89f548e1b381ae525eadc8'


def scope():
    assert not git('status', '--porcelain')
    actor = git('rev-parse', 'HEAD').decode().strip()
    selection = json.loads((R / 'tests/nomacro_science122/SELECT_NATIVE122.json').read_bytes())
    if os.environ.get('GITHUB_ACTIONS') == 'true':
        git('fetch', '--no-tags', '--filter=blob:none', 'origin', *selection['fetch_refs'])
    assert selection['baseline'] == BASE
    assert git('show', '-s', '--format=%P', actor).decode().split() == [selection['qualified_parent']]
    assert git('diff', '--name-only', selection['qualified_parent'], actor).decode().splitlines() == ['tests/nomacro_science122/SELECT_NATIVE122.json']
    def tree(ref):
        return {p: v for row in git('ls-tree', '-r', '-z', ref).split(b'\0') if row for v, p in [row.split(b'\t', 1)]}
    old, now = tree(BASE), tree(actor)
    assert all(now.get(p) == v for p, v in old.items())
    assert all(p.startswith(('app/joint_native122/', 'tests/nomacro_science122/', 'integration/nomacro-science122/'))
               or p == '.github/workflows/nomacro-science122.yml'
               for p in git('diff', '--name-only', BASE, actor).decode().splitlines())
    for path, digest in selection['source_sha256'].items():
        body = git('show', actor + ':' + path)
        assert H(body) == digest and body.replace(b'\r\n', b'\n') == (R / path).read_bytes().replace(b'\r\n', b'\n')
    return actor, selection


def prepare(work, system):
    original, material = decode_original112(work, system)
    old = work / 'science116-retained-energy112-cache-v1'
    cache = work / 'science121-retained-energy112-cache-v1'
    old.rename(cache)
    def read(name):
        assert name.startswith('local/')
        return original.read(name.removeprefix('local/'))
    for opt in ['O0', 'O2']:
        body = read(f'local/{opt}/public/application/selected/full/accepted-column-1-day-2.zip')
        target = cache / opt / 'accepted-day2-teacher.zip'
        target.write_bytes(body)
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            manifest = json.loads(z.read('checkpoint.json'))
        original_host.verify_checkpoint(target, 2, manifest['binding'], cache / opt / 'day2-teacher-origin')
    pin = json.loads((R / 'integration/nomacro-science116/CURRENT_CUSTODY_V1.json').read_bytes())['native_actual_coupled_recovery116']
    archive = RetainedArchive(pin)
    custody = archive.manifest['original_custody']
    rows = [r for r in custody['original_HTTPs'] if ('windows' in r['name']) == (system == 'Windows')]
    assert len(rows) == 1
    row = rows[0]
    logical = 'original-http/' + str(custody['run']) + '/' + str(row['artifact']) + '.zip'
    body = archive.read(logical)
    assert len(body) == row['bytes'] and H(body) == row['sha256']
    z = zipfile.ZipFile(io.BytesIO(body))
    assert z.testzip() is None
    old_native = json.loads(z.read('NATIVE116.json'))
    assert old_native['actual_source'] == custody['actual_source'] and old_native['host'] == system
    kernels = work / 'science122-retained-kernel116-cache-v1'
    kernels.mkdir()
    records = {}
    for opt in ['O0', 'O2']:
        for name in ['day-abort116.exe' if system == 'Windows' else 'day-abort116', 'adapter116.f90', 'main116.f90']:
            member = f'work/science116-abort-kernel-{opt}-v1/{name}'
            b = z.read(member)
            target = kernels / f'products/{opt}/{name}'
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b)
            if system != 'Windows' and b[:4] == b'\x7fELF':
                target.chmod(target.stat().st_mode | 0o111)
            records[target.relative_to(kernels).as_posix()] = dict(sha256=H(b), bytes=len(b), retained=pin,
                archive_logical=logical, member=member, actual_producer=custody['actual_source'])
    b = z.read('work/science116-protocol-raw-v1/PROTOCOL116.json')
    target = kernels / 'raw/PROTOCOL116.json'
    target.parent.mkdir()
    target.write_bytes(b)
    records['raw/PROTOCOL116.json'] = dict(sha256=H(b), bytes=len(b), retained=pin,
        archive_logical=logical, member='work/science116-protocol-raw-v1/PROTOCOL116.json')
    kernel_material = dict(retained=pin, files=records, compiler_executions=0, model_executions=0)
    (kernels / 'MATERIALIZATION122.json').write_text(json.dumps(kernel_material, indent=2) + '\n')
    return read, dict(original112=material, original116=kernel_material)


def main(output, preflight=False):
    assert output.is_dir() and not list(output.iterdir())
    actor, selection = scope()
    system = 'Windows' if os.name == 'nt' else 'Ubuntu'
    q = dict(actual_source=actor, baseline=BASE, host=system,
        status='NATIVE122_SOURCE_PREFLIGHT_PASS_NO_MODEL_OR_COMPILER',
        old_physics_compiles=0, original_full_periods_reexecuted=0,
        whole_SWAP_energy_qualified=False, all_legacy_private_heap_qualified=False,
        excluded_pair_actual_selections=0)
    def save():
        (output / 'NATIVE122.json').write_text(json.dumps(q, indent=2) + '\n')
    save()
    if preflight:
        print(q['status'])
        return q
    try:
        work = output / 'work'
        work.mkdir()
        read, q['reused_original_inputs'] = prepare(work, system)
        save()
        seam = work / 'science122-runtime-seam-raw-v1'
        seam.mkdir()
        q['runtime_seam'] = runtime(work / 'science121-retained-energy112-cache-v1', seam)
        application_raw = work / 'science122-original-application-raw-v1'
        application_raw.mkdir()
        q['application'] = {}
        for opt in ['O0', 'O2']:
            for mode in ['preparation', 'publication']:
                q['application'][mode + '-' + opt] = application(work, application_raw, opt, mode)
                save()
        q['independent_energy_and_native'] = inspect(work, application_raw, output / 'INDEPENDENT_APPLICATION122.json', original_read=read)
        q['fresh_cold'] = cold(work, application_raw, original_read=read)
        builds = {opt: work / ('science122-publisher-' + opt + '-v1') for opt in ['O0', 'O2']}
        for path in builds.values():
            path.mkdir()
        faults = work / 'science122-publisher-faults-raw-v1'
        faults.mkdir()
        q['actual_publisher_faults'] = publisher_faults(work, faults, builds)
        assert scope()[0] == actor
        q.update(status='NATIVE122_ORIGINAL_PRECOMMIT_NATIVE_ABORT_ACCEPTED_PUBLICATION_RETRY_COLD_AND_COMPLETE_DECLARED_ENERGY_PASS',
            actual_original_worker_children=8, actual_new_kernel_children=6,
            actual_changed_model_day_trials=8, accepted_changed_suffix_days=6,
            actual_original_thermal_prefixes=q['independent_energy_and_native']['actual_original_thermal_prefixes'] + q['fresh_cold']['thermal_prefixes'],
            new_physical_units_compiled=0, C_publisher_test_compiles=2)
        save()
        print(q['status'])
        return q
    except BaseException:
        q.update(status='NATIVE122_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED', exception=traceback.format_exc())
        save()
        raise


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--preflight-only', action='store_true')
    a = p.parse_args()
    a.output.mkdir(exist_ok=True)
    main(a.output.resolve(), a.preflight_only)
