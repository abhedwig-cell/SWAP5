# Immutable FULL-ledger observer (component candidate)

Apply `full_ledger_observer_patch.patch_energy(owned_energy_copy)` AFTER `caloric_observer_patch.patch_energy`; optionally apply `patch_comparator(owned_comparator_copy)`. No canonical source or other generator changes. Git/link targets and unknown/repeated anchors refuse.

Opaque `phase_energy13_full_observer_t` has private readiness and a deep-copy ledger snapshot. `prepare_phase_energy13_full_observer(actual_ledger,observer,status[,ledger])` invokes ORIGINAL full E13 exactly once. Invalid admission leaves no ready handle. Queries `observe_full_specific_enthalpy_phase_energy13(observer,index,T,known,h,status)` and `observe_full_exterior_phase_energy13(observer,exterior,status)` have no mutable current-ledger argument.

One private native real128 h expression and one private native exterior assembly serve prepared and original queries. Original public observers still run FULL admission first in their original order; their specific-observer body and material-only factory are unchanged. The comparator creates one FULL observer per produced actual variable ledger, preserving all native phase admission and all 19 energy/11 water channels.

O0/O2 proof compares unpatched canonical E13, existing material-helper baseline, factored/default observers and prepared comparator. All eight 8344-byte vector files are exactly identical. Seven native cases include retained actual microstore, actual cold dry-ice condensation, rain/overflow and positive 1e-310 inventory. FULL E13 calls decrease 69 to 45, 70 to 46, 72 to 48: exactly 24 fewer per two-ledger comparator. Deep-copy mutation and invalid ledger/query/donor/NaN controls pass. No whole-model speed claim.

Reproduce `python -B app/operational_b2/tests/full_ledger_observer_run.py ALLOCATED_O0 ALLOCATED_O2 NEW_PROTECTED_PROOF`. Exact frozen-source/executable hashes and retained raw location are in FULL_LEDGER_OBSERVER_PROOF.json. No field jobs or production hooks were changed.
