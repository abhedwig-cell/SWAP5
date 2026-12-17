# Current material-coordinate numerical hints

`material_coordinate_hint_patch.patch_shared(path)` adds the request logical
`operational_material_coordinate_hint`, default `FALSE`. Apply after the
operational wet/ground hooks. For a previous-Jacobian build apply after its
Shared-probe/quasi-Newton/previous-Jacobian hooks, before transfer-cache and
profiling hooks; already-profiled frozen donors are also supported. Also call `patch_ground(path)` on the generated combined
wrapper: its discarded scalar SEARCH explicitly resets this flag to `FALSE`.
The request layout changes; rebuild **all dependent native objects**.

With `TRUE` and a present initial guess, wet/ground contexts must already select
chart 1 (physical temperature) or 2 (native specific enthalpy / liquid Cp).
The native decoder validates each material coordinate; chart 2 is not replaced
by S0 or the automatic half-ice seed. No initial guess delegates once to the
complete original request with the flag `FALSE`, including all internal retries.

Opt-in `trial_b2_shared_surface_from_previous` selects prior produced chart and
target-temperature/phase metadata on **copied current contexts**, encoding chart
2 with the current native enthalpy observer. No previous inventory, forcing,
provider, transport coefficient or root flux is imported. Unusable packing or
an unsuccessful seeded solve enters the original current request with the flag
`FALSE`. Every returned physical result still requires the original full native
PW31/E13, residual, strict branch, phase and outer admission checks.

Component tests are separate from field qualification. No active field image
or accepted state is changed by installing this opt-in generator.
