"""Bound the new interface correction without replaying/projecting old owners."""
import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess

R = Path(__file__).resolve().parents[2]
BASE = 'd56aaaaf513f9dc060477ff4697043370e2e30f0'
IMPLEMENTATION = '0155d659b9afc81500f3dfbd2bafbe328cf33843'
INTERFACE_IMPLEMENTATION = '4cc17af3a53d37d15c0a2fcec6f12b632b085fba'
PUBLIC_BUILD_IMPLEMENTATION = 'd8ba8b769aaa32e5464083cbe703e09571fae150'
PUBLIC_NEW_IMPLEMENTATION = '4cc17af3a53d37d15c0a2fcec6f12b632b085fba'
PUBLIC09_IMPLEMENTATION = '4cc17af3a53d37d15c0a2fcec6f12b632b085fba'
PRIVATE10_IMPLEMENTATION = '3ee442a26a04b5c9b78301de75981d56a8e705fc'
PRIVATE10_NEW = {'app/hybrid_water/private_process_state10.py', '.github/workflows/architecture-private-process10.yml'}
SEASON11_IMPLEMENTATION = '4c75d0faa8bdb7e18b0607f6dfe22442ce548467'
SEASON11_NEW = {'.github/workflows/architecture-crop-heat-seasons11.yml'}
MACRO12_IMPLEMENTATION = 'a5e2470db13b388dfc668da3a033d20e3dd76a25'
MACRO12_NEW = {'.github/workflows/architecture-active-macro-seasons12.yml'}
NORMALIZED13_IMPLEMENTATION = 'a0547b898d05d58d9e022cd828116ecd70c21d35'
NORMALIZED13_PATHS = {'src/adapter/mod_fmr_project_sources.f90', 'tools/solute/run_water.py', 'app/hybrid_water/macro_project.py'}
NORMALIZED13_NEW = {'app/hybrid_water/macro_season13.py', 'app/hybrid_water/macro_season13_build.py', 'app/hybrid_water/macro_season13.f90', '.github/workflows/architecture-normalized-macro-seasons13.yml', '.github/workflows/architecture-normalized-binding13.yml'}
PUBLIC_BUILD_PATHS={'app/hybrid_water/daily_host.py','app/hybrid_water/daily_coupling.py','tools/solute/run_water.py'}
PUBLIC_NEW_PATHS={'app/hybrid_water/original_typed_build.py'}
SHARED_INTERFACE_PATHS = {
    'src/legacy/b1_10_port/headcalc.f90',
    'src/adapter/mod_reference_richards_legacy_binding.f90',
    'src/adapter/mod_b110_production_soil_water_task2.f90',
    'src/solver/mod_soil_water_solver_contract.f90',
    'src/solver/mod_reference_richards_workspace.f90',
}
NEW_APPLICATION = {'app/hybrid_water/original_trial_receipt.f90',
                   'app/hybrid_water/original_trial_receipt_build.py'}
PREFIX = 'integration/architecture-modularity01/'
PRODUCTION = {
    'src/adapter/mod_b110_production_soil_water_task2.f90',
    'src/solver/mod_soil_water_solver_contract.f90',
    'src/adapter/mod_reference_richards_legacy_binding.f90',
    'src/legacy/b1_10_port/headcalc.f90',
    'src/runtime/mod_fmr_serialized_reference_backend.f90',
    'src/solver/mod_reference_richards_workspace.f90',
}
DISPATCH = {'.github/workflows/fci58p-fsi35-postimage-reconciliation.yml', '.github/workflows/fci-canonical.yml', '.github/workflows/joint-rc1-admission.yml',
            '.github/workflows/fci96-fross12-postimage-preservation.yml',
            'tests/nomacro_drainage/frost_publication_scope.py',
            'tests/fci/verify_fsi35_macro_gated_successor.py'}
NEW_WORKFLOW = '.github/workflows/architecture-modularity01.yml'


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


HOOKS = {
  "tests/fci/verify_fsi35_macro_gated_successor.py": [" # ARCH-MOD01-BEGIN\n owner_path='integration/architecture-modularity01/fsi35_successor.py'\n probe=subprocess.run(['git','cat-file','-e','HEAD:'+owner_path],cwd=ROOT,capture_output=True)\n if probe.returncode==0:\n  import types\n  owner=types.ModuleType('architecture_fsi35_successor');owner.__file__=str(ROOT/owner_path)\n  code=subprocess.check_output(['git','show','HEAD:'+owner_path],cwd=ROOT)\n  exec(compile(code,owner.__file__,'exec'),owner.__dict__)\n  return owner.verified_successor(prior)\n # ARCH-MOD01-END\n"],
  ".github/workflows/fci-canonical.yml": [
    "          # ARCH-MOD01-BEGIN\n          if [[ -f integration/architecture-modularity01/verify_scope.py ]]; then\n            mkdir -p \"$RUNNER_TEMP/modular-feedback\"\n            python3 -B integration/architecture-modularity01/verify_scope.py --output \"$RUNNER_TEMP/modular-feedback/architecture-modularity01.json\"\n            exit 0\n          fi\n          # ARCH-MOD01-END\n"
  ],
  ".github/workflows/fci96-fross12-postimage-preservation.yml": [
    "          # ARCH-MOD01-BEGIN\n          if [[ -f integration/architecture-modularity01/verify_scope.py ]]; then\n            python3 -B integration/architecture-modularity01/verify_scope.py --output \"$RUNNER_TEMP/architecture-fross-source.json\"\n            exit 0\n          fi\n          # ARCH-MOD01-END\n"
  ],
  ".github/workflows/joint-rc1-admission.yml": [
    "            # ARCH-MOD01-BEGIN\n            /integration/architecture-modularity01/*.py\n            /integration/architecture-modularity01/*.json\n            /integration/architecture-modularity01/*.f90\n            /integration/architecture-modularity01/*.csv\n            # ARCH-MOD01-END\n",
    "          # ARCH-MOD01-BEGIN\n          if Path('integration/architecture-modularity01/verify_scope.py').is_file():\n              commands=[['tools/solute/test_release_source_identity.py'],['integration/architecture-modularity01/test_scope.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['integration/architecture-modularity01/verify_scope.py','--output',str(out/'RESULT.json')]]\n              for index,args in enumerate(commands):\n                  q=subprocess.run([sys.executable,'-B',*args],capture_output=True)\n                  (out/(str(index)+'.stdout')).write_bytes(q.stdout);(out/(str(index)+'.stderr')).write_bytes(q.stderr)\n                  if q.returncode:print(q.stderr.decode(errors='replace'));raise SystemExit(q.returncode)\n              raise SystemExit(0)\n          # ARCH-MOD01-END\n"
  ],
  "tests/nomacro_drainage/frost_publication_scope.py": [
    "    # ARCH-MOD01-BEGIN\n    if (Path(__file__).resolve().parents[2]/'integration/architecture-modularity01/verify_scope.py').exists():\n        import importlib.util\n        path=Path(__file__).resolve().parents[2]/'integration/architecture-modularity01/verify_scope.py'\n        spec=importlib.util.spec_from_file_location('architecture_modularity01_scope',path)\n        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)\n        return owner.publication_dependencies_preserved()\n    # ARCH-MOD01-END\n"
  ]
}

def inverse_hooks(body, path):
    if path == '.github/workflows/fci58p-fsi35-postimage-reconciliation.yml':
        assert body.count(b'            # ARCH-MOD03-BEGIN\n            /integration/architecture-modularity01/*.py\n            /integration/architecture-modularity01/*.json\n            # ARCH-MOD03-END\n') == 1
        assert body.count(b'        run: |\n          # ARCH-MOD03-BEGIN\n          if [[ -f integration/architecture-modularity01/fsi35_replay.py ]]; then\n            python3 -B integration/architecture-modularity01/fsi35_replay.py --output "$RUNNER_TEMP/architecture-fsi35"\n            exit 0\n          fi\n          # ARCH-MOD03-END\n          bash tests/fci/run_fci93_fsi35_semantic_successor_preservation.sh\n') == 1
        return body.replace(b'            # ARCH-MOD03-BEGIN\n            /integration/architecture-modularity01/*.py\n            /integration/architecture-modularity01/*.json\n            # ARCH-MOD03-END\n', b'', 1).replace(b'        run: |\n          # ARCH-MOD03-BEGIN\n          if [[ -f integration/architecture-modularity01/fsi35_replay.py ]]; then\n            python3 -B integration/architecture-modularity01/fsi35_replay.py --output "$RUNNER_TEMP/architecture-fsi35"\n            exit 0\n          fi\n          # ARCH-MOD03-END\n          bash tests/fci/run_fci93_fsi35_semantic_successor_preservation.sh\n', b'        run: bash tests/fci/run_fci93_fsi35_semantic_successor_preservation.sh\n', 1)
    for block in HOOKS[path]:
        encoded = block.encode()
        assert body.count(encoded) == 1, ('Incomplete/changed/duplicated hook', path)
        body = body.replace(encoded, b'', 1)
    return body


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


def validate(now, read):
    # Exact ARCH-CLOSURE15 postimage, then the unchanged accepted owner chain.
    # The source guard itself grants no scientific qualification/admission.
    from closure_scope15 import inverse as inverse_closure15
    now, read = inverse_closure15(now, read, tree, entry, git)
    compact_workflow='.github/workflows/architecture-compact-state14.yml'
    compact_ci=tree('c9bcbd5fdc5270f365172f3433074262beb06069')
    assert now.get(compact_workflow)==compact_ci[compact_workflow]==entry(read(compact_workflow)), 'Changed compact qualification workflow'
    now=dict(now);del now[compact_workflow]
    # Exact optional compact state seam. Recover the accepted canonical bytes
    # before the unchanged thirteen-unit owner chain; never waive a prefix.
    inverse14=json.loads(read(PREFIX+'COMPACT_RUNTIME_INVERSE14.json'))
    assert inverse14['base']=='2dfc7795026ed71a220659a8d79c18513eedaf1d'
    assert inverse14['implementation']=='5b1c7ee41c94a601e97e7241475bf73557e6050c'
    assert set(inverse14['files'])=={'.github/workflows/mc-sol01-column-input.yml','.github/workflows/mc-sol01-swp-reader.yml','.github/workflows/architecture-crop-heat-seasons11.yml','app/hybrid_water/daily_host.py','app/hybrid_water/private_process_state10.py','tools/solute/run_water.py'}
    assert set(inverse14['new_files'])=={'app/hybrid_water/compact_module_state14.py',PREFIX+'compact_rss14.c',PREFIX+'mc_successor14.py'}
    compact14=tree(inverse14['implementation']);parent14=tree(inverse14['base'])
    now=dict(now);restored14={}
    for path,sha in inverse14['new_files'].items():
        body=read(path)
        assert now.get(path)==compact14[path]==entry(body),('Changed compact state implementation',path)
        assert hashlib.sha256(body).hexdigest()==sha
        del now[path]
    for path,proof in inverse14['files'].items():
        body=read(path)
        assert now.get(path)==compact14[path]==entry(body),('Changed compact optional seam',path)
        assert hashlib.sha256(body).hexdigest()==proof['new_sha256']
        lines=body.decode().splitlines(keepends=True)
        for edit in reversed(proof['inverse_splices']):
            assert ''.join(lines[edit['new_start']:edit['new_end']])==edit['new']
            lines[edit['new_start']:edit['new_end']]=edit['old'].splitlines(keepends=True)
        restored14[path]=''.join(lines).encode()
        assert entry(restored14[path])==parent14[path]
        assert hashlib.sha256(restored14[path]).hexdigest()==proof['old_sha256']
        now[path]=entry(restored14[path])
    original_read14=read
    read=lambda p:restored14[p] if p in restored14 else original_read14(p)
    # Optional normalized seasonal adapter: exact current bytes, exact old
    # source reconstruction, then the existing closed owner chain unchanged.
    normalized13=tree(NORMALIZED13_IMPLEMENTATION)
    inverse13=json.loads(read(PREFIX+'NORMALIZED_RUNTIME_INVERSE13.json'))
    assert inverse13['implementation']==NORMALIZED13_IMPLEMENTATION
    assert inverse13['base']=='294fa484ca21173b79f259289604343f13840763'
    assert set(inverse13['files'])==NORMALIZED13_PATHS
    assert set(inverse13['new_files'])==NORMALIZED13_NEW
    parent13=tree(inverse13['base']);now=dict(now);restored13={}
    for path in NORMALIZED13_NEW:
        body=read(path)
        assert now.get(path)==normalized13[path]==entry(body),('Changed normalized seasonal adapter',path)
        assert hashlib.sha256(body).hexdigest()==inverse13['new_files'][path]
        del now[path]
    for path,proof in inverse13['files'].items():
        body=read(path)
        assert now.get(path)==normalized13[path]==entry(body),('Changed normalized optional seam',path)
        assert hashlib.sha256(body).hexdigest()==proof['new_sha256']
        lines=body.decode().splitlines(keepends=True)
        for edit in reversed(proof['inverse_splices']):
            assert ''.join(lines[edit['new_start']:edit['new_end']])==edit['new']
            lines[edit['new_start']:edit['new_end']]=edit['old'].splitlines(keepends=True)
        restored13[path]=''.join(lines).encode()
        assert entry(restored13[path])==parent13[path]
        assert hashlib.sha256(restored13[path]).hexdigest()==proof['old_sha256']
        now[path]=entry(restored13[path])
    original_read13=read
    read=lambda p:restored13[p] if p in restored13 else original_read13(p)
    # Recover the exact admitted10 host before the existing closed owner chain.
    macro12=tree(MACRO12_IMPLEMENTATION)
    season11=tree(SEASON11_IMPLEMENTATION)
    inverse11=json.loads(read(PREFIX+'SEASON_RUNTIME_INVERSE11.json'))
    assert inverse11['implementation']==SEASON11_IMPLEMENTATION
    assert inverse11['base']=='1c3badbffccf662873522a744f0a3b58d6bc7416'
    assert set(inverse11['files'])=={'app/hybrid_water/daily_host.py'}
    parent11=tree(inverse11['base']);now=dict(now);restored11={}
    for path,proof in inverse11['files'].items():
        body=read(path)
        assert now.get(path)==season11[path]==entry(body),('Changed season host dispatch',path)
        assert hashlib.sha256(body).hexdigest()==proof['new_sha256']
        lines=body.decode().splitlines(keepends=True)
        for edit in reversed(proof['inverse_splices']):
            assert ''.join(lines[edit['new_start']:edit['new_end']])==edit['new']
            lines[edit['new_start']:edit['new_end']]=edit['old'].splitlines(keepends=True)
        restored11[path]=''.join(lines).encode()
        assert entry(restored11[path])==parent11[path]
        assert hashlib.sha256(restored11[path]).hexdigest()==proof['old_sha256']
        now[path]=entry(restored11[path])
    original_read11=read
    read=lambda p:restored11[p] if p in restored11 else original_read11(p)
    # Exact optional application inverse. Restore the admitted09 byte view
    # before applying the existing09→05→BASE guards; no old owner is projected
    # through changed source and no physical/native PASS follows from this.
    private10=tree(PRIVATE10_IMPLEMENTATION)
    inverse10=json.loads(read(PREFIX+'PRIVATE_BUILD_INVERSE10.json'))
    assert inverse10['implementation']==PRIVATE10_IMPLEMENTATION
    assert inverse10['base']=='afec0682814f98765be2829ad913b74d9bab4b30'
    assert set(inverse10['files'])==PUBLIC_BUILD_PATHS
    parent10=tree(inverse10['base']);now=dict(now);restored10={}
    for path,proof in inverse10['files'].items():
        body=read(path)
        assert now.get(path)==private10[path]==entry(body),('Changed private-process dispatch',path)
        assert hashlib.sha256(body).hexdigest()==proof['new_sha256']
        lines=body.decode().splitlines(keepends=True)
        for edit in reversed(proof['inverse_splices']):
            assert ''.join(lines[edit['new_start']:edit['new_end']])==edit['new']
            lines[edit['new_start']:edit['new_end']]=edit['old'].splitlines(keepends=True)
        restored10[path]=''.join(lines).encode()
        assert entry(restored10[path])==parent10[path]
        assert hashlib.sha256(restored10[path]).hexdigest()==proof['old_sha256']
        now[path]=entry(restored10[path])
    original_read=read
    read=lambda p:restored10[p] if p in restored10 else original_read(p)
    before = tree(BASE)
    qualified = tree(IMPLEMENTATION)
    successor = tree(INTERFACE_IMPLEMENTATION)
    public = tree(PUBLIC_BUILD_IMPLEMENTATION)
    public_new = tree(PUBLIC_NEW_IMPLEMENTATION)
    public09 = tree(PUBLIC09_IMPLEMENTATION)
    successor09 = json.loads(read(PREFIX+'PUBLIC_BUILD_INVERSE09.json'))
    assert successor09['base']==PUBLIC_BUILD_IMPLEMENTATION and successor09['implementation']==PUBLIC09_IMPLEMENTATION
    assert set(successor09['files'])=={'app/hybrid_water/daily_host.py','tools/solute/run_water.py'}
    inverse = json.loads(read(PREFIX+'PUBLIC_BUILD_INVERSE05.json'))
    assert inverse['base']==BASE and inverse['implementation']==PUBLIC_BUILD_IMPLEMENTATION
    assert set(inverse['files'])==PUBLIC_BUILD_PATHS
    for path,proof in inverse['files'].items():
        body=read(path)
        if path in successor09['files']:
            stage=successor09['files'][path]
            assert now.get(path)==public09[path]==entry(body),('Changed current public dispatch',path)
            assert hashlib.sha256(body).hexdigest()==stage['new_sha256']
            lines=body.decode().splitlines(keepends=True)
            for edit in reversed(stage['inverse_splices']):
                assert ''.join(lines[edit['new_start']:edit['new_end']])==edit['new']
                lines[edit['new_start']:edit['new_end']]=edit['old'].splitlines(keepends=True)
            body=''.join(lines).encode()
            assert entry(body)==public[path] and hashlib.sha256(body).hexdigest()==stage['old_sha256']
        else:
            assert now.get(path)==public[path]==entry(body),('Changed actual normal builder implementation',path)
        assert hashlib.sha256(body).hexdigest()==proof['new_sha256']
        restored=body.decode().splitlines(keepends=True)
        for edit in reversed(proof['inverse_splices']):
            assert ''.join(restored[edit['new_start']:edit['new_end']])==edit['new']
            restored[edit['new_start']:edit['new_end']]=edit['old'].splitlines(keepends=True)
        previous=git('show',BASE+':'+path)
        assert ''.join(restored).encode()==previous and hashlib.sha256(previous).hexdigest()==proof['old_sha256']
    for path in SHARED_INTERFACE_PATHS:
        qualified[path] = successor[path]
    for path, old in before.items():
        if path in PUBLIC_BUILD_PATHS:
            continue
        elif path in PRODUCTION:
            assert now.get(path) == qualified[path], ('Changed qualified interface implementation', path)
        elif path in DISPATCH:
            body = read(path)
            assert now.get(path) == entry(body)
            assert inverse_hooks(body, path) == git('show', BASE + ':' + path), ('Changed prior workflow/owner commands', path)
        else:
            assert now.get(path) == old, ('Changed prior source/input/evidence/closed owner', path)
    for path in set(now) - set(before):
        if path in MACRO12_NEW:
            assert now[path]==macro12[path]==entry(read(path)),('Changed full active macro qualification recipe',path)
            continue
        if path in SEASON11_NEW:
            assert now[path]==season11[path]==entry(read(path)),('Changed season qualification recipe',path)
            continue
        if path in PRIVATE10_NEW:
            assert now[path]==private10[path]==entry(read(path)),('Changed private owner implementation',path)
            continue
        if path in PUBLIC_NEW_PATHS:
            assert now[path]==public_new[path],('Changed normal typed build algorithm',path)
            continue
        if path in NEW_APPLICATION:
            assert now[path] == successor[path], ('Changed optional original receipt adapter', path)
            continue
        if path == NEW_WORKFLOW:
            continue
        assert path.startswith(PREFIX), ('Uncontracted new path', path)
        name = path[len(PREFIX):]
        if name == '.gitattributes':
            assert now[path] == qualified[path], 'Changed archive/source byte-view policy'
            continue
        assert re.fullmatch(r'[A-Za-z0-9_.-]+\.(?:py|json|f90|md|csv|zip)', name), ('Uncontracted archive/name', path)
        assert now[path].startswith('100644 blob '), ('Non-file entry', path)
    actual_args = headcalc_arguments(read('src/legacy/b1_10_port/headcalc.f90'))
    bound_args = headcalc_arguments(read('src/adapter/mod_reference_richards_legacy_binding.f90'))
    assert actual_args == bound_args, 'HeadCalc external ABI drift'
    assert headcalc_characteristics(read('src/legacy/b1_10_port/headcalc.f90')) == headcalc_characteristics(read('src/adapter/mod_reference_richards_legacy_binding.f90')), 'HeadCalc dummy characteristic drift'
    task2 = read('src/adapter/mod_b110_production_soil_water_task2.f90')
    assert not re.search(rb'(?mi)^\s*subroutine\s+headcalc\s*\(', task2), 'Duplicate HeadCalc interface'
    assert b'reference_richards_legacy_workspace_t, headcalc' in task2
    status = json.loads(read(PREFIX + 'STATUS.json'))
    assert status['no_new_release_or_tag'] is True
    assert status['canonical_base'] == BASE
    assert status['canonical_successors_reconciled'] == 128
    return {'status': 'BOUNDED_TYPED_REQUEST_ISOLATION_SOURCE_BOUND', 'baseline': BASE,
            'qualified_implementation': git('rev-parse', IMPLEMENTATION).decode().strip(),
            'production_changes': sorted(PRODUCTION),
            'shared_complete_HeadCalc_ABI': True,
            'shared_interface_implementation': git('rev-parse', INTERFACE_IMPLEMENTATION).decode().strip(),
            'all_other_prior_source_inputs_raw_evidence_and_closed_owners_literal': True,
            'old_closed_owner_executed_or_HEAD_projected': False,
            'all_registered_dispatch_groups_complete_inverse': True,
            'immutable_RC1_distribution_and_original_failure_roles_literal': True,
            'public_original_donor_unified_solver_claim': False,
            'optional_original_candidate_receipt_source_bound': sorted(NEW_APPLICATION),
            'new_generic_receipt_full_default_application_qualification_claim': False,
            'normal_optional_original_typed_builder_source_bound':sorted(PUBLIC_BUILD_PATHS|PUBLIC_NEW_PATHS),
            'all_prior_builder_bytes_recovered_by_exact_inverse':True,
            'normal_public_source_implementation':PUBLIC_BUILD_IMPLEMENTATION,
            'all_original_private_SAVE_heap_claim': False,
            'full_functional_or_second_field_promotion': False,
            'compiler_calls_by_source_guard': 0, 'model_calls_by_source_guard': 0,
            'canonical_admission_granted_by_this_source_guard': False,
            'closure15_exact_postimage': __import__('closure_scope15').IMPLEMENTATION,
            'closure15_changed_source': sorted(__import__('closure_scope15').MODIFIED),
            'closure15_new_paths': sorted(__import__('closure_scope15').NEW),
            'closure15_qualification_recipes_pinned': sorted(__import__('closure_scope15').QUALIFICATION),
            'closure15_all_other_owners_checked_by_unchanged_chain': True}


def check():
    assert not git('status', '--porcelain'), 'Dirty source checkout'
    assert not git('for-each-ref', '--format=%(refname)', 'refs/replace'), 'Replacement refs refused'
    head = git('rev-parse', 'HEAD').decode().strip()
    now = tree(head)
    return {**validate(now, lambda p: git('show', head + ':' + p)),
            'actual_head': head, 'actual_tree': git('rev-parse', 'HEAD^{tree}').decode().strip()}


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
