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

def load_pinned_owner(path, commit, pinned_entry, digest, read):
    assert re.fullmatch(r'[0-9a-f]{40}', commit), ('Unpinned owner', path)
    require_commit(commit)
    body = git('show', commit + ':' + path)
    assert hashlib.sha256(body).hexdigest() == digest, ('Changed pinned owner bytes', path)
    assert entry(body) == pinned_entry, ('Changed pinned owner object', path)
    assert entry(read(path)) == pinned_entry, ('Unreviewed current owner', path)
    module = types.ModuleType(Path(path).stem)
    module.__file__ = str(R/path)
    exec(compile(body,module.__file__,'exec'),module.__dict__)
    return module


def load_exception_owner16(read):
    return load_pinned_owner(OWNER16, OWNER16_COMMIT, OWNER16_ENTRY, OWNER16_SHA256, read)


def bind_inherited_reader(validator, current_tree, current_read):
    """Keep live reads for inherited entries with the same mode and object."""
    def validate_inherited(historical_tree, historical_read):
        def read(path):
            if path in historical_tree and historical_tree[path] == current_tree.get(path):
                return current_read(path)
            return historical_read(path)

        return validator(historical_tree, read)

    return validate_inherited


def validate16(now,read):
    owner=load_exception_owner16(read)
    legacy=load_frozen15()
    old_owner=legacy.load_exception_owner(lambda p:git('show',DEPENDENCY16+':'+p))
    operational=old_owner.MODIFIED|old_owner.NEW|old_owner.QUALIFICATION|{
        legacy.OWNER,legacy.CONTROL_TEST,PREFIX+'STATUS.json',
        'src/legacy/b1_10_port/headcalc.f90',
        'src/adapter/mod_reference_richards_legacy_binding.f90',
        'src/adapter/mod_b110_production_soil_water_task2.f90'}
    inherited = bind_inherited_reader(legacy.validate, now, read)
    return owner.validate(now,read,tree,entry,git,
                          {OWNER16:OWNER16_ENTRY,TEST16:TEST16_ENTRY},inherited,operational)

# Explicit historical API. Its check reads the real current HEAD, so calling it
# on a16 tree correctly refuses; actual immutable15 controls use its validate.
validate15=validate
def check15():
    return load_frozen15().check()

def check_postimage(validator):
    assert not git('status','--porcelain'),'Dirty source checkout'
    assert not git('for-each-ref','--format=%(refname)','refs/replace'),'Replacement refs refused'
    head=git('rev-parse','HEAD').decode().strip()
    proof=validator(tree(head),lambda p:git('show',head+':'+p))
    return {**proof,'actual_head':head,'actual_tree':git('rev-parse','HEAD^{tree}').decode().strip()}

# Current live entrypoint; validate/check15 remain available for explicit actual
# immutable15 controls. No fake HEAD, rewritten reader or inverse chain exists.
def check16():
    return check_postimage(validate16)


OWNER18 = PREFIX + 'closure_scope18.py'
OWNER18_COMMIT = 'daeeb1b93285256ecfd2660d1ff1f674a0b1b0bc'
OWNER18_ENTRY = '100644 blob 968b3286663ad94653eb4623b8546911a10c18ae'
OWNER18_SHA256 = 'b4f5ef6a0e44743773e2f42d8b34d903d7de6b450e4f854be044eb5385aa02c0'


def validate18(now, read):
    owner = load_pinned_owner(OWNER18, OWNER18_COMMIT, OWNER18_ENTRY, OWNER18_SHA256, read)
    inherited = bind_inherited_reader(validate16, now, read)
    return owner.validate(now, read, tree, entry, git, OWNER18_ENTRY, inherited)


def check18():
    return check_postimage(validate18)


# Ownership19 is a literal successor of the actual Biology18 actor. Existing
# check18/validate18 stay available to authenticate that historical actor.
OWNER19 = PREFIX + 'closure_scope19.py'
OWNER19_COMMIT = '6a82f2d910a1aeb0ce3e52cd723d7619496c73dc'
OWNER19_ENTRY = '100644 blob 4fb8cd04ce5713ed7ec28c215d847b2b3246ba80'
OWNER19_SHA256 = '7ad3096526c990ec8681c4f4bfac873a979f806035b83fdb0e648a1169a6e30b'


def validate19(now, read):
    owner = load_pinned_owner(OWNER19, OWNER19_COMMIT, OWNER19_ENTRY, OWNER19_SHA256, read)
    inherited = bind_inherited_reader(validate18, now, read)
    return owner.validate(now, read, tree, entry, git, OWNER19_ENTRY, inherited)


def check19():
    return check_postimage(validate19)


# Preserve the actual ownership19 validator for its historical tree.
OWNER20 = PREFIX + 'closure_scope20.py'
OWNER20_COMMIT = 'c098134b78e27cbf0a4da6be7601a942a47c2053'
OWNER20_ENTRY = '100644 blob 4b577d3d3dbf562e2c7f909611392eca04f75aec'
OWNER20_SHA256 = '3d2b829736e9bc6d560a8dcfe64b039eb674274143284106d0c0c5c30420a39e'


def validate20(now, read):
    owner = load_pinned_owner(OWNER20, OWNER20_COMMIT, OWNER20_ENTRY, OWNER20_SHA256, read)
    inherited = bind_inherited_reader(validate19, now, read)
    return owner.validate(now, read, tree, entry, git, OWNER20_ENTRY, inherited)


def check20():
    return check_postimage(validate20)


# MOD21-23 source-identity successor; historical acceptance stays independent.
OWNER23 = PREFIX + 'closure_scope23.py'
OWNER23_COMMIT = '58bc2294ed18455552fb97245ff0cdaa58a54293'
OWNER23_ENTRY = '100644 blob d06c460914d6969aad33ea5a4e299904998c3cb2'
OWNER23_SHA256 = '1780ecbfe0f67de09bd639f306d55814a81808897ded485f4f4656f90fda10a2'

def validate23(now, read):
    owner = load_pinned_owner(OWNER23, OWNER23_COMMIT, OWNER23_ENTRY, OWNER23_SHA256, read)
    inherited = bind_inherited_reader(validate20, now, read)
    return owner.validate(now, read, tree, entry, git, OWNER23_ENTRY, inherited)

def check23():
    return check_postimage(validate23)

MOD24_BASE = 'bba87aad94c5c2c389d43cfa91cb274a8da9ef65'
# Ancestor with the two byte-identical feedback files imported from 83e02770.
MOD24_POSTIMAGE = 'ad46d284ed64af14ed031289bad05cbfbdc0cc2b'
MOD24_RUNNER = 'tests/modularity/run_modular_tests.py'
MOD24_TEST = 'tests/modularity/test_macropore_feedback_selection.py'


def validate24(now, read):
    baseline = tree(MOD24_BASE)
    postimage = tree(MOD24_POSTIMAGE)
    assert MOD24_TEST not in baseline
    for path in (MOD24_RUNNER, MOD24_TEST):
        assert now.get(path) == postimage[path] == entry(read(path)), ('Unreviewed MOD24 input', path)

    inherited_tree = dict(now)
    inherited_tree[MOD24_RUNNER] = baseline[MOD24_RUNNER]
    del inherited_tree[MOD24_TEST]

    def inherited_read(path):
        if path == MOD24_RUNNER:
            return git('show', MOD24_BASE + ':' + path)
        return read(path)

    return {**validate23(inherited_tree, inherited_read),
            'mod24_exact_local_feedback_postimage': MOD24_POSTIMAGE,
            'mod24_local_feedback_paths': [MOD24_RUNNER, MOD24_TEST]}


PERF25_BASE = '170eb9d7cd87f088bfb56ee513c7043b9f5e2f1b'
MOD25_CONTROL_POSTIMAGES = {
    'tests/performance/perf01_canonical_bridge15.py':
        '100644 blob f08eb6929d42bdc36e7125e5cca95f46822b216b',
    'tests/performance/PERF01_MOD25_EVIDENCE.zip':
        '100644 blob 27815ed0cb8604de8eeb0ddca8d593ec6e3b4678',
    '.github/workflows/architecture-generic-closure15.yml':
        '100644 blob 2cc712a894a45cf72265d3e3accbcb7240f8584d',
}


def validate25(now, read):
    historical = tree(PERF25_BASE)
    inherited_tree = dict(now)
    for path, postimage in MOD25_CONTROL_POSTIMAGES.items():
        assert now.get(path) == postimage == entry(read(path)), ('Unreviewed MOD25 control', path)
        if path in historical:
            inherited_tree[path] = historical[path]
        else:
            del inherited_tree[path]
    inherited = bind_inherited_reader(validate24, now, read)
    return inherited(inherited_tree, lambda path: git('show', PERF25_BASE + ':' + path))


def check25():
    return check_postimage(validate25)


# Fixture-only successor: MOD23 deliberately rejects active macropore
# configuration without an injected executor. Qualify the explicit-provider
# fixture postimage without changing any production/backend source authority.
FIXTURE26_BASE = '38eb1e85c60118e0a89acffa879831ac98ed8961'
FIXTURE26_PATH = PREFIX + 'macro_switch_supported.f90'
FIXTURE26_BEFORE = '100644 blob 2a3c1ec22d1050470774a35d189ef1383c73a387'
FIXTURE26_AFTER = '100644 blob a655342ce73edf0fb50f6927ea8ca222ade3681f'


def fixture26_postimage_bound(now, read):
    assert now.get(FIXTURE26_PATH) == FIXTURE26_AFTER, 'Unreviewed explicit-provider fixture postimage'
    assert entry(read(FIXTURE26_PATH)) == FIXTURE26_AFTER, 'Fixture reader/tree mismatch'


def validate26(now, read):
    historical = tree(FIXTURE26_BASE)
    assert historical[FIXTURE26_PATH] == FIXTURE26_BEFORE
    fixture26_postimage_bound(now, read)

    def refused(altered, altered_read):
        try:
            fixture26_postimage_bound(altered, altered_read)
        except AssertionError:
            return True
        raise AssertionError('Fixture26 negative control accepted')

    missing = dict(now)
    del missing[FIXTURE26_PATH]
    controls = {
        'missing_fixture_refused': refused(missing, read),
        'old_fixture_refused': refused({**now, FIXTURE26_PATH: FIXTURE26_BEFORE}, read),
        'reader_drift_refused': refused(now, lambda p: read(p) + b'\n! unreviewed mutation'),
    }
    inherited_tree = dict(now)
    inherited_tree[FIXTURE26_PATH] = historical[FIXTURE26_PATH]

    def inherited_read(path):
        if path == FIXTURE26_PATH:
            return git('show', FIXTURE26_BASE + ':' + path)
        return read(path)

    # Authenticate every prior path using the existing MOD25 authority. Only the
    # already individually authenticated fixture is projected to its old blob.
    proof = validate25(inherited_tree, inherited_read)
    return {**proof, 'fixture26_base': FIXTURE26_BASE,
            'fixture26_before': FIXTURE26_BEFORE, 'fixture26_after': FIXTURE26_AFTER,
            'fixture26_negative_controls': controls,
            'fixture26_production_changes': [],
            'fixture26_native_qualification_granted_by_source_guard': False}


def check26():
    return check_postimage(validate26)


check = check26
validate = validate26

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
