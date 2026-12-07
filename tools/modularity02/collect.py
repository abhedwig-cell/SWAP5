"""Preserve original raw outcomes once, with complete member readback.

Run only after terminal trajectories/core/codec results. Failed probes are kept.
No original producer, BUILD, evidence receipt or raw file is rewritten.
"""
import argparse
import copy
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path
from reuse import sha, eligible

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'integration/modularity-qualification02'


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work-root', type=Path, required=True)
    a = p.parse_args()
    w = a.work_root
    observations = json.loads((w/'composition-work/INDEPENDENT_OBSERVATIONS.json').read_text())
    results = {}
    for opt in ('O0', 'O2'):
        results[opt] = {}
        for proof in ('tillage', 'crop'):
            name = 'tillage-O0-v2' if proof == 'tillage' and opt == 'O0' else proof+'-'+opt
            q = json.loads((w/'composition-work'/name/'RESULT.json').read_text())
            assert q['status'] == 'BOUNDED_COMPOSITION_AND_NEGATIVE_CONTROLS_PASS'
            results[opt][proof] = q
        for name in ('standard-core', 'codec'):
            q = json.loads((w/f'composition-{opt}'/name/'RESULTS.json').read_text())
            assert q['status'] == 'PASS'
            results[opt][name] = q
    record = results['O0']['standard-core']['record']
    source = lambda paths: {p: dict(path=str(ROOT/p), sha256=sha(ROOT/p)) for p in paths}
    driver = 'tests/fpm/test_ppa_wu05_perch20_transaction_continuation.f90'
    envpath = w/'composition-work/CORE_ENVIRONMENT.json'
    write(envpath, record['compiler_identity'])
    toolchain = {}
    for name, value in record['compiler_identity'].items():
        if isinstance(value, dict) and 'path' in value:
            toolchain[name] = dict(path=value['path'], sha256=sha(value['path']))
    toolchain['launcher'] = dict(path=record['compiler_identity']['launcher'],
                                sha256=record['compiler_identity']['launcher_sha256'])
    core = w/'composition-O0/standard-core'
    executable = next(core.glob('build-*/test.exe'))
    original_result = core/'RESULTS.json'
    old = dict(status='PASS', candidate=results['O0']['tillage']['source_commit'],
               claim='Canonical four-node standard core accepted-state/reject/replay/persistence contracts only',
               domain='Fixture in unchanged PERCH20 driver, disabled and active sorptivity exchange; no covered-layer claim',
               state_schema='B110 physical/macropore seven-field plus reduction continuation',
               numerical_policy='Unchanged policy/tolerances in exact driver',
               event_timing='1e-3-day request, tenth-step reduction recovery', flags=record['flags'],
               authority='Existing PERCH20 test assertions, not a new admission authority',
               closure_review='EXPLICIT_COMPLETE_FOR_NAMED_CLAIM',
               artifacts={
                   'source': source([p for p in record['inputs'] if p.startswith('src/')]),
                   'caller': source(['src/runtime/mod_macropore_single_column_runtime.f90',
                                     'src/runtime/mod_fmr_serialized_reference_backend.f90']),
                   'contract': source(['src/solver/mod_soil_water_solver_contract.f90']),
                   'input': source([driver, 'tests/fsi/fsi04_real_headcalc_stubs.f90']),
                   'test': source([driver]), 'oracle': source([driver]),
                   'object': {p: dict(path=str(core/p), sha256=d) for p,d in record['artifact_sha256'].items()},
                   'executable': {'actual': dict(path=str(executable), sha256=sha(executable))},
                   'toolchain': toolchain,
                   'environment': {'actual': dict(path=str(envpath), sha256=sha(envpath))},
                   'evidence': {'original_results': dict(path=str(original_result), sha256=sha(original_result))},
               })
    current = copy.deepcopy(old)
    current['candidate'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    # Bind the original test actor to its own recorded closure, not to the unrelated
    # A producer's candidate. This records the actual persisted C source boundary.
    old['candidate'] = subprocess.check_output(['git', 'rev-parse', 'd3008089e0'], cwd=ROOT, text=True).strip()
    reuse = eligible(old, current)
    write(w/'composition-work/REUSE_PRIOR.json', old)
    write(w/'composition-work/REUSE_CURRENT.json', current)
    write(OUT/'REUSE_RESULT.json', reuse)
    write(OUT/'RESULTS.json', dict(status='BOUNDED_A_B_STANDARD_C_PASS_WITH_COVERED_C_COUNTEREXAMPLE',
          results=results, observations=observations,
          failed_probes=['composition-work/tillage-O0/RESULT.json', 'composition-O0/core/FAILED.json'],
          limits=['No whole heat PDE/energy qualification', 'No WOFOST biomass qualification in B185',
                  'No universal internal donor rollback', 'Covered-layer macro driver failed; preserved separately']))
    archive = OUT/'RAW_EVIDENCE.zip'
    members = {}
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name in ('composition-work', 'composition-O0', 'composition-O2'):
            for path in sorted((w/name).rglob('*')):
                if path.is_file():
                    key=path.relative_to(w).as_posix()
                    raw=path.read_bytes()
                    members[key]=hashlib.sha256(raw).hexdigest()
                    z.writestr(key,raw)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert set(z.namelist()) == set(members)
        for name,digest in members.items():
            assert hashlib.sha256(z.read(name)).hexdigest() == digest, name
    write(OUT/'RAW_EVIDENCE.json', dict(archive=archive.name, sha256=sha(archive),
          bytes=archive.stat().st_size, original_work_root=str(w), members=members,
          readback='CRC_AND_ALL_MEMBER_SHA256_PASS', producer_roles_rebound=False,
          recovery='Extract member names under original work root, or relocate artifact paths preserving logical names/hashes. Installed toolchain must independently match recorded bytes.'))
    print(json.dumps(dict(raw_members=len(members), bytes=archive.stat().st_size,
                          archive_sha256=sha(archive), reuse=reuse['status'])))


if __name__ == '__main__':
    main()
