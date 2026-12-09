# E30 — actual atmospheric phase enthalpy in the daily snow/soil application

Prospective contract. Baseline is actual canonical metadata
b40793c41081a890063c6380f4e54b3c447a6bc1, admitted E29 code
c9acada917a1e5aa6436de12381aafb92e4cf0ba. E29 science is closed at
32c7c8c6ccf08a48a7abd6c8c43d2b9f2bb91e0a / run48177005121.
No E30 compiler or production model has executed when this contract is written.
The root migration remains active after the closed bounded E29 batch.

## Actual missing interface and preserved equations

E29 admits signed snow/soil contact but explicitly rejects atmospheric snowfall,
rain and sublimation in its full daily application. E18 already owns the
original observed ice/liquid operations and their explicit caloric law. Reuse
those literal equations and original source-bound observations. Add the missing
daily external phase-enthalpy join and cumulative native ownership. This is a
separately selected composite interface, not a second soil solver, an old B1
numeric bug claim or permission to promote global historical equivalence.

Original snow total water-equivalent storage is S, retained liquid is L and ice
is S-L. Snow inventory temperature is the original zero C. Source-observed ice
melting differs from the original mixed melt/liquid-drainage output: do not infer
either from a stock residual. RFCP is never an ice inventory. Keep deficit-clipped
or inconsistent/ambiguous phase calls unavailable, including the original warm
soil bypass. Never clear an unsupported soil phase flag to pass an interface.

Scope remains bare warm liquid/dry-gas soil, positive snow ice at both day
endpoints, original daily Snow exactly once outside water retries, no frost,
soil vapor, macropores, tillage, crop, solute, irrigation, pond or runoff.
SWTILL=1 with SWBOTB=9 remains excluded, including negative model selections.

## Units, datum, signs and external terms

Keep the admitted explicit caloric datum and properties:
liquid Cp4180, vapor Cp1819 J/kg/K, liquid href0, vapor href2501000 and ice
href-333580 J/kg at zero C. Ice Cp remains a required identified input; the
control value2100 is not a historical measurement. Mass conversion is explicitly
10 kg/m2 per cm water equivalent. No active unknown property/donor/heat is zero.

Snow inventory U_s=-333580*10*(S-L) J/m2. Required independent incoming snow/rain
donor temperatures are Ts and Tr. Actual external atmospheric phase enthalpy is

    Q_phase = 10*GSNOW*(-333580 + Cp_ice*Ts)
              + 10*SNRAI*4180*Tr - 10*SUBL*2501000   [J/m2].

These are actual source-observed incoming ice/rain and outgoing zero-C vapor.
Ice-to-liquid and ice-to-vapor transfers are internal phase changes already
represented in inventory. The original liquid export enters the soil once at
zero C. It is an internal mass join and has zero enthalpy at this datum, not a
second latent source. Do not equate total original melt to ice phase change.

Prescribed independent atmospheric heat Q_atm stays separate. Signed soil contact
Qss=K*dt*(0-Tsoil_new(1)) is positive into soil; snow gets its opposite. Neither
contact nor the internal liquid transfer appears in the combined external sum.
Do not infer missing Q_atm from melt, an achieved temperature or any residual.

Accumulate actual elapsed duration, top-water amount, contact and soil external
enthalpy as pending work. Independently reconstruct the daily/whole-period
combined endpoint inventory and external transfers. Snow receives Q_atm+Q_phase;
its net conductive transfer is separate. Both compartments and every soil cell
must pass independently, as must the combined day and all cumulative prefixes.
Keep E08 1e-9 J/cm2 and E13 1e-5 J/m2 energy and1e-12 kg/m2 phase-mass limits.
Original water stopping tolerances and TIME-EVENT-CLOSURE-01 stay unchanged.

## Prospective manufactured selection

Use the existing original Hupsel soil coefficients, hydraulics, snow coefficient
.3, initial snow22 cm and original lower hydraulic6/thermal1. Select four actual
May days, with explicit daily weather/forcing changes before production:

1. Air-2 C,10 mm snow precipitation, ETref0; independent snow donor-2 C,
   atmospheric heat42000 J/m2, zero contact. Fresh ice warms to the isothermal
   inventory; the atmospheric ice enthalpy remains a distinct negative term.
2. Air2 C,2 mm rain, ETref0; independent rain donor2 C. Original rain melt and
   retained liquid become active. First water/phase pilot uses contact0 and fixed
   heat2001480 J/m2; the joint contact control uses fixed heat0 and K20 J/cm2/K/day.
3. Air2 C, rain0, ETref0; contact0 and fixed heat2001480 J/m2. Retained liquid
   persists through a complete native restart and forcing/contact transition.
4. Air0 C, rain0, ETref1 mm/day; original bare SWETR1/SWCFBS0 demand and
   SWSUBLIM0 give the declared sublimation control. Prescribe independent heat
   2834580 J/m2 and contact0. Verify the actual demand and source operation;
   an unexpected amount refuses this manufactured selection, never adjusts heat.

All donors, heats, rates and weather values are labelled manufactured controls,
not measurements, fitted historical coefficients or reconstructed field forcing.

The first new pilot establishes actual water/event packets for this new forcing,
not a repeated old qualified period. Before executing the joint control, reuse
those packets in the independent 100-digit soil residual operator. Use its affine
response to choose a uniform initial temperature supplying the predeclared
200.148 J/cm2 contact transfer on day2. The target and external heats above are
fixed before either production run; no production caloric residual selects heat.
Require 0<Tinitial<=50 C and exact actual pilot/joint water/event packet equality.
An invalid response/feedback refuses the selection; no tolerance is widened.

Reuse the same actual compiler products for the initial-temperature association
only after proving that the producer and runtime cases emit identical complete
numerical sources. Keep the original BUILD and input inventory literal; a new
explicit runtime association belongs in the immutable checkpoint binding.
Do not reassign the actual compiled source or overwrite an old build receipt.

## Transactions, native state and controls

Keep accepted physical/cumulative state untouched until every complete-day
phase, soil and combined check passes. Snapshot only closed accepted days before
opening the native writer; never serialize pending work, opaque descriptors or
scratch. Use a new model/schema identity with exact source/build/input/forcing
binding. Existing native readers and old schemas remain literal.

Select cold cuts after day1 (before joint rain/contact) and day2 (nonzero retained
liquid), and full continuation through sublimation. Compare entire result.end
and macro.bin, all relevant physical packets and cumulative origin ledgers.
Select actual late post-thermal refusal with accepted owner bytes unchanged,
same-binary/forcing clean-worker retry, wrong heat, unknown incoming snow/rain
donors, unsupported/pending native and coherent malformed native controls.
Distinguish accepted-state isolation/clean-worker restore from same-process
restoration of every original water/crop private substep or work vector.

A: inherit exact E08/E13/E18/E29 equations and source/compiler/object identities.
B: qualify the changed actual atmospheric phase packets, signed external sums,
liquid reservoir, input association, events, accepted owner and full native joins.
C: the new short four-day accumulation/rain/liquid-history/sublimation regime,
including the higher-order active rain/contact/soil-heat control above. Do not
claim this composition from pairwise proofs alone. Native Windows/Ubuntu O0/O2
selection follows successful local feedback; original HTTP must be independently
read and preserved once centrally before actual C/genuine-S/M admission.

Affected invariants:3,4,5,7,9,13,21,23,25,26,29. No general kernel/schema rewrite,
new freezing curve or private-ABI production observer is selected. Whole original
Snow, soil freezing/equilibrium, universal private water/crop rollback and global
historical scientific equivalence remain NOT_QUALIFIED until matching evidence.

## Actual bounded native result (2026-12-09; code admission pending)

Scientific source d17d3748246e3c41144975e61a41214ef8ec38d4, original run
48190119783, passes Windows/Ubuntu O0/O2. Independent original-HTTP reader
992fa48f021347eb8b0ba971fc4b03b599d896ce checks 87 linked objects,681 imported
original files,241 retained predecessor files and20 numerical source bodies
per context, with no compiler or production model execution. The maximum
full-prefix energy residual across positive native windows is
8.782067806060983e-11 J/cm2 against the unchanged1e-9 gate.

Both native cuts, including retained liquid0.2cm after day2, reproduce complete
result.end/macro.bin and physical suffixes exactly within each context. Seven
actual live refusals and six actual decoder roles preserve their original raw
identities. Late rain/contact and sublimation refusals preserve accepted owner
bytes; a clean worker retries from the exact complete checkpoint. This does
not establish restoration of all original private water/crop work vectors.
No B1 numerical correction is justified by these bounded results. Whole original
Snow, phase equilibrium and historical scientific equivalence remain unqualified.
