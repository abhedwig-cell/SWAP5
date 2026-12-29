"""Literal canonical inheritance and finite pinned ARCH15 source exceptions.

The entrypoint is the explicitly reviewed trust boundary. Its exception owner is
independently authenticated before code execution; historical inverse facts are
retained in Git, not re-executed or presented as current inverse operations.
"""
import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess
import types

R = Path(__file__).resolve().parents[2]
# Live compatibility constants used by the existing FSI35 successor.
BASE = 'd56aaaaf513f9dc060477ff4697043370e2e30f0'
IMPLEMENTATION = '0155d659b9afc81500f3dfbd2bafbe328cf33843'
INTERFACE_IMPLEMENTATION = '4cc17af3a53d37d15c0a2fcec6f12b632b085fba'
PREFIX = 'integration/architecture-modularity01/'
SHARED_INTERFACE_PATHS = {
    'src/legacy/b1_10_port/headcalc.f90',
    'src/adapter/mod_reference_richards_legacy_binding.f90',
    'src/adapter/mod_b110_production_soil_water_task2.f90',
    'src/solver/mod_soil_water_solver_contract.f90',
    'src/solver/mod_reference_richards_workspace.f90',
}
PRODUCTION = SHARED_INTERFACE_PATHS | {'src/runtime/mod_fmr_serialized_reference_backend.f90'}
OWNER = PREFIX + 'closure_scope15.py'
CONTROL_TEST = PREFIX + 'test_literal_scope15.py'
OWNER_COMMIT = '2d00b6083b35526c200c933b5164c7ec6b510a98'
OWNER_ENTRY = '100644 blob 63f73d165c04854d5c79c310ba235d8402278a73'
CONTROL_TEST_ENTRY = '100644 blob c4db9ee3f08dc5818f5ad49bf744d1fe88922dc4'
OWNER_SHA256 = 'fdadf806eeb46b3529d95c889e1ed379493f92fa653b4006ad9d6a585795b4cd'


def git(*args):
    # Only immutable full-SHA tree/blob reads are reusable in this process.
    # HEAD, status, replace refs and every other live query remain fresh.
    if (args[0] == 'show' and re.fullmatch(r'[0-9a-f]{40}:.+', args[1])) or (
            args[:3] == ('ls-tree', '-r', '-z') and re.fullmatch(r'[0-9a-f]{40}', args[3])):
        return immutable_read(*args)
    return subprocess.check_output(['git', *args], cwd=R)

@lru_cache(maxsize=256)
def immutable_read(*args):
    return subprocess.check_output(['git', *args], cwd=R)

@lru_cache(maxsize=32)
def require_commit(ref):
    # Dispatch checkouts can be shallower than the architecture ancestry.
    # Resolve only the exact pinned commit, never a moving branch/tag or a
    # shortened object name whose meaning depends on local object inventory.
    assert re.fullmatch(r'[0-9a-f]{40}', ref), ('Unresolved source authority', ref)
    present = subprocess.run(['git','cat-file','-e',ref+'^{commit}'],cwd=R,
                             stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    if present.returncode:
        subprocess.run(['git','fetch','--filter=blob:none','--depth=1','origin',ref],cwd=R,check=True)

def tree(ref):
    require_commit(ref)
    # New mutable mapping on every call: negative controls never mutate a
    # cached reference tree or one another's candidate mapping.
    return {path.decode(): entry.decode() for row in git('ls-tree', '-r', '-z', ref).split(b'\0')
            if row for entry, path in [row.split(b'\t', 1)]}

def entry(body):
    return '100644 blob ' + hashlib.sha1(b'blob ' + str(len(body)).encode() + b'\0' + body).hexdigest()

def qualified_ref(path):
    return INTERFACE_IMPLEMENTATION if path in SHARED_INTERFACE_PATHS else IMPLEMENTATION

def headcalc_arguments(body):
    match = re.search(rb'(?mi)^\s*subroutine\s+headcalc\s*\((.*?)\)', body, re.S)
    assert match, 'Missing HeadCalc interface header'
    return [word.strip().lower() for word in match[1].replace(b'&', b'').replace(b'\n', b'').split(b',')]

def headcalc_characteristics(body):
    start = re.search(rb'(?mi)^\s*subroutine\s+headcalc\s*\(', body)
    assert start
    end = re.search(rb'(?mi)^\s*end\s+subroutine\s+headcalc', body[start.end():])
    assert end
    body = body[start.start():start.end() + end.start()]
    names = headcalc_arguments(body)
    result = {}
    for match in re.finditer(rb'(?mi)^[ \t]*(type\([^\n]+?\)|real\(\d+\))([^\n]*?)::([^\n!]+)', body):
        dtype, attributes, declared = match.groups()
        for word in declared.split(b','):
            name = word.strip().lower()
            if name not in names:
                continue
            item = (re.sub(rb'\s+', b'', dtype).lower(),
                    tuple(sorted(re.sub(rb'\s+', b'', attributes).lower().strip(b',').split(b','))))
            assert name not in result, ('Ambiguous HeadCalc dummy declaration', name)
            result[name] = item
    assert set(result) == set(names), 'Unparsed/missing HeadCalc dummy characteristic'
    return result

def load_exception_owner(read):
    require_commit(OWNER_COMMIT)
    body = git('show', OWNER_COMMIT + ':' + OWNER)
    assert hashlib.sha256(body).hexdigest() == OWNER_SHA256, 'Changed pinned exception owner bytes'
    assert entry(body) == OWNER_ENTRY, 'Changed pinned exception owner object'
    assert entry(read(OWNER)) == OWNER_ENTRY, 'Unreviewed current exception owner'
    owner = types.ModuleType('independently_pinned_arch15_exception_owner')
    owner.__file__ = str(R / OWNER)
    exec(compile(body, owner.__file__, 'exec'), owner.__dict__)
    return owner


def validate(now, read):
    owner = load_exception_owner(read)
    proof = owner.validate(now, read, tree, entry, git,
                           {OWNER: OWNER_ENTRY, CONTROL_TEST: CONTROL_TEST_ENTRY})
    actual_path = 'src/legacy/b1_10_port/headcalc.f90'
    bound_path = 'src/adapter/mod_reference_richards_legacy_binding.f90'
    task_path = 'src/adapter/mod_b110_production_soil_water_task2.f90'
    actual, bound, task2 = (read(p) for p in (actual_path, bound_path, task_path))
    for path, body in ((actual_path, actual), (bound_path, bound), (task_path, task2)):
        assert entry(body) == now[path], ('HeadCalc ABI reader/tree mismatch', path)
    assert headcalc_arguments(actual) == headcalc_arguments(bound), 'HeadCalc external ABI drift'
    assert headcalc_characteristics(actual) == headcalc_characteristics(bound), 'HeadCalc dummy characteristic drift'
    assert not re.search(rb'(?mi)^\s*subroutine\s+headcalc\s*\(', task2), 'Duplicate HeadCalc interface'
    assert b'reference_richards_legacy_workspace_t, headcalc' in task2
    status = json.loads(read(PREFIX + 'STATUS.json'))
    assert status['no_new_release_or_tag'] is True and status['canonical_base'] == BASE
    assert status['canonical_successors_reconciled'] == 128
    return {
        'status': 'LITERAL_CANONICAL_INHERITANCE_AND_EXACT_ARCH15_SOURCE_BOUND',
        'proof_method': 'literal_canonical_tree_plus_exact15_postimage',
        'baseline': proof['canonical_baseline'], 'baseline_tree': proof['canonical_tree'],
        'canonical_baseline_entries_literal': proof['canonical_entries'],
        'historical_inverse_reexecuted': False,
        'inherited_baseline_acceptance': {
            'receipt': proof['baseline_acceptance_receipt'],
            'candidate': proof['accepted_candidate'],
            'candidate_ci_successes': proof['accepted_candidate_ci_successes'],
            'candidate_and_merge_tree_equal': True,
            'direct_canonical_merge_execution_claim': False},
        'qualified_implementation': IMPLEMENTATION,
        'shared_interface_implementation': INTERFACE_IMPLEMENTATION,
        'production_changes': sorted(PRODUCTION),
        'shared_complete_HeadCalc_ABI': True,
        'all_other_prior_source_inputs_raw_evidence_and_closed_owners_literal': True,
        'immutable_RC1_distribution_and_original_failure_roles_literal': True,
        'old_closed_owner_executed_or_HEAD_projected': False,
        'public_original_donor_unified_solver_claim': False,
        'new_generic_receipt_full_default_application_qualification_claim': False,
        'all_original_private_SAVE_heap_claim': False,
        'full_functional_or_second_field_promotion': False,
        'compiler_calls_by_source_guard': 0, 'model_calls_by_source_guard': 0,
        'canonical_admission_granted_by_this_source_guard': False,
        'closure15_exact_postimage': proof['exact_postimage'],
        'closure15_changed_source': proof['changed_source'],
        'closure15_new_paths': proof['new_paths'],
        'closure15_qualification_recipes_pinned': proof['qualification_recipes_pinned'],
        'independent_exception_owner_commit': OWNER_COMMIT,
        'independent_exception_owner_entry': OWNER_ENTRY,
        'trusted_reviewed_entrypoint': proof['trusted_entrypoint']}


def check():
    assert not git('status', '--porcelain'), 'Dirty source checkout'
    assert not git('for-each-ref', '--format=%(refname)', 'refs/replace'), 'Replacement refs refused'
    head = git('rev-parse', 'HEAD').decode().strip()
    now = tree(head)
    return {**validate(now, lambda p: git('show', head + ':' + p)),
            'actual_head': head, 'actual_tree': git('rev-parse', 'HEAD^{tree}').decode().strip()}

DEPENDENCY16='4bbb3962eca3918bc0ace509a92831c52436ee42'
FROZEN15_SHA256='2aa2b42cc7cb33ea9777c9284f82c2120c769d862ddab893611b0d7e162121d4'
OWNER16=PREFIX+'closure_scope16.py'
TEST16=PREFIX+'test_literal_scope16.py'
# Root pins these independently after committing the reviewed owner and tests.
OWNER16_COMMIT='2a33e4cd1a9f3fa15d91b2e27a534e55eee5b528'
OWNER16_ENTRY='100644 blob 8c7b4805ada0e72244eba1bf086dd81fdb332e89'
OWNER16_SHA256='14ba5407dc960ecd0f091500c211ab079b62e909e7c207c621163973a4490cc1'
TEST16_ENTRY='100644 blob 22b8a5a9a078e51a8ccc5bd2957b9e4344588c2f'

@lru_cache(maxsize=1)
def load_frozen15():
    require_commit(DEPENDENCY16)
    body=git('show',DEPENDENCY16+':'+PREFIX+'verify_scope.py')
    assert hashlib.sha256(body).hexdigest()==FROZEN15_SHA256,'Changed frozen15 guard'
    module=types.ModuleType('actual_frozen15_guard')
    module.__file__=str(R/PREFIX/'verify_scope.py')
    exec(compile(body,module.__file__,'exec'),module.__dict__)
    return module

def load_exception_owner16(read):
    assert re.fullmatch(r'[0-9a-f]{40}',OWNER16_COMMIT),'Unpinned16 owner'
    require_commit(OWNER16_COMMIT)
    body=git('show',OWNER16_COMMIT+':'+OWNER16)
    assert hashlib.sha256(body).hexdigest()==OWNER16_SHA256,'Changed pinned16 owner bytes'
    assert entry(body)==OWNER16_ENTRY,'Changed pinned16 owner object'
    assert entry(read(OWNER16))==OWNER16_ENTRY,'Unreviewed current16 owner'
    module=types.ModuleType('independently_pinned16_owner')
    module.__file__=str(R/OWNER16)
    exec(compile(body,module.__file__,'exec'),module.__dict__)
    return module

def validate16(now,read):
    owner=load_exception_owner16(read)
    legacy=load_frozen15()
    old_owner=legacy.load_exception_owner(lambda p:git('show',DEPENDENCY16+':'+p))
    operational=old_owner.MODIFIED|old_owner.NEW|old_owner.QUALIFICATION|{
        legacy.OWNER,legacy.CONTROL_TEST,PREFIX+'STATUS.json',
        'src/legacy/b1_10_port/headcalc.f90',
        'src/adapter/mod_reference_richards_legacy_binding.f90',
        'src/adapter/mod_b110_production_soil_water_task2.f90'}
    # Authenticate live bytes where the immutable15 object is inherited unchanged.
    def inherited(historical_tree, historical_read):
        return legacy.validate(historical_tree, lambda p:
            read(p) if p in historical_tree and historical_tree[p] == now.get(p)
            else historical_read(p))
    return owner.validate(now,read,tree,entry,git,
                          {OWNER16:OWNER16_ENTRY,TEST16:TEST16_ENTRY},inherited,operational)

# Explicit historical API. Its check reads the real current HEAD, so calling it
# on a16 tree correctly refuses; actual immutable15 controls use its validate.
validate15=validate
def check15():
    return load_frozen15().check()

def check16():
    assert not git('status','--porcelain'),'Dirty source checkout'
    assert not git('for-each-ref','--format=%(refname)','refs/replace'),'Replacement refs refused'
    head=git('rev-parse','HEAD').decode().strip()
    proof=validate16(tree(head),lambda p:git('show',head+':'+p))
    return {**proof,'actual_head':head,'actual_tree':git('rev-parse','HEAD^{tree}').decode().strip()}

# Current live entrypoint; validate/check15 remain available for explicit actual
# immutable15 controls. No fake HEAD, rewritten reader or inverse chain exists.
check=check16
validate=validate16

# MOD27: independent ordinary-project build successor. No Biology14 source,
# macro state/solver or numerical criteria may enter this finite composition.
BUILDER27_BASE = 'a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5'
BUILDER27_ACTOR = '9a64ac78e97bdbf9a46cd1b743d58268e3bf113b'
BUILDER27_PATH = 'tools/solute/build_project.py'
BUILDER27_POSTIMAGE = '100644 blob 992fd3252160231b62b81b9728a1b39e9e54a017'
BUILDER27_ENTRY = PREFIX + 'verify_scope.py'
BUILDER27_PERF = {
    'tests/performance/perf01_canonical_bridge15.py': '100644 blob e3bea5c3d27e254b40b349e7b2997d3068fd7726',
    'tests/performance/PERF01_MOD27_EVIDENCE.tar.xz': '100644 blob 9fb16e4bced864843fde8aa1415448fbf4242fea',
}

def validate_builder27(now, read):
    baseline, actor = tree(BUILDER27_BASE), tree(BUILDER27_ACTOR)
    assert set(actor) == set(baseline), 'Builder actor changes tree inventory'
    assert {p for p in baseline if actor[p] != baseline[p]} == {BUILDER27_PATH}, 'Builder actor includes unrelated changes'
    assert actor[BUILDER27_PATH] == BUILDER27_POSTIMAGE
    expected = dict(actor)
    assert 'tests/performance/PERF01_MOD27_EVIDENCE.tar.xz' not in expected
    expected.update(BUILDER27_PERF)
    assert set(now) == set(expected), ('Unreviewed builder successor inventory', sorted(set(now) ^ set(expected)))
    for path, prior in expected.items():
        if path == BUILDER27_ENTRY:
            assert now[path].startswith('100644 blob '), 'Invalid current entrypoint mode'
        else:
            assert now[path] == prior, ('Unreviewed builder successor blob', path)
    for path in (BUILDER27_PATH, BUILDER27_ENTRY, *BUILDER27_PERF):
        assert entry(read(path)) == now[path], ('Builder successor reader/tree mismatch', path)
    # Execute the existing finite16 contract on its actual canonical tree,
    # reading current bytes wherever objects are identical. In particular this
    # never substitutes the old builder for the current builder's own check.
    inherited = validate16(baseline, lambda p:
        read(p) if baseline[p] == now.get(p) else git('show', BUILDER27_BASE + ':' + p))
    assert inherited['proof_method'] == 'literal_candidate15_tree_plus_exact16_postimage'
    return dict(status='LITERAL_CANONICAL16_AND_INDEPENDENT_BUILDER27_SOURCE_BOUND',
                proof_method='literal_canonical16_plus_exact_independent_builder27',
                canonical_baseline=BUILDER27_BASE, exact_builder_actor=BUILDER27_ACTOR,
                changed_builder27_paths=[BUILDER27_PATH], exact_perf27_control_postimages=BUILDER27_PERF,
                inherited16_proof=inherited,
                historical_inverse_reexecuted=False, HEAD_projected=False,
                compiler_calls_by_source_guard=0, model_calls_by_source_guard=0,
                canonical_admission_granted_by_this_source_guard=False)

def check_builder27():
    assert not git('status','--porcelain'),'Dirty source checkout'
    assert not git('for-each-ref','--format=%(refname)','refs/replace'),'Replacement refs refused'
    head=git('rev-parse','HEAD').decode().strip()
    proof=validate_builder27(tree(head),lambda p:git('show',head+':'+p))
    return {**proof,'actual_head':head,'actual_tree':git('rev-parse','HEAD^{tree}').decode().strip()}

# Explicit historical validate16/check16 remain strict, not current aliases.

# The old builder proof stays executable on its own immutable tree. The new
# executor slice is checked against the actual independently exercised commit.
EXECUTOR28_PARENT = 'cbf6334c1b11badc5c93ec5ef521a05212ec46da'
EXECUTOR28_ACTOR = '32a3f8ea4febdeb2a675b8e83e6fc662e58427eb'
EXECUTOR28_BASE = 'e55615527147237fa39f12148e0f1769272cc913'
EXECUTOR28_PATHS = {
    'app/solute_project/main_water.f90',
    'src/runtime/mod_fmr_macropore_core_profile.f90',
    'src/runtime/mod_fmr_production_application_bootstrap.f90',
    'src/runtime/mod_fmr_serialized_multiswap_runtime.f90',
    'src/runtime/mod_fmr_serialized_reference_backend.f90',
    'src/runtime/mod_macropore_execution_contract.f90',
    'src/runtime/mod_macropore_runtime_policy.f90',
    'src/runtime/mod_macropore_single_column_runtime.f90',
    'tests/fpm/run_ppa_wu05_migmac01_active_e2e.sh',
    'tests/fpm/run_ppa_wu05_migmac01_source_origin_diagnostic.sh',
    'tests/fpm/run_ppa_wu05a8_real_richards.sh',
    'tests/fpm/test_ppa_wu05_migmac01_active_e2e.f90',
    'tests/fpm/test_ppa_wu05_migmac01_corrected_source_diagnostic.f90',
    'tests/fpm/test_ppa_wu05_perch20_transaction_continuation.f90',
    'tests/fpm/test_ppa_wu05a10_fmr_rapid_drain_replay.f90',
    'tests/fpm/test_ppa_wu05a10_fmr_rapid_drain_trial.f90',
    'tests/fpm/test_ppa_wu05a7_real_richards_runtime.f90',
    'tests/fpm/test_ppa_wu05a8_fmr_macropore_trial.f90',
    'tests/fpm/test_ppa_wu05a9_fmr_top_input_replay.f90',
    'tests/fpm/test_ppa_wu05a9_fmr_top_input_trial.f90',
    'tests/macro_core/andelst_bootstrap_probe.inc',
    'tests/macro_core/andelst_initial_case.f90',
    'tests/macro_core/priority04_core_case.f90',
    'tests/modularity/run_modular_tests.py',
    'tests/modularity/test_macropore_core_profile_independent.f90',
    'tests/modularity/test_macropore_feedback_selection.py',
    'tests/modularity/test_macropore_runtime_policy_independent.f90',
    'tests/support/augment_bartholomeus_backend_sources.py',
}
EXECUTOR28_PROOF = {
    'tests/performance/perf01_canonical_bridge15.py': '100644 blob 1fa7ec063b2fb576394844483a2eececdd634270',
    'tests/performance/MOD28_EXECUTOR_EVIDENCE.tar.xz': '100644 blob 13f7ca029306ff337fd2a656a4339b1de74fa389',
}


def validate_executor28(now, read):
    parent = tree(EXECUTOR28_PARENT)
    tested = tree(EXECUTOR28_ACTOR)
    original = tree(EXECUTOR28_BASE)
    changed = {p for p in set(original) | set(tested) if original.get(p) != tested.get(p)}
    assert changed == EXECUTOR28_PATHS, ('Unexpected executor scope', changed ^ EXECUTOR28_PATHS)
    expected = dict(parent)
    for path in EXECUTOR28_PATHS:
        assert original.get(path) == parent.get(path), ('Overlapping changes', path)
        expected[path] = tested[path]
    expected.update(EXECUTOR28_PROOF)
    assert set(now) == set(expected), ('Unreviewed executor inventory', set(now) ^ set(expected))
    assert now[BUILDER27_ENTRY].startswith('100644 blob ')
    for path in expected:
        if path != BUILDER27_ENTRY:
            assert now[path] == expected[path], ('Unexpected executor source', path)
    for path in EXECUTOR28_PATHS | set(EXECUTOR28_PROOF) | {BUILDER27_ENTRY}:
        body = read(path)
        assert now[path].split()[0] in ('100644', '100755')
        assert now[path].split()[1:] == entry(body).split()[1:], ('Reader mismatch', path)
    executor = 'src/runtime/mod_macropore_single_column_runtime.f90'
    anchor = b'  subroutine runtime_execute(self,'
    old = git('show', EXECUTOR28_PARENT + ':' + executor)
    new = read(executor)
    assert old[old.index(anchor):] == new[new.index(anchor):], 'Numerical trial body changed'
    inherited = validate_builder27(parent, lambda p:
        read(p) if parent[p] == now.get(p) else git('show', EXECUTOR28_PARENT + ':' + p))
    return dict(status='INDEPENDENT_EXECUTOR28_SOURCE_BOUND',
                proof_method='literal_builder27_and_exact_executor28',
                executor_actor=EXECUTOR28_ACTOR, inherited27_proof=inherited,
                numerical_trial_body_exact=True, compiler_calls_by_source_guard=0,
                model_calls_by_source_guard=0, canonical_admission_granted_by_this_source_guard=False,
                historical_inverse_reexecuted=False, HEAD_projected=False)


def check_executor28():
    assert not git('status', '--porcelain'), 'Dirty source checkout'
    assert not git('for-each-ref', '--format=%(refname)', 'refs/replace'), 'Replacement refs refused'
    head = git('rev-parse', 'HEAD').decode().strip()
    result = validate_executor28(tree(head), lambda p: git('show', head + ':' + p))
    return {**result, 'actual_head': head, 'actual_tree': git('rev-parse', 'HEAD^{tree}').decode().strip()}


# Only the two ARCH switch drivers and their mutation controls change.
# Keep the original executor check callable against its exact historical tree.
SWITCH29 = {
    PREFIX + 'macro_switch_probe.f90': '100644 blob 56cbf91b5cfe4024a915701cc1e188475a3f9864',
    PREFIX + 'macro_switch_supported.f90': '100644 blob 15bf25061267c446695c9495a5177802eebeca75',
    PREFIX + 'test_scope.py': '100644 blob 9d2a9d291b405cfcd267c0391fe7804e52bee07a',
}


def validate_switch29(now, read):
    parent_ref = 'f01a8e110ba9810e1ca4f972ec889ba3a445c54b'
    parent = tree(parent_ref)
    expected = dict(parent)
    expected.update(SWITCH29)
    assert set(now) == set(parent), 'Unreviewed switch inventory'
    for path in expected:
        if path != BUILDER27_ENTRY:
            assert now[path] == expected[path], ('Unexpected switch source', path)
    for path in (*SWITCH29, BUILDER27_ENTRY):
        assert entry(read(path)) == now[path], ('Switch bytes differ from tree', path)
    prior = validate_executor28(parent, lambda path:
        read(path) if now[path] == parent[path] else git('show', parent_ref + ':' + path))
    return dict(status='SWITCH29_SOURCE_BOUND', executor28=prior, switch_inputs=SWITCH29,
                compiler_calls_by_source_guard=0, model_calls_by_source_guard=0,
                canonical_admission_granted_by_this_source_guard=False)


def check_switch29():
    assert not git('status', '--porcelain'), 'Dirty source checkout'
    assert not git('for-each-ref', '--format=%(refname)', 'refs/replace'), 'Replacement refs refused'
    head = git('rev-parse', 'HEAD').decode().strip()
    result = validate_switch29(tree(head), lambda p: git('show', head + ':' + p))
    return {**result, 'actual_head': head, 'actual_tree': git('rev-parse', 'HEAD^{tree}').decode().strip()}


# The infrastructure-only successor binds each workflow to the pinned
# switch revision. Do not change any original gate, compiler or test command.
CHECKOUT28_PARENT = 'd21fbe11f17735c65431c3a876440c7f8e402004'
CHECKOUT28_TARGETS = {
    '.github/workflows/dataqual15-joint-contact.yml': 1,
    '.github/workflows/f-kt22-current-canonical-qualification.yml': 5,
    '.github/workflows/dataqual15-nonlinear-thermal.yml': 2,
    '.github/workflows/ppa-wu01-production-application-bootstrap.yml': 1,
    '.github/workflows/ppa-low02-time.yml': 2,
    '.github/workflows/swap431-hydraulic-coverage.yml': 1,
    '.github/workflows/f-pe-temporal08.yml': 5,
    '.github/workflows/f-pe-multi04.yml': 5,
    '.github/workflows/f-pe-elastic08.yml': 1,
    '.github/workflows/pub-gc-e7-current-canonical-reconciliation.yml': 1,
    '.github/workflows/f-pe-baltol02.yml': 3,
    '.github/workflows/f-pe-elastic09.yml': 1,
    '.github/workflows/fci79-eb-i25-moving-preservation.yml': 1,
    '.github/workflows/f-pe-approx02.yml': 5,
    '.github/workflows/fci72-eb-i23-moving-preservation.yml': 1,
    '.github/workflows/f-pe-elastic65.yml': 1,
    '.github/workflows/swap431-crop-file-weather-production.yml': 1,
    '.github/workflows/ppa-wu04a-black-evaporation.yml': 1,
    '.github/workflows/ppa-wu02-lower-boundary-envelope.yml': 2,
    '.github/workflows/f-gc44-real-fmr-participant.yml': 1,
    '.github/workflows/swap431-crop-fkt-b110-scientific-successor.yml': 1,
    '.github/workflows/ppa-wu03-common-forcing-adapter.yml': 3,
    '.github/workflows/ppa-micro06-stack-qualification.yml': 1,
    '.github/workflows/f-pe-setup04.yml': 6,
    '.github/workflows/ppa-wu04b-boesten-evaporation.yml': 1,
    '.github/workflows/f-vq116-fgc44-independent.yml': 1,
    '.github/workflows/f-pe-zero-waste01-paired-runtime.yml': 1,
    '.github/workflows/ppa-wu05b-frost-admission.yml': 7,
    '.github/workflows/f-mig431-int12-c.yml': 1,
    '.github/workflows/f-si39-b110-ksatexm.yml': 1,
    '.github/workflows/hupsel-root-accuracy-production.yml': 1,
    '.github/workflows/f-ross12-serialized-production-wiring.yml': 1,
    '.github/workflows/f-ci109r1-fapp09-current-canonical.yml': 1,
    '.github/workflows/f-mig431-int13-rutter.yml': 1,
    '.github/workflows/f-gc44-real-swap-modflow-end-to-end.yml': 1,
    '.github/workflows/fci74-eb-i24-moving-preservation.yml': 1,
    '.github/workflows/swap431-crop-fkt-parameter-identity.yml': 1,
    '.github/workflows/pub-gc-e7-component-domain.yml': 1,
}
CHECKOUT28_OPTIONS = "          filter: blob:none\n          sparse-checkout-cone-mode: false\n          sparse-checkout: |\n            /*\n            !/integration/f-ci/nomacro-complete01/*.zip\n            !/integration/f-ci/nomacro-complete01/*.zip.part[0-9]*\n".encode('ascii')


def validate_checkout28(now, read):
    parent = tree(CHECKOUT28_PARENT)
    assert set(now) == set(parent), 'Checkout repair changes inventory'
    changed = {p for p in parent if parent[p] != now[p]}
    assert changed == set(CHECKOUT28_TARGETS) | {BUILDER27_ENTRY}, 'Unreviewed checkout delta'
    for path, count in CHECKOUT28_TARGETS.items():
        prior = git('show', CHECKOUT28_PARENT + ':' + path)
        def narrow(match):
            return match[1] + (match[2] or b'        with:\n') + CHECKOUT28_OPTIONS
        expected, edits = re.subn(rb'(?m)^(      - uses: actions/checkout@v4\n)(        with:\n)?', narrow, prior)
        assert edits == count and expected == read(path), ('Changed checkout or test recipe', path)
        assert now[path] == entry(expected) and parent[path] == entry(prior), path
    assert now[BUILDER27_ENTRY] == entry(read(BUILDER27_ENTRY))
    inherited = validate_switch29(parent, lambda p:
        read(p) if p not in changed else git('show', CHECKOUT28_PARENT + ':' + p))
    return dict(status='SWITCH29_AND_FILTERED_CHECKOUT_SOURCE_BOUND',
                proof_method='exact_switch29_plus_checkout_only',
                checkout_edits=sum(CHECKOUT28_TARGETS.values()), inherited29_proof=inherited,
                historical_inverse_reexecuted=False, HEAD_projected=False,
                compiler_calls_by_source_guard=0, model_calls_by_source_guard=0,
                canonical_admission_granted_by_this_source_guard=False)


def check_checkout28():
    assert not git('status', '--porcelain'), 'Dirty source checkout'
    assert not git('for-each-ref', '--format=%(refname)', 'refs/replace'), 'Replacement refs refused'
    head = git('rev-parse', 'HEAD').decode().strip()
    result = validate_checkout28(tree(head), lambda p: git('show', head + ':' + p))
    return {**result, 'actual_head': head, 'actual_tree': git('rev-parse', 'HEAD^{tree}').decode().strip()}


# Only CI owner reconciliation and evidence. No model or driver exception.
OWNER28_PARENT = '1f384abf336a2a344b95475b1e1c889df8ee2b24'
OWNER28_PROOF = {
    '.github/workflows/f-mig431-int12-c.yml': '100644 blob 91b73970bb49fe11bd168cf596f3562178b39de1',
    '.github/workflows/ppa-wu04a-black-evaporation.yml': '100644 blob f20e5d10cd9b8b62030169bcf80789a5a4c80c3a',
    '.github/workflows/ppa-wu04b-boesten-evaporation.yml': '100644 blob 0a3c338c19c2da540e5f66861d26e7cb55018ed6',
    'integration/architecture-modularity01/verify_int12c_modular.py': '100644 blob 70e8099c26fea59c902233d8a4cba156c8be5d4a',
    'integration/architecture-modularity01/MOD28_JOINT_GNU14.tar.xz': '100644 blob da9ba7400eab4084fb5b39b7f2420e4c3724133d',
    'tests/fpm/verify_sw431_hyst_b112_bridge.py': '100644 blob 3d1e937c74c81688dfd07877b3a33373ded1ea3f',
}


def validate_owner28(now, read):
    parent = tree(OWNER28_PARENT)
    expected = {**parent, **OWNER28_PROOF}
    assert set(now) == set(expected), 'Unexpected owner reconciliation inventory'
    for path in expected:
        if path != BUILDER27_ENTRY:
            assert now[path] == expected[path], ('Unexpected owner reconciliation delta', path)
    for path in (*OWNER28_PROOF, BUILDER27_ENTRY):
        assert now[path] == entry(read(path)), ('Owner evidence drift', path)
    inherited = validate_checkout28(parent, lambda p:
        read(p) if now.get(p) == parent[p] else git('show', OWNER28_PARENT + ':' + p))
    return dict(status='OWNER28_AND_SWITCH29_SOURCE_BOUND',
                proof_method='exact_checkout28_plus_owner_evidence_only',
                checkout_edits=inherited['checkout_edits'], inherited28_proof=inherited,
                historical_inverse_reexecuted=False, HEAD_projected=False,
                compiler_calls_by_source_guard=0, model_calls_by_source_guard=0,
                canonical_admission_granted_by_this_source_guard=False)


# Keep the hydrostatic proof callable on its original bytes. Only the
# free-drainage probe, its explicit additional CI step and its controls change.
DRAINAGE30 = {
    PREFIX + 'macro_switch_probe.f90': '100644 blob 8ab6ca367fc373c1d032367cc68740aaf9c75e7b',
    PREFIX + 'test_scope.py': '100644 blob 264df0be28704d7b647d755835f9592883fcda09',
    '.github/workflows/architecture-modularity01.yml': '100644 blob 35ba0af56a357fce16b205e5c09392524419f48f',
}


DEP_HELPER28 = 'tests/support/augment_bartholomeus_backend_sources.py'
DEP_HELPER28_ENTRY = '100644 blob 210b086c237857d3aebf7a21f67111c8a93b7943'

LITERAL28 = {
    'tests/fpm/test_ppa_wu05a25_rfm_runtime_orchestrator.f90': '100644 blob 7e3168907d473052b172a0e942f7f5c07da72b39',
    'tests/fpm/run_ppa_wu05a25_rfm_runtime_orchestrator.sh': '100644 blob 891b8e5238d63671705bead24c190d5edf6e93b6',
    'tests/fpm/run_ppa_wu05a25_rfm_node_sorptivity.sh': '100644 blob 75567c5457d5bf6101df57c30baa5c84d83d4d23',
    'tests/fpm/run_ppa_wu05a24_rfm_matrix_source_provider.sh': '100644 blob 194ff80adad0861fcfd6d1a27aa0e8775ede0248',
    'tests/fpm/test_ppa_wu05a20_rfm_optional_state_layout.f90': '100644 blob 72cce7305c9f8b61156039bdeac4b403e726e1bd',
    'tests/fpm/run_ppa_wu05a24_real_richards_split.sh': '100644 blob d3cbb3a063eca223587d885176ff47f84cfa82c7',
    'tests/fpm/run_ppa_wu05a20_rfm_optional_state_layout.sh': '100644 blob b3d56f667f09a1e40ffeed5b1682720d264f487a',
    # WU05 sparse checkout and separate rounding in the A7 comparison builds.
    '.github/workflows/ppa-wu05-perch21-canonical.yml': '100644 blob 3887afd003b14be998da02b248f5bfe6bc87b9af',
    '.github/workflows/ppa-wu05a10-rapid-drain.yml': '100644 blob 475aceff852f0912a673dbb33f380ef3e93e95a9',
    '.github/workflows/ppa-wu05a8-selective-admission.yml': '100644 blob 06f99df235f99c309ce2c166d31f63b5cb2237dc',
    '.github/workflows/ppa-wu05a9-top-input.yml': '100644 blob f82158cd2f4c42288b5d842f730ca6f05b5596da',
    'tests/fpm/run_ppa_wu05a10_rapid_drain.sh': '100644 blob ca3e8a408d49bd45a182bb939b41720cc617d2a4',
    'tests/fpm/run_ppa_wu05a8_real_richards.sh': '100644 blob e2a7d89e93d74ba75d23c8d52f0803b12ed1b0f8',
    'tests/fpm/run_ppa_wu05a9_top_input.sh': '100644 blob 4cd1b58d8dfdca70fc4bf19b6ecceb0055106bbb',
    'tests/fpm/run_ppa_wu05_perch19_reduction_ladder.sh': '100644 blob 1dfdff22b8971737c5a8bc899fcb76af3f621d6d',
    'tests/fpm/run_ppa_wu05_perch20_transaction_continuation.sh': '100644 blob 63c9880e673e3580366bf2a4cebe14a644e0d4ff',
    'tests/performance/perf01_canonical_bridge15.py': '100644 blob e1e767ecb17608258e928b3b511704b21d0e4dfe',
    'tests/performance/MOD28_TRACE_PERF01.tar.xz': '100644 blob 2d6ab1c9363265cf25f7e2b7e153d72d10958d18',
    '.github/workflows/dataqual15-grass-sprint.yml': '100644 blob 828154238edb2ce6a906b5d1f96008001ce2b251',
    '.github/workflows/hupsel-production-diagnostic.yml': '100644 blob e6f9d8eb5f6ac18f51dc48f6dceb2a8a1acf2f25',
    'integration/architecture-modularity01/current_hupsel_writer.py': '100644 blob ef6300fc4f6083ce9b7b3865cba824b3b0806740',
    'integration/architecture-modularity01/replay_thermal_prefix.py': '100644 blob 35e75e553289691468952344b98f1a464a83f232',
    '.github/workflows/f-pe-approx02.yml': '100644 blob fdfe8ba50324fef29b430e339da23b939abd8d84',
    '.github/workflows/f-pe-elastic65.yml': '100644 blob 99aaaa1d14caf27a0ec5d712915258e4f4602090',
    'tests/fpe/run_fpe_elastic65_p2e05_differential.sh': '100644 blob a0084eb8a21590975bf50c811238b4d92091159e',
    'tests/fpe/run_fpe_elastic65_ebi25_differential.sh': '100644 blob c3ffe2d41923a09bf4d1a1f5bc74da1354ff7efa',
    'tests/fpe/run_fpe_elastic09.sh': '100644 blob 7970bbd1c7daf646c1b8a302b9b0f1b17ead2ae4',
    'tests/fpe/run_fpe_elastic08.sh': '100644 blob 9ae02bd0edef7a9ee5401a8d7a3d389560f7be91',
    'tests/fpe/run_fpe_elastic65.sh': '100644 blob a416cbac4c4197fed222c3d35b438304182a7fdd',
    '.github/workflows/dataqual15-joint-contact.yml': '100644 blob 6154716fbf359fe1136e4ba2c2d7f985a74c0be5',
    'tests/fpe/run_fpe_approx02_a2_multistep.sh': '100644 blob 8b3f26bf659db99cccc857857cf18d39dbea9827',
    '.github/workflows/pub-gc-e7-current-canonical-reconciliation.yml': '100644 blob bc8c3f3e07e5e812762fa16ecf4a9fda4ab36138',
    'integration/architecture-modularity01/verify_e7_snapshot.py': '100644 blob d37878ecd4fc981c2d089d86c754fc155028f858',
    'src/runtime/mod_fmr_serialized_reference_backend.f90': '100644 blob 849c66bb0f58b86675fc538c4c3f5dd6949a1d40',
    'integration/architecture-modularity01/MOD28_INT12C_TRACE.tar.xz': '100644 blob 6edc000db111eb50739e2c715efef7aeb0302e8f',
    '.github/workflows/f-kt22-current-canonical-qualification.yml': '100644 blob fa89e51e5d9625c2d698d0df3b11608d37cf29bb',
    'integration/architecture-modularity01/verify_int12c_modular.py': '100644 blob 59501de3491108faa1dad51d2a7488c047acd493',
    'tests/fapp/run_ppa_low02_time_application_admission.sh': '100644 blob 62263cf51642db4d6f2ab6715878ad4d3e616a11',
    'tests/publication/validate_pub_gc_e7_component_domain.py': '100644 blob 1cc700347b6e5ab58f65c29476451f729a64840b',
    '.github/workflows/pub-gc-e7-component-domain.yml': '100644 blob 4532dca6a6c9eb1ec6f4a5fb31985b2850849609',
    'integration/architecture-modularity01/MOD28_INT12C_RETRY.tar.xz': '100644 blob a3d8d38a1ee53e5a8482496f765f859fd788c7eb',
    '.github/workflows/f-perf-canon01-b2.yml': '100644 blob 479e05844a11f2c4a6566885cde736b48e54a9cd',
    '.github/workflows/f-vq124-fgc49d-independent.yml': '100644 blob 3be6a1e99bc5992f65c70ba8715009553227a37b',
    '.github/workflows/f-gc49d-production-application-context.yml': '100644 blob 92a1703af97bd1b398372dd83db495521d2e842f',
    'src/runtime/mod_fmr_groundwater_application_context.f90': '100644 blob 0b757243bf21b85b838f9ac36895d7f7ac643129',
    'tests/fpe/run_fpe_multi04_p1b_application_context_identity.sh': '100644 blob 5991599692486c620f52dad2076de0516976f8c1',
    'tests/fpe/run_fpe_multi04_p1_backend_ownership.sh': '100755 blob 6da9ddc04d5d3cf55ed5d8da3b76f7c22bd5a422',
    'tests/fpe/run_fpe_setup04_production_admission.sh': '100644 blob 0607dac4925b53457c0ccbe78705eebc5afbdcb5',
    'tests/fpe/run_fpe_multi04_p1c_application_context_scaling.sh': '100644 blob 432dbd81004ee6c082cabb74b5aaf8874b62883e',
    'tests/fpe/run_fpe_multi04_p2_hybrid_production_scheduling.sh': '100644 blob 3fd51c1cbcb20bfb511e76fa17a0f45c552aedeb',
    'tests/fsi/run_sw431_fsi39_current_preservation.sh': '100644 blob 82a4a931c85b6e1ab17bff500016b6f7b2d1af47',
    '.github/workflows/f-si39-b110-ksatexm.yml': '100644 blob 6adb38d744c938450137cb945445514698cb5d11',
    'tests/fapp/run_ppa_wu03_preservation.sh': '100644 blob 5917a69aa5431b453b046c821010049df64d1527',
    '.github/workflows/ppa-wu03-common-forcing-adapter.yml': '100644 blob bb041f8c6ea9f33720cca7b8a503a5dca1e21ecd',
    '.github/workflows/swap431-crop-file-weather-production.yml': '100644 blob 4726ca7b38ce3bad5a641704bada883d8a374904',
    '.github/workflows/swap431-crop-fkt-b110-scientific-successor.yml': '100644 blob 4d4094618b59eb46234fa6106f3407694a926756',
    'tests/dataqual15/build_joint_pore_volume_candidate.py': '100644 blob 1c6968d77edac49aecd74c2fbbdfa8e15fcd8035',
    'integration/architecture-modularity01/verify_energy_owners.sh': '100644 blob 5c5b303141cd9de85e74e0aab552a5da05aea442',
    '.github/workflows/fci72-eb-i23-moving-preservation.yml': '100644 blob 755bdbe04cd788fb606aeb046bc5487adcedbcb4',
    '.github/workflows/fci74-eb-i24-moving-preservation.yml': '100644 blob b8924a0fc9f832638d29add7f909e53f7cab408e',
    '.github/workflows/fci79-eb-i25-moving-preservation.yml': '100644 blob eac0214868e498099c0d6bf887aa50f315d5fdb9',
    '.github/workflows/dataqual15-nonlinear-thermal.yml': '100644 blob 1d4b20643001d7ca309aa59e875a9b3495e2050f',
    '.github/workflows/hupsel-root-accuracy-production.yml': '100644 blob f85e74055c3b224a1c23da7580734a5ffd67b99d',
    'tests/dataqual15_hupsel/production_diagnostic_native.py': '100644 blob 9b1defd909cb3430de5b4f41859e635714510b8e',
    '.github/workflows/grass-thermal-production.yml': '100644 blob 70cf32b002cd5531fb96686ace3bf47f04dd324a',
    'tests/fapp/run_ppa_wu02_prescribed_qbot_application_admission.sh': '100755 blob e9934353d23d3e5227af4d277ba5eeee85eedc8d',
    'tests/fvq/run_ppa_wu02_prescribed_qbot_application_independent.sh': '100755 blob 26fc0f8596666d2fc2908b8fd18aca252aeb9bae',
    'tests/fapp/test_ppa_wu02_prescribed_qbot_application_admission.f90': '100644 blob d53efd46924a67f57f7d157f66efb29a458eebc3',
    '.github/workflows/ppa-wu02-lower-boundary-envelope.yml': '100644 blob 81b561e9682bcc0c777d5c8c38dfdbc2e6736adc',
    'tests/modularity/test_modular_controls.py': '100644 blob e0b6c5d9ee3f2f965e0611dc14041daf709a8a08',
    '.github/workflows/architecture-generic-closure15.yml': '100644 blob c9ccb0bb11248da69a32b6b6688375fcc4a7554c',
    'integration/architecture-modularity01/test_literal_scope28.py': '100644 blob c5db1ed514e719f76826bd88847a55e62358d1b8',
}


def validate(now, read):
    parent_ref = '0166dd843e164268b93ed53b579ebbcbff4d6370'
    parent = tree(parent_ref)
    expected = {**parent, **DRAINAGE30, **LITERAL28, DEP_HELPER28: DEP_HELPER28_ENTRY}
    assert set(now) == set(expected), 'Changed drainage or control inventory'
    for path in now:
        if path != BUILDER27_ENTRY:
            assert now[path] == expected[path], ('Unreviewed drainage or control delta', path)
    for path in (*DRAINAGE30, *LITERAL28, DEP_HELPER28, BUILDER27_ENTRY):
        # The exact tree entry above also pins executable mode on both shell runners.
        mode = expected[path].split()[0]
        assert entry(read(path)).replace('100644 ', mode + ' ', 1) == now[path], ('Drainage or control reader mismatch', path)
    prior = validate_owner28(parent, lambda path:
        read(path) if now[path] == parent[path] else git('show', parent_ref + ':' + path))
    return dict(status='DRAINAGE30_AND_OWNER28_SOURCE_BOUND', owner28=prior, drainage_inputs=DRAINAGE30,
                literal_controls=LITERAL28, drainage_dependency_helper=DEP_HELPER28_ENTRY,
                compiler_calls_by_source_guard=0, model_calls_by_source_guard=0,
                canonical_admission_granted_by_this_source_guard=False)


def check():
    assert not git('status', '--porcelain'), 'Dirty source checkout'
    assert not git('for-each-ref', '--format=%(refname)', 'refs/replace'), 'Replacement refs refused'
    head = git('rev-parse', 'HEAD').decode().strip()
    result = validate(tree(head), lambda p: git('show', head + ':' + p))
    return {**result, 'actual_head': head, 'actual_tree': git('rev-parse', 'HEAD^{tree}').decode().strip()}


def publication_dependencies_preserved():
    check()
    return True

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(result['status'])


if __name__ == '__main__':
    main()
