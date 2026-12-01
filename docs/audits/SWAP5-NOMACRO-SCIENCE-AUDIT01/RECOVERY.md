# Durable recovery and reproduction

Workstream: independent assurance. Work unit: SWAP5-NOMACRO-SCIENCE-AUDIT01.
Audit branch codex/nomacro-science-audit01; baseline306589fea3353cde0fe61d04d018d3bf93cef759.
Status: independent audit pass completed with explicit scientific/data limits.
All seven required reports and the claim matrix are present; three verdicts are
separate. No production file/interface/invariant was modified. Do not resume a
development repair under this audit identity or silently amend its criteria.

Actual evidence capsule SHA256 `b29cac8b884f840291185f664283f76ab8f07401f5adca9d02751047c9173f7a`;
bytes67199770; members2102. Its index verifies every
retained original byte and records all excluded reproducible compiler products.
The central accepted copy is committed on this audit branch. Retrieve the exact
blob from Git when a working checkout has been cleaned. Existing historical
archives remain at the pinned canonical; their source/manifest identities are in
evidence/input_identities.json and the historical/refinement records.

Read FINAL_DECISION.md, INDEPENDENT_FINDINGS.md and the machine-readable results
before doing any new work. Failure history includes incomplete full checkout
(safe Git rollback, rebuilt as sparse), initial sparse missing-project source
preparation, RIA kink-crossing stencils, observer harness namespace/newline/
boundary-parser issues, original invalid S_CONC output request, original Salt
grid/ini mismatch and derived TTUTIL line-length refusal. None is relabelled
as a positive physical test. Original raw successful/failed attempts remain sealed.

## Read-only calculations

From a checkout containing the pinned Git objects (output directories may be new):

```text
python -B independent_audit.py --repo REPO --output AUDIT_EVIDENCE
python -B extended_audit.py --repo REPO --output AUDIT_EVIDENCE
python -B historical_typed_audit.py --repo REPO --output AUDIT_EVIDENCE/historical_typed_independent.json
```

The scripts resolve fixed input objects by full SHA; they do not import developer
validators. The existing required reports/results can be reread without rerunning
models. To repeat raw-only fresh analysis, extract RAW_AUDIT_OUTPUTS.zip into an
owned registered build root and preserve relative paths recorded in execution.json;
`analyze_fresh.py --work BUILDROOT --evidence AUDIT_EVIDENCE` uses those originals.
Run the storage lifecycle first and keep Python bytecode disabled.

## Actual model experiment reproduction

Extract manifest-verified candidate-source.zip at the pin outside Git to RC3SRC.
All output directories must be new and registered. Python3.12+, GNU15/16 x86-64
gfortran/gcc/ar on PATH are required by the actual public route.

```text
python -B fresh_execution.py --source RC3SRC --work BUILDROOT --evidence EV/fresh-rc3 --stage rc3
python -B fresh_execution.py --source PINNED_CANONICAL_CHECKOUT --work BUILDROOT/canonical --evidence EV/refinement-v2 --stage refine
python -B salt_grid_followup.py --source PINNED_CANONICAL_CHECKOUT --work BUILDROOT/canonical --attempt v2 --evidence EV/salt-grid-followup-v2
python -B ria_execution.py --repo PINNED_CANONICAL_CHECKOUT --provider BUILDROOT/canonical/refine-provider --work BUILDROOT/ria --evidence EV/ria-boundaries-v2
python -B transaction_probe.py --source RC3SRC --work BUILDROOT --evidence EV/independent-transactions
python -B richards_observer.py --work BUILDROOT/canonical --attempt fresh --evidence EV/richards-observer-v6
```

Copy the audit scripts from their retained branch into your audit namespace;
the canonical production source itself must remain pinned. Actual original
execution.json files own exact arguments, input hashes, compiler source paths,
caps, return codes and timing. `exit100` is the direct original donor's normal
completion; the public Python route returns0. Do not mistake original exit0
with an error file for success. Do not use a resumed checkpoint under a new
source/input/toolchain identity. The direct observer has a complete source
inverse and separate read-only audit output; no build binding is edited.

Broader verification needs authentic original inputs, resolved physical AGE and
energy contracts and independent spatial/observation oracles. These are concrete
limits on certification, not a pending user approval request. Scientific unknowns
remain open even though this audit dossier is complete.
