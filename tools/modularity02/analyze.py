"""Reproducible source map, bounded PR inventory and review-selection costs."""
import hashlib
import itertools
import json
import re
import subprocess
from pathlib import Path
from dependency_selection import select, OWNERS, EDGES, HYPEREDGES

ROOT = Path(__file__).resolve().parents[2]
BASE = '5b28544af10acfa9f23a49ccc7fb0140bef78821'
OUT = ROOT / 'integration/modularity-qualification02'
MODULES = {
    'water': ['src/solver/mod_soil_water_solver_contract.f90', 'src/solver/mod_process_hydraulic_view.f90',
              'src/adapter/mod_reference_richards_legacy_binding.f90'],
    'crop': ['src/process/mod_root_water_uptake_process.f90', 'src/runtime/mod_fmr_crop_atomic_accepted_hydroheat.f90'],
    'evaporation': ['src/process/mod_restricted_surface_evaporation.f90'],
    'heat': ['src/process/mod_soil_temperature_contract.f90', 'src/process/mod_restricted_soil_temperature.f90'],
    'drainage': ['src/process/mod_drainage_process.f90', 'src/runtime/mod_fmr_drainage_response_binding.f90'],
    'bottom': ['src/solver/mod_soil_water_solver_contract.f90', 'app/hybrid_water/lower_boundary_receipt.py'],
    'tillage': ['app/hybrid_water/active_tillage43.py', 'app/hybrid_water/active_tillage48_water_polish.py'],
    'transport': ['src/process/mod_solute_macropore_exchange.f90', 'app/hybrid_water/coefficient57_process.py'],
    'macro': ['src/runtime/mod_macropore_continuation_state.f90', 'src/runtime/mod_macropore_single_column_runtime.f90',
              'src/solver/mod_macropore_exchange_overlay_provider.f90'],
    'transaction': ['src/kernel/mod_kernel_transactions.f90', 'app/hybrid_water/daily_coupling.py'],
    'restart': ['src/kernel/mod_kernel_committed_persistence.f90', 'src/adapter/mod_macropore_standard_codec.f90',
                'app/hybrid_water/daily_host.py'],
}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def write(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2) + '\n')


def main():
    mapping = {}
    for module, paths in MODULES.items():
        mapping[module] = []
        for path in paths:
            raw = git('show', BASE + ':' + path)
            text = raw.decode('utf8')
            symbols = re.findall(r'^\s*(?:public\s*::|type[^\n]*?::|def\s+)([^\n]+)', text, re.M | re.I)
            mapping[module].append(dict(path=path, sha256=hashlib.sha256(raw).hexdigest(),
                                        public_or_declared_symbols=symbols))
    write('MODULE_SOURCES.json', dict(baseline=BASE, modules=mapping,
          interpretation='Source locators; actual logical ownership is documented in REPORT.md'))
    merges = git('log', BASE, '--first-parent', '-8', '--format=%H%x09%s').decode().splitlines()
    prs = []
    for line in merges:
        commit, title = line.split('\t', 1)
        paths = git('diff', '--name-only', commit + '^1', commit).decode().splitlines()
        commits = git('log', '--no-merges', '--format=%H', commit + '^1..' + commit).decode().splitlines()
        phases = []
        for c in commits:
            changed = git('diff-tree', '--no-commit-id', '--name-only', '-r', c).decode().splitlines()
            science = [p for p in changed if p.startswith(('src/', 'app/', 'reference/'))]
            phases.append(dict(commit=c, physical_source_changed=bool(science),
                               paths=changed, selection=select(changed, OWNERS)))
        prs.append(dict(merge=commit, title=title, changed_paths=paths,
                        physical_source=[p for p in paths if p.startswith(('src/', 'app/', 'reference/'))],
                        workflows=[p for p in paths if p.startswith('.github/workflows/')],
                        phases=phases, actual_ci_seconds='UNKNOWN_NOT_FETCHED',
                        metadata_only_not_inferred_from_commit_title=True))
    write('RECENT_PR_SURFACES.json', dict(baseline=BASE, records=prs,
          limits='Actual merge/commit surfaces, not historical CI billing; semantic cost classes in REPORT.md'))
    matrix = []
    for a, b in itertools.combinations(OWNERS, 2):
        common = [sorted(h) for h in HYPEREDGES if {a, b} <= h]
        matrix.append(dict(modules=[a, b], direct_physical_edge={a, b} in [set(e) for e in EDGES],
                           shared_state_hyperedges=common,
                           lifecycle_crosscut=bool({a, b} & {'transaction', 'restart'})))
    write('COMPOSITION_MATRIX.json', dict(pairs=matrix, required_shared_state_sets=[sorted(h) for h in HYPEREDGES],
          rule='Pairwise for disjoint seams; joint tests for common state/flux/event or new nonlinear feedback'))
    experiments = {}
    for label, paths in {
        'descriptive_document': ['docs/example.md'],
        'tillage': ['app/hybrid_water/active_tillage43.py'],
        'drainage': ['src/process/mod_drainage_process.f90'],
        'shared_host': ['app/hybrid_water/daily_host.py'],
        'unknown_metadata': ['integration/input.json'],
    }.items():
        q = select(paths, OWNERS)
        q['all_pairs_control_count'] = len(list(itertools.combinations(OWNERS, 2)))
        experiments[label] = q
    write('SELECTION_RESULTS.json', experiments)
    delta = git('diff', '--name-only', BASE, 'HEAD', '--', 'app', 'src', 'reference').decode().splitlines()
    assert not delta, delta
    write('PRODUCTION_IDENTITY.json', dict(baseline=BASE, candidate=git('rev-parse', 'HEAD').decode().strip(),
          production_delta=delta, production_modified=False,
          core_driver_sha256=hashlib.sha256((ROOT/'tests/fpm/test_ppa_wu05_perch20_transaction_continuation.f90').read_bytes()).hexdigest()))
    print('SOURCE_MAP_PR_SURFACES_AND_SELECTION=PASS')


if __name__ == '__main__':
    main()
