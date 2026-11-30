"""Own corrected original TSPACK and inherit the real admitted M16 evidence.

All source observers run at their actual HEAD. No prior owner is executed with
a projected HEAD, namespace, filesystem or rewritten producer identity.
"""
import hashlib
import json
import re
from contextlib import ExitStack
from pathlib import Path
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from historical_tspack_source_inverse import R, PARENT, SCIENTIFIC, git, audit as inverse
from historical_tspack_archive_science import audit as windows
from historical_tspack_portable_archive import audit as ubuntu
from closed_default_calendar_source_custody import tree, actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files, materialized
from ci_checkout_scope07_inherited_custody import original_git_payload

SEALED='012b474e0c00000000000000000000000000000000'
PREFIX = 'integration/f-ci/nomacro-complete01/'
SELF = 'tests/nomacro_drainage/historical_tspack_verify.py'
SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def data_source():
    return GitArchiveSource(R, git('rev-parse', 'HEAD').decode().strip())


def source():
    head = git('rev-parse', 'HEAD')
    assert not git('status', '--porcelain=v1', '--untracked-files=all')
    current, frozen = tree('HEAD'), tree(SEALED)
    assert current.keys() == frozen.keys(), 'Current frozen source inventory differs'
    tracked = tracked_working_files()
    metadata = {PREFIX+'STATUS.json', PREFIX+'GAP_MATRIX.json'}
    pending = []; observed = 0
    for path, (mode, kind, digest) in current.items():
        assert mode != '120000' and kind == 'blob'
        assert tracked[path][1:] == (mode, digest), 'Changed actual index: ' + path
        if path not in metadata | {SELF}:
            assert current[path] == frozen[path], 'Changed actual frozen dependency: ' + path
        if not materialized(path, tracked):
            continue
        raw = (R/path).read_bytes()
        actual_blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        if actual_blob != digest:
            pending.append((path, digest, SHA(raw)))
        observed += 1
    pattern = br"(?m)^SEALED='[0-9a-f]{40}'$"
    after, n = re.subn(pattern, b"SEALED='SOURCE_ANCHOR'", git('show', 'HEAD:'+SELF))
    before, m = re.subn(pattern, b"SEALED='SOURCE_ANCHOR'", git('show', SEALED+':'+SELF))
    assert n == m == 1 and after == before, 'Changed source-owner body'
    eols, commands = actual_eol_inventory([p for p, _, _ in pending])
    for path, digest, original in pending:
        raw = (R/path).read_bytes()
        assert SHA(raw) == original
        original_git_payload(raw, path, digest, eols)
    result = inverse()
    assert git('rev-parse', 'HEAD') == head and tracked_working_files() == tracked
    return dict(actual_head=head.decode().strip(), source_anchor=SEALED,
                materialized_working_files_checked=observed, actual_Git_eol_batch_commands=commands,
                physical_source_inverse=result, projected_identity=False)


def parent_admission():
    data = data_source()
    name = 'CLOSED_JOINT_HISTORY_STATE16_MERGE_RECEIPT_V1.json'
    raw = (data/name).read_bytes()
    # The first receipt was recorded after M16: exact frozen bytes bind it here.
    assert raw == git('show', '4ca707467329a289f6c83e07e7fe407368ec0d89:'+PREFIX+name)
    receipt = json.loads(raw)
    assert receipt['actual_merge'] == PARENT and receipt['canonical_admission'] is True
    assert receipt['coadmission']['contexts'] == 1068
    assert git('rev-parse', PARENT+'^{tree}').decode().strip() == receipt['whole_tree']
    assert git('show', '-s', '--format=%P', PARENT).decode().split() == receipt['ordered_parents']
    with ExitStack() as stack:
        store = Archive(data, 'CLOSED_JOINT_HISTORY_STATE16_ADMISSION_RAW_V1', stack)
        assert store.record['sha256'] == receipt['admission_archive_sha256'] == '4d8e66f7cc3996da651fb024625dadea43edfff29eece7703e7d08c3570b8683'
        for member in store.names:
            store.get(member)
        observations = []
        for role in ['PUBLIC', 'PUBLICATION']:
            stem = 'CLOSED_JOINT_HISTORY_STATE16_ACTUAL_MERGE1_'+role+'_V1'
            q = json.loads(store.get(stem+'.json'))
            assert q['returncode'] == 0 and q['error'] is None
            assert q['before']['head'] == PARENT and q['before']['tree'] == receipt['whole_tree']
            assert not store.get(stem+'.stderr.txt')
            out = store.get(stem+'.stdout.txt')
            stated = store.record['actual_public_observations'][stem]
            assert len(out) == stated['stdout_bytes'] and SHA(out) == stated['stdout_sha256']
            observations.append(dict(role=role, actual_head=PARENT, stdout_sha256=SHA(out)))
        return dict(admitted_parent=PARENT, actual_original_public_observations=observations,
                    admission_archive_sha256=store.record['sha256'],
                    scientific_producers_rebound=False, periods_replayed=False,
                    inherited_admitted_contexts=1068)


def custody():
    with ExitStack() as stack:
        store = Archive(data_source(), 'HISTORICAL_TSPACK_STATE18_ORIGINAL_CI_AND_CONTROLS_RAW_V1', stack)
        assert store.record['sha256'] == 'dc1243ec6959cddffabd2cf7407e29f551733b4ac7cec9471606f8662f2c9eed'
        for member in store.names:
            store.get(member)
        q = json.loads(store.get('original-ci/HISTORICAL_TSPACK_STATE18_ORIGINAL_PORTABLE_CI_CUSTODY_V1.json'))
        assert len(q['runs']) == 1 and len(q['jobs']) == len(q['artifacts']) == 2
        assert q['runs'][0]['run_id'] == 46386585194 and q['runs'][0]['conclusion'] == 'success'
        for job in q['jobs']:
            log = store.get('original-ci/'+job['log'])
            assert len(log) == job['bytes'] and SHA(log) == job['sha256']
            assert job['actual_scientific_producer'] == q['actual_scientific_producer'] == 'a876490545d53709dc3c995d353436515f99f051'
        controls = json.loads(store.get('actual-reuse-controls/RESULT.json'))
        assert controls['original_build_unchanged'] and controls['actual_clone_positive']
        assert len(controls['controls']) == 6
        for item in controls['controls']:
            if item['role'] != 'inactive_table':
                assert SHA(store.get('actual-reuse-controls/'+item['role']+'-BUILD.json')) == item['mutated_BUILD_sha256']
            assert item['refusal'] and item['model_executions'] == 0
        return dict(original_official_run=46386585194, original_successful_jobs=2,
                    actual_reuse_refusals=6, raw_sha256=store.record['sha256'])


def guard_previous_source():
    source(); parent_admission(); custody()
    return True


def publication_dependencies_unchanged():
    return guard_previous_source()


def strip_current_evidence(text):
    from closed_joint_history_calendar_verify import strip_current_evidence as previous_strip
    return previous_strip(text)


def verify():
    current = source(); parent = parent_admission(); logs = custody()
    revision = current['actual_head']
    local = windows(revision); portable = ubuntu(revision)
    assert (local['primary_days'], portable['primary_days']) == (4384, 4384)
    assert (local['exact_cold_windows'], portable['exact_cold_windows']) == (16, 16)
    return dict(status='BOUNDED_CORRECTED_ORIGINAL_TSPACK_SOURCE_RAW_NATIVE_AND_INHERITED_ADMISSION_PASS',
                actual_current_source=current, inherited_real_canonical=parent,
                actual_original_CI_custody=logs, Windows=local, Ubuntu=portable,
                new_primary_days=8768, new_exact_cold_windows=32,
                original_default_censor_and_failures_preserved=True,
                new_policy='original-tspack-optional-and-workspace-corrected-v1',
                old_BUILD_identity_rebound=False, inherited_numerical_tolerances_changed=False,
                inactive_tillage_component_frontend_admission=False,
                canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',
                functional_completion='PARTIAL', whole_scientific_equivalence='NOT_QUALIFIED',
                global_family_and_gap_counts='UNKNOWN', RC3_changed=False,
                compiler_executions=0, model_executions=0)


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
