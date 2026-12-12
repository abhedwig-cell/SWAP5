# Hydraulic water and caloric phase inventory binding

This next step reuses `mod_phase_energy13`. It adds no caloric equation or
phase-equilibrium solver. A hydraulic producer and a phase-inventory producer
must describe the same column/context, generation and generic time interval.
Their per-cell total water inventories, in kg/m2, must agree at both endpoints.
Total water includes every represented liquid, vapor and ice phase, and excludes
dry gas. An explicitly liquid-only hydraulic receipt cannot certify this total.

The completed coupling receipt also binds every signed face amount and each
gross external source-in/source-out amount. These are step-integrated kg/m2,
with the same orientation as E13. Their knownness is explicit. The hydraulic
receipt must independently satisfy its own per-cell water budget within the
unchanged `1e-12 kg/m2` limit, including when several individually acceptable
binding differences could otherwise accumulate. Equal extra in/out flows or
throughflow cannot be certified from endpoint inventories alone.

The binding evaluates the unchanged caloric request and independently checks the
two producer inventories. A balanced column sum cannot hide opposite local
inventory errors. Unknown phase partition, missing active donor temperature,
stale context/time or inconsistent phase inventories refuse. Rejection publishes
no admissible caloric ledger, including when a caller reuses a previous result.
Neither producer input is modified. The component has no saved state or I/O.

This interface does not manufacture ice from RFCP and does not assert a soil
freezing curve. A real soil phase producer, its hydraulic convention, constitutive
law and physical data still require qualification before runtime integration.
The original B1/default model and existing release routes stay unchanged.

Affected architecture invariants: 1, 2, 3, 5, 7, 9, 13, 21, 22. The existing
caloric kernel owns the arithmetic; producers own state, this binding owns only
read-only coupling validation, and diagnostics distinguish refusal from an
admissible bound observation. This is not a new whole-SWAP energy qualification.

`SWTILL=1` with `SWBOTB=9` remains excluded from all model and negative selections.
