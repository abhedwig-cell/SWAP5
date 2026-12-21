"""Exact bounded ARCH15 source successor; no old owner or HEAD projection.

This verifies the qualified postimage, restores only the explicitly changed
source entries in memory, and lets the existing complete owner chain check all
other source/input/evidence. Physical qualification remains separate.
"""

BASE = '2478f7a770519604740b775ba6b7552ca31294d7'
IMPLEMENTATION = '8418047fdd6d272e7c98a1318c8a6a913ddfd27c'
MODIFIED = {
    'src/runtime/mod_fmr_parallel_worker_pool.f90',
    'src/runtime/mod_fmr_parallel_root_uptake_pool.f90',
    'src/adapter/mod_wofost_crop_native_codec.f90',
    'src/adapter/mod_crop_soil_n_joint_restart_file.f90',
    'tests/support/augment_bartholomeus_backend_sources.py',
    'tests/fpe/run_fpe_multi01_p0_scaling.sh',
}
NEW = {
    'src/runtime/mod_fmr_parallel_pool_publication.f90',
    '.github/workflows/architecture-biology-recovery15.yml',
    '.github/workflows/architecture-generic-closure15.yml',
    'integration/architecture-modularity01/crop15_codec_driver.F90',
}
# Filled with the actual retained production drivers and recovery recipe before
# qualification. These are source locks, never PASS declarations.
QUALIFICATION = {
    'integration/architecture-modularity01/worker15_prepare.py',
    'integration/architecture-modularity01/worker15_run.py',
    'integration/architecture-modularity01/crop15_codec_qualification.py',
    'integration/architecture-modularity01/crop15_joint_prepare.py',
    'integration/architecture-modularity01/crop15_joint_qualification.py',
    'integration/architecture-modularity01/recover_linux_biology15.py',
    'integration/architecture-modularity01/recover_cancelled_biology15.py',
    'integration/architecture-modularity01/test_recover_cancelled_biology15.py',
    'integration/architecture-modularity01/BIOLOGY14_CANCELLED_O0_API.json',
    'integration/architecture-modularity01/BIOLOGY14_CANCELLED_O0_ORIGINAL.zip',
}


def inverse(now, read, tree, entry, git):
    baseline, accepted = tree(BASE), tree(IMPLEMENTATION)
    current = dict(now)
    restored = {}
    for path in sorted(MODIFIED | NEW | QUALIFICATION):
        body = read(path)
        assert current.get(path) == accepted[path] == entry(body), (
            'Changed ARCH15 implementation or qualification recipe', path)
        if path in MODIFIED:
            restored[path] = git('show', BASE + ':' + path)
            assert entry(restored[path]) == baseline[path]
            current[path] = baseline[path]
        elif path in NEW:
            assert path not in baseline, ('Unexpected existing ARCH15 path', path)
            del current[path]
    original_read = read
    return current, lambda path: restored[path] if path in restored else original_read(path)
