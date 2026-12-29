"""Source/document consistency, never a native or scientific qualification owner."""
import argparse
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BASE = 'c44348fda5bab6acbd7bbfcc8ce5f17a125dcf41'
NAV = '  - Macro v5 coverage and proposed input contract: science/MACRO_V5_COVERAGE_AND_INPUT_CONTRACT.md\n'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT,
                                   env={**os.environ, 'GIT_NO_LAZY_FETCH': '1'})


def blob(path):
    return git('show', BASE + ':' + path)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def anchors(data, entries):
    lines = data.decode('latin1').splitlines()
    for item in entries:
        check(lines[item['line'] - 1].strip() == item['text'], 'anchor line/text')
        check(item['needle'] in item['text'], 'anchor must substantiate exact fact')


def claims(facts, coverage, contract):
    for doc in (facts, coverage, contract):
        check(doc['baseline'] == BASE, 'baseline')
    fields = [x['name'] for x in facts['legacy_source']['read_macropore_fields']]
    rows = coverage['rows']
    check([r['id'] for r in rows] == [f'M{i:02}' for i in range(1, 25)], '24 families')
    partition = [f for r in rows[:10] for f in r['original_reader_fields']]
    check(len(fields) == len(set(fields)) == len(partition) == 42
          and sorted(fields) == sorted(partition), '42-field exact partition')
    ids = {x['id'] for x in facts['current_source_facts']}
    check(all(set(r['source_fact_ids']) <= ids for r in rows), 'source fact resolution')
    check(not coverage['public_v5_route_implemented']
          and not contract['public_route_implemented'], 'no executable public adapter')
    check(not coverage['historical_functional_denominator_complete'], 'partial denominator')
    check(coverage['new_native_or_compiler_calls'] == facts['native_model_calls']
          == facts['compiler_calls'] == 0, 'no model/compile calls')
    for key in ('production_physics_changed', 'numerical_budgets_changed',
                'existing_public_commands_changed'):
        check(contract[key] is False, 'documentation-only scope')
    for record in (coverage['inherited_readiness'], contract['readiness_effect']):
        check(record['MACRO_EXTENDED_READY'] is False
              and record['MACRO_HISTORICAL_COMPLETE'] is False
              and record['MACRO_SCIENTIFIC_EQUIVALENCE'] == 'NOT_QUALIFIED', 'no promotion')
    by_id = {r['id']: r for r in rows}
    check(by_id['M01']['current_qualification'] == 'QUALIFIED_BOUNDED_SWMBF1', 'no wave2 admission')
    check(by_id['M16']['current_qualification'] == 'NOT_QUALIFIED_MACRO_HEAT', 'no heat admission')
    check(by_id['M18']['current_qualification'] == 'HISTORICALLY_EXCLUDED_AND_CURRENT_UNQUALIFIED',
          'historical solute exclusion')
    selectors = contract['initial_scope']['required_legacy_selectors']
    check(selectors == dict(SWMACRO=1, SWKIMPL=0, SWMBF=1, SWABS=1, SWSEP=1,
                           SWDARCY=1, SWSOLU=0, SWHEA=0, SWSNOW=0, SWFROST=0, SWSOPHY=0),
          'proposed bounded selectors')
    check(facts['original_case']['selectors']['SWHEA'] == 1, 'original full project has heat')
    sor = next(r for r in contract['mapping'] if r['id'] == 'SOR')['obligation']
    check(all(s in sor for s in ('dummy', 'without raw SWSORP dispatch', 'reject silent inference')),
          'sorptivity meaning obligation')
    shr = next(r for r in contract['mapping'] if r['id'] == 'SHR')['obligation']
    check('not directly Kim' in shr and 'task1 oracle' in shr, 'derived shrink mapping')
    policy = contract['numerical_contract']
    check((policy['native_route_wall_seconds'], policy['ordinary_compile_wall_seconds'],
           policy['known_large_backend_bootstrap_original_caller_compile_wall_seconds']) == (20, 20, 60),
          'unchanged wall budgets')
    check((policy['release_max_Newton'], policy['release_max_backtracking'],
           policy['release_DTMIN_days'], policy['original_selected_DTMAX_days'],
           policy['full_period_inventory_cm']) == (30, 4, 1e-5, .002, 1e-9), 'unchanged numerical budgets')
    check(policy['source_reduction_retry_enabled'] is False, 'no source reduction')
    check(contract['physical_identity']['operator'] == 'hydraulic-potential-wall-v5'
          and contract['physical_identity']['must_be_explicit'], 'explicit physical v5')
    check(not contract['planned_qualification']['new_scientific_qualification_claimed'], 'no new science claim')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    facts, coverage, contract = [json.loads((HERE / name).read_text(encoding='utf-8')) for name in
                                ('SOURCE_FACTS.json', 'COVERAGE.json', 'PUBLIC_V5_INPUT_CONTRACT.json')]
    claims(facts, coverage, contract)
    legacy = facts['legacy_source']
    raw = blob(legacy['path'])
    check(len(raw) == legacy['bytes'] and digest(raw) == legacy['sha256'], 'original archive identity')
    archive = zipfile.ZipFile(io.BytesIO(raw))
    for member in legacy['members']:
        body = archive.read(member['member'])
        check(digest(body) == member['sha256'], 'original member identity')
        anchors(body, member['anchors'])
    macro = archive.read('SWAP/macropore.f90').decode('latin1').splitlines()
    start = next(i for i, line in enumerate(macro) if re.search(r'^\s*subroutine\s+read_macropore\b', line, re.I))
    end = next(i for i in range(start + 1, len(macro)) if re.search(r'end\s+subroutine\s+read_macropore', macro[i], re.I))
    actual = []
    for i in range(start, end):
        for match in re.finditer(r"\bcall\s+(rd\w+)\s*\(\s*'([^']+)'", macro[i].split('!')[0], re.I):
            actual.append(dict(name=match[2].upper(), reader=match[1].lower(),
                               original_line=i + 1, statement=macro[i].strip()))
    check(actual == legacy['read_macropore_fields'], 'independent original reader extraction')
    original = blob(facts['original_case']['path'])
    check(digest(original) == facts['original_case']['sha256'], 'original project identity')
    for name, value in facts['original_case']['selectors'].items():
        match = re.search(r'^\s*' + name + r'\s*=\s*(\d+)', original.decode('latin1'), re.M | re.I)
        check(match is not None and int(match[1]) == value, 'original selector ' + name)
    for unit in facts['current_source_facts']:
        body = blob(unit['path'])
        check(digest(body) == unit['sha256']
              and git('rev-parse', BASE + ':' + unit['path']).decode().strip() == unit['git_blob'], 'current source identity')
        anchors(body, unit['anchors'])
    # Compare complete tracked trees, including paths not present in this sparse checkout.
    changed = git('diff', '--name-only', BASE, '--').decode().splitlines()
    untracked = git('ls-files', '--others', '--exclude-standard').decode().splitlines()
    allowed = lambda p: p in ('mkdocs.yml', 'docs/science/MACRO_V5_COVERAGE_AND_INPUT_CONTRACT.md') or p.startswith('integration/macro-route06/')
    check(all(allowed(p) for p in changed + untracked), 'exact document-only dependency surface')
    current_nav = (ROOT / 'mkdocs.yml').read_text(encoding='utf-8')
    check(current_nav.count(NAV) == 1
          and current_nav.replace(NAV, '') == blob('mkdocs.yml').decode(), 'exact single navigation addition')
    check(git('rev-parse', BASE + ':src').decode().strip() == facts['production_SRC'], 'production SRC tree')
    # Mutations challenge real scope/coverage constraints. These are document controls, not model negatives.
    controls = []
    mutations = [
        ('missing NKWT coverage', lambda f, c, k: c['rows'][0]['original_reader_fields'].remove('NKWT')),
        ('false executable route', lambda f, c, k: k.update(public_route_implemented=True)),
        ('unqualified wave2 promoted', lambda f, c, k: c['rows'][0].update(current_qualification='QUALIFIED_SWMBF2')),
        ('historical solute misclassified', lambda f, c, k: c['rows'][17].update(current_qualification='SUPPORTED')),
        ('full project heat promoted', lambda f, c, k: k['initial_scope']['required_legacy_selectors'].update(SWHEA=1)),
        ('historical readiness promoted', lambda f, c, k: c['inherited_readiness'].update(MACRO_HISTORICAL_COMPLETE=True)),
        ('sorptivity meaning omitted', lambda f, c, k: k['mapping'][2].update(obligation='Copy raw coefficients')),
        ('native budget increased', lambda f, c, k: k['numerical_contract'].update(native_route_wall_seconds=300)),
    ]
    for label, mutate in mutations:
        copies = copy.deepcopy((facts, coverage, contract))
        mutate(*copies)
        try:
            claims(*copies)
        except ValueError:
            controls.append(dict(control=label, result='REJECTED_AS_REQUIRED'))
        else:
            raise ValueError('control escaped: ' + label)
    result = dict(scope='DOCUMENT_AND_SOURCE_IDENTITY_ONLY', baseline=BASE,
                  checked_head=git('rev-parse', 'HEAD').decode().strip(),
                  dirty=bool(git('status', '--porcelain')), original_reader_fields=len(actual),
                  coverage_rows=len(coverage['rows']), source_units=len(facts['current_source_facts']),
                  source_surface='UNCHANGED_EXCEPT_DECLARED_DOCUMENTS_AND_SINGLE_NAV_ENTRY',
                  document_controls=controls, native_calls=0, compiler_calls=0,
                  scientific_qualification='NOT_SELECTED_IMPACT', public_route_implemented=False,
                  result='PASS')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
