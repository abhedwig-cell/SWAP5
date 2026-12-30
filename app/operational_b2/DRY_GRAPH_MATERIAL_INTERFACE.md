# Selected dry-graph material input

The Shared analytic canopy allocation consumes `ec0`: zero on dry branch1,
`min(0,raw_gradient)` on branch2. The operational PW31 wet callback previously
received the raw gradient instead. Its own native signed allocation could then
demand condensate while the selected graph supplied zero dry liquid/ice.

At the actual Catforest13208400 s failure, pure-T iteration11 has a valid native
transfer root. The dry-temperature minusFD gives raw demand−1.90642607255e−7 mm
and correctly refuses the inconsistent PW31 material packet; base/plus demands
are positive. This is not a tiny-stock pivot failure. Sending selected `ec0`
reproduces the authoritative allocation exactly and all three native wet calls
pass. The actual CW6.363329717e−18 mm remains positive and unchanged.

`dry_graph_material_patch.patch_shared` changes both FULL and private-probe
callback arguments, without changing either native owner. Apply after the
operational wet/ground hooks, preferably before shared_probe (one call is then
copied into both paths); the already-split two-call source is also supported.
Raw gradient remains in the result and in the unchanged FINAL dry-sign gate.
Thus an off-graph Newton probe does not become an admissible physical endpoint.
Default context-free/reference code is unchanged.

O0/O2 tests rebuild all ten native wet dependencies at each opt and exercise the
actual packet, dry2, exact full wet area, empty and subnormal stocks, and signed
zero. Admissible native state/source/heat/E13 bytes remain exact. Explicit internal
allocation zero signs (`dry_condensation_mm`, and O0 `dew_mm`) can become −0
instead of +0, now matching the selected authoritative allocation. Raw streams
are retained; these bit changes are not concealed as byte parity. The changed
Shared owner also compiles O0/O2 and retains the same-opt context-free reference
stdout exactly (other dependencies frozen O2). Full chronological qualification
is still required.
