# Next physical modularity boundary: optional macropore executor

Exact inspected actor: `790cd7ad2e952a9ef4453a9966c0f815e68b3c71`.
Current work: complete existing ownership19/builder20 composition before changing the shared backend.

## Actual coupling

The successful ordinary application build is dependency-aware but retains the complete shared physical object set. The Hupsel five-day manifest includes the concrete macropore runtime and rate modules even when macropores are inactive. This is a compile/link dependency, not proof of execution or allocation.

At the inspected actor:
- `app/solute_project/main.f90:24` directly imports the serialized reference backend.
- `src/runtime/mod_fmr_serialized_reference_backend.f90:193-196` imports the concrete macropore configuration, forcing and runtime/result/policy types.
- Lines 888-892 embed macropore configuration, policy and concrete runtime in the backend. The configuration is allocatable; policy and runtime are direct components.
- Lines 6160-6285 contain the active-macropore path, with four concrete calls to the macropore runtime, two state variants, optional covering parameters, reduction continuation, pond return, numerical retry and transaction diagnostics.
- The inactive branch at 6286 continues through the selected matrix solver, with no direct call to the macropore runtime from this branch.

This explains why a literal compiled-source PERF01 guard can reject changes to the optional macropore implementation even though the macro-off matched-opt model outputs are exact in the finite five-day witness. It does not by itself prove general inactivity or safety.

## Proposed next implementation (not yet implemented)

Extract the optional executor behind a low-level use-neutral abstract execution contract in the common runtime/application boundary. The physical implementation belongs to its macropore module, and the composition root binds it only for enabled configurations. Do not copy the Richards solver or construct a parallel matrix implementation.

First isolate the four call variants through an explicit request/result seam without changing transaction order. Keep physical state and reduction continuation owner with the accepted state; the executor returns trial results and does not commit them. Preserve the existing optional covering arguments, returned-pond ledger, retry semantics, solver diagnostics and physical state layout. Do not move crop/thermal or restart codecs in this step. Then examine remaining concrete type references and use-neutral receipt extraction. Only claim independent macro-free linking after measuring the actual link closure without concrete macropore providers.

## Acceptance

1. Focused real inactive and active dispatch tests using the unchanged production solver and selected state variants, including covering/non-covering, reduction/no reduction, a rejected trial, and independent consecutive workers.
2. Own cold restart and unchanged water, pond return, macropore and solute budget checks, exact matched-optimization native trajectories within the existing accepted scope.
3. Prove a macro-free application compiles/links without the concrete executor and optional rate modules, or explicitly record remaining unavoidable shared type/provider dependencies. Runtime inactivity alone is insufficient.
4. Preserve source evidence and the existing literal historical PERF01 guard. Do not promote the inherited O0/O2 divergence to acceptable without a separate reviewed scientific decision.

The next implementation is deliberately deferred until the existing source composition and paired witnesses are reconciled, to avoid invalidating them with a second shared-backend edit.
