# Caller-local surface initial guesses

`numerical%seed_surface_outer` defaults false. When explicitly enabled, the
seasonal compositor retains only the last successful surface result within
one immutable caller interval. The first outer trial uses the original method.
Later trials call the surface owner's `trial_b2_shared_surface_from_previous`
with DISTINCT previous/result objects. That owner packs actual temperature or
native condensed-material enthalpy coordinates, projects current prescribed
temperatures, and falls back to the original solve on any rejected hint.

No inventory, root environment, resistance, original temperature or forcing
is copied from the previous result. All current physical equations and native
gates are reevaluated. Every caller entry, including a rejected-step retry,
constructs an empty local hint. The hint is never accepted state or restart
payload. Disabled mode also avoids copying result arrays. Output-only counters
report attempted/accepted hints; the surface owner reports fallback reasons.

`seasonal_probe 60 continuous-fog cached-origin reference-surface` and the same
EXACT executable with final `previous-surface` exercise actual Full Richards,
soil heat, two native cold PW31 stores, dry condensation and airborne fog.
Both independently check water/whole enthalpy stocks and exterior receipts,
then repeat the discarded trial exactly. Both modes take12 outer iterations;
the seeded mode uses11 successful hints. O0/O2 physical output words agree
within each mode. Across modes, maximum temperature difference is1.94e-8 C,
maximum component water difference2.67e-11 mm. Independent water error is below
3.7e-12 mm and enthalpy error below0.000187 J/m2, within unchanged strict gates.

Single same-executable measurements were12.425→0.920s atO0 and8.268→1.023s atO2
for this bounded fixture (including its repeated trial). This is not a regional
speed guarantee. Different Newton initial guesses may alter final roundoff
within the unchanged physical residual gate; byte equality across modes is
not claimed. Native chronological/restart checks and actual cost remain
separate gates before selecting a campaign execution mode.
