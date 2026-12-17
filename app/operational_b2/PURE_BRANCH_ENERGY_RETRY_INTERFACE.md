# Pure-branch caloric input retry

`pure_branch_energy_retry_patch.patch_pool(owned_frozen_pool)` adds the execution-only
`b2_phase_pool_parameters_t%numerical_pure_branch_retry`, default `.false.`.
Apply after the existing pool/probe/material generators. Rebuild every dependent
module; this adds a field to a nested public parameter type. No main binding is
included in this component commit. The later operational opt-in must be explicit.

The original FULL body runs first. Only an unproduced `B2_POOL_ENERGY` result with
native PW31 status 0 and an actually evaluated E13 `PE_ENERGY` result may request
one local transaction from the identical parameters, S0 and forcing. The retry
recomputes the original total-ledger temperature; it never reads the shifted
temperature of the failed candidate as its target.

For exactly positive pre-drain mass and a finite pure-branch temperature away
from zero, the private retry forms the native caloric input as the represented
native reference mass times the **same existing private E13 enthalpy observer**
at that temperature. This avoids subtracting two much larger vapor energies and
then dividing their cancellation residue by tiny mass. The native PW31 trial and
the original exterior/transfer/full E13 assembly still run. Only a fully produced
retry replaces the old failure; otherwise the original failure is retained.
There is no second EOS, mass threshold, stock floor, external heat adjustment,
stream alteration, or tolerance change. Empty and mixed-plateau alternatives do
not execute. Successful original calls are returned untouched.

Numerical probes retain their original route. No failed probe becomes FULL, and
no `full_matches` or gross comparison is relaxed. Probe/FULL differences may
still refuse a solve. Material-context identity stays the native EOS identity;
the new field is work policy, not a caloric material property. Contexts copy the
whole parameter value, and no scientific state/result cache is introduced.

The captured public Brat q5+/- wet-callback packets reproduce their exact original
E13 errors. The pre-drain pool amounts, Q, sources, transfers and initial stocks
are checked wordwise. A successful canopy callback subsequently applies its
unchanged analytic retained-stock assignment; this final stock is compared to
the original analytic `storage_end_mm`, not the failed pre-assignment receipt.
Normal default and opt-in physical streams are 8,888 bytes exact per optimization.
Cold/mixed/empty/subnormal and invalid/oversupply controls remain unchanged.
The proof is a native component proof; no field crossing or population GO follows.
