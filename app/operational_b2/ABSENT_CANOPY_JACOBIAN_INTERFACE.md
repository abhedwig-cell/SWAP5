# Strictly absent canopy: numerical Jacobian eligibility

`absent_canopy_jacobian_patch.patch_shared` operates on an owned frozen Shared
copy after previous-J/carry, before transfer-cache/profile. Recompile all users
of the request type. The additive request option
`operational_absent_canopy_jacobian` defaults FALSE. Existing chord, previous-J
and constitutive-probe flags must also be enabled; no caller file is changed.

The extension requires exact zero LAI, cover, canopy capacity, initial canopy
storage and captured phase precipitation, with no allocated wet context. The
actual ground context and a successful current numerical ground probe remain
required. No wet receipt, phase state or numerical probe is manufactured.

The existing 35-entry regime key is retained. Absent-canopy class/empty slots
9/13 are explicit sentinels -1/2. Wet/dry material, storage, root-transpiration,
wet throughfall/overflow and dummy wet/dry temperature slots are deterministic
zero. Current ground class/bare/phase endpoint/drainage/evaporation limitation,
ground and air signs, air phase, fixed columns and selected branches retain the
original meanings. An absent key cannot match a finite-canopy key.

All original first-FD, single alpha=1 lagged-matrix merit test, singular/pivot/
merit/key refresh, one-step chord lifetime and final fresh FULL numerical/native
agreement checks remain unchanged. Current FULL PW31/E13, physical sign and
outer receipt/root/water/heat admission remain authoritative. This is numerical
search work reduction, not a physical model or tolerance change.

The component fixture exercises genuine native bare ground, rain and cold snow
roots with complete phase/gross payloads, current-request changes and bad/missing
Jacobian hints. Component timing or evaluation reduction is not a full-column
or population throughput qualification.
