"""Dependency-based review selection. Never grants scientific admission.

Only explicitly descriptive Markdown is cost-free. Unknown metadata, input,
runner and source changes fail closed. Shared-state hyperedges select joint tests.
"""
import argparse
import fnmatch
import itertools
import json
from pathlib import PurePosixPath

OWNERS = {
    'water': ['src/solver/*', 'src/adapter/mod_reference_richards*',
              'app/hybrid_water/*hydraulic*', 'app/hybrid_water/*polish*'],
    'crop': ['src/crop/*', 'src/process/*root*', 'app/hybrid_water/*crop*',
             'app/hybrid_water/*root*'],
    'evaporation': ['src/process/*evap*', 'app/hybrid_water/*evap*'],
    'heat': ['src/process/*temperature*', 'app/hybrid_water/*thermal*'],
    'drainage': ['src/process/*drainage*', 'app/hybrid_water/*drainage*'],
    'bottom': ['app/hybrid_water/*boundary*', 'app/hybrid_water/*aquifer*'],
    'tillage': ['app/hybrid_water/*tillage*'],
    'transport': ['src/process/*solute*', 'app/hybrid_water/*cde*',
                  'app/hybrid_water/age*', 'app/hybrid_water/original_age*', 'app/hybrid_water/*coefficient*'],
    'macro': ['src/process/macropore/*', 'src/runtime/*macropore*'],
    'transaction': ['src/transaction/*', 'src/kernel/mod_kernel_transactions.f90'],
    'restart': ['src/kernel/*persistence*', 'src/adapter/*restart*',
                'app/hybrid_water/*checkpoint*', 'app/hybrid_water/*native*'],
}
SHARED = ['app/hybrid_water/daily_host.py', 'app/hybrid_water/daily_coupling.py',
          'app/hybrid_water/experimental_project.py', 'app/hybrid_water/donor_adapter.f90',
          'src/runtime/mod_fmr_serialized_reference_backend.f90',
          'reference/swap-4.3.1/source-archives/*']
# Edges describe physical/caller dependencies, not merely USE statements.
EDGES = [('water', m) for m in ('crop', 'evaporation', 'heat', 'drainage',
                              'bottom', 'tillage', 'transport', 'macro')]
EDGES += [('crop', 'heat'), ('crop', 'transport'), ('heat', 'transport')]
HYPEREDGES = [set(v) for v in (
    ('water', 'drainage', 'tillage'), ('water', 'crop', 'heat'),
    ('water', 'crop', 'transport'), ('water', 'heat', 'transport'))]


def select(paths, active):
    active = set(active)
    unknown = []
    touched = set()
    for path in paths:
        parts = PurePosixPath(path).parts
        if not parts or path.startswith('/') or '\\' in path or ':' in path or '..' in parts:
            unknown.append(path)
            continue
        if any(fnmatch.fnmatchcase(path, p) for p in SHARED):
            touched.update(OWNERS)
            continue
        owners = {k for k, patterns in OWNERS.items()
                  if any(fnmatch.fnmatchcase(path, p) for p in patterns)}
        if owners:
            touched.update(owners)
        elif not (path.startswith('docs/') and path.endswith('.md')):
            unknown.append(path)
    blocked = bool(unknown or active - OWNERS.keys() or not active)
    impacted = touched & active
    joint = set(active) if impacted & {'transaction', 'restart'} else impacted
    pairs = [sorted(e) for e in EDGES if set(e) <= active and set(e) & joint]
    triples = [sorted(e) for e in HYPEREDGES if e <= active and e & joint]
    return dict(status='BLOCK_UNMAPPED_DEPENDENCY' if blocked else 'REVIEW_SELECTION_ONLY',
                unknown_paths=unknown, unknown_modules=sorted(active - OWNERS.keys()),
                module_recheck=sorted(impacted), interface_pairs=pairs,
                joint_state_tests=triples,
                lifecycle_recheck=bool(joint),
                model_periods_selected=False,
                evidence_reuse_authorized=False,
                instruction='Owner reviews domain, feedback, timing and evidence identities; selection is not PASS')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--changed', action='append', default=[])
    p.add_argument('--modules', required=True)
    a = p.parse_args()
    print(json.dumps(select(a.changed, a.modules.split(',')), indent=2))


if __name__ == '__main__':
    main()
