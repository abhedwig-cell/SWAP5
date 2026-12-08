# Energy18 actual original snow phase/enthalpy binding

Baseline actual canonical39ce2fde07fe21b2bc2a6110566eb9ab06d5b29d. Energy17
warm finite-pond qualification is admitted; phase/snow application and whole
crop/soil/atmosphere energy remain unqualified. Reuse its original proof and
the already qualified Energy13 caloric ledger without repeating model periods.

This work unit owns an actual production snow phase packet and its strict
binding to the existing caloric ledger. It does not invent a freezing curve,
cold-content model, atmospheric energy partition or balancing heat. It must
not promote this packet into complete coupled snow/soil application admission.
Required invariants include explicit physical ownership, trial/commit separation,
conservation, immutable evidence, source-bound reference and restart honesty.

## Source findings and required distinctions

Original SWAP.ZIP SHA256
1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151,
SWAP/snow.f90, and the admitted src/process/mod_snow_process.f90 own:

- Total snow water-equivalent storage S and retained liquid subset L; ice is
  S-L by this actual storage definition, not an inference from frost RFCP.
- Fixed snow temperature0C, liquid Cp4180J/kg/K, melting heat333580J/kg.
- Actual degree-day and rain melt contributions, then actual liquid drainage.
  The published melt output combines ice melt and liquid drainage. The existing
  component mass term named melt_internal_transfer is a transfer to the soil
  water system; it is not an authoritative ice-to-liquid phase-change amount.
- One original day per call, without a dt multiplier. Keep the existing exact
  one-day duration gate; do not silently rescale the reference equations.
- A scalar deficit clamp rescales total export and sublimation and resets
  inventories, without separately owning the resulting phase transfers.
- A warm-soil bypass can set total snow to zero while retaining old liquid or
  ignoring a simultaneous rain input. Preserve reference bytes and expose these
  cases as unavailable/inconsistent for phase science, never as closed energy.

An actual source-bound observation must distinguish the ice-melt operation
before drainage from the final mixed liquid export. Do not copy the melt formula
into a separate purported scientific oracle or reconstruct phase flux from a
stock residual. For deficit-clamped calls, phase ownership remains unavailable
unless a later explicit physical contract supplies and qualifies that operation.
For the warm bypass, publish phase data only when actual phase inventories and
transports are completely identified and balanced; otherwise refuse that packet.

## Shared production interface and preservation

Preserve the existing public evaluate_snow_reference_call signature and all
existing public type layouts. An appended optional argument is insufficient:
it can invalidate already compiled callers. Add a separate typed phase-query
entry; both public entries call one private implementation of the actual old
numerical body. The query captures operations in that body. No copied physical
implementation, second temperature solver, external I/O or hidden mutable state.

Record an exact source inverse for the wrapper extraction and read-only capture
statements. Preserve all old numerical statements and their ordering. Compare
default and queried outputs bitwise with the actual admitted baseline and an
actual original source-bound reference. Original legacy/default/native schemas
and closed owners remain unchanged. No global branch or old source owner is
projected onto a different HEAD.

The new phase observation identifies initial/final ice/liquid inventories,
actual ice melting, actual sublimation, actual liquid export, precipitation and
the original isothermal state. Missing/nonfinite/negative/ambiguous inventories,
unsupported duration, clipped phase ownership or inconsistent phase mass make
that packet unavailable. These observer refusals must not alter legacy outputs.
Keep raw potential melt/clamp/bypass roles recoverable as negative observations.

## Caloric binding and full local ledger

Use the existing Energy13 phase/mass/enthalpy component through its real public
interface. A water-equivalent depth-to-mass convention and all active caloric
properties must be explicit and source-identified. Do not manufacture historical
ice Cp: Energy13 already records its absence. Label supplied control properties.
The original isothermal0C model supplies inventory temperature, not incoming
snow/rain donor temperatures; those remain explicit required boundary inputs.

Represent liquid, vapor and ice separately. Ice-to-liquid transfer is the actual
observed melt operation. Sublimation transfers ice to vapor and exports vapor;
the vapor inventory may be zero while throughflow is nonzero. Liquid export
includes actual melted ice and drainage of rain/retained liquid. Never count the
whole published melt export again as phase conversion. Internal transfers add
no second latent source; enthalpy changes already contain their latent effect.

Require independently owned actual conductive and nonconductive external
energies and explicit availability/role markers. A degree-day parameter is
not a measured net-radiation/sensible partition. Do not define external heat as
the snow residual, infer it from the warm-soil threshold, or claim a missing
energy packet is zero. With known complete inputs, independently evaluate all
phase masses and the full local energy residual under unchanged Energy13
absolute bounds1e-12kg/m2 and1e-5J/m2 (=1e-9J/cm2). Otherwise report the missing
ownership or actual unbalanced candidate. No correction or tuned tolerance.

The observer and caloric binding are read-only trials: full input bytes and
shapes remain unchanged on success and refusal. No persistent state or new
checkpoint field is introduced here. This does not qualify universal private
water/crop rollback, phase equilibrium, snow cold-content evolution or full
original-project snow energy. Those require their own physical/state contracts.

The named caloric binding explicitly requires the E13 zero-C datum, supplied
Cp=[4180,1819,Cp_ice] and href=[0,2501000,-333580] in SI. Cp_ice remains supplied
and positive;2100 in controls is labelled artificial. Require an explicit
water-equivalent depth/mass factor. The phase query additionally exposes its
raw phase residuals and applies an unchanged fixed representational guard
1e-13cm before SI binding. Final SI mass and energy authority remains E13;
this guard does not change those bounds or produce a compensating source.

## Complete work-unit qualification

Persist this contract and production source before compilation. First use a
small genuine production O0/O2 driver: actual snow core/query, actual baseline
and original reference, actual Energy13 ledger; measured compile/link closure.
Cover retained liquid plus simultaneous ice melt and drainage, rainfall,
sublimation on/off, source availability, malformed state, missing heat/donors,
nonzero phase inventories, deficit clipping and warm bypass. Include deliberate
energy/mass failure and valid same-process retry with exact input invariance.
Reference controls are labelled, not historical measurements. No solver or
historical primary period is selected by this component mapping.

After local success, qualify only affected production interfaces on both native
Windows/Ubuntu O0/O2 and independently read original artifacts. Preserve raw
negative roles and actual source identities once centrally. Actual composed
current-owner C/genuineS/M admission remains required before canonical claims.
Do not call the work unit complete after source audit or local scalar tests.
Keep implemented/tested/qualified/admitted judgments separate and bounded.

SWTILL=1 with SWBOTB=9 remains excluded, with zero actual or negative selections.
Capacity is below the normal100GiB check after eligible own cleanup. No new
substantial local model campaign is selected; contract/source work and bounded
small component feedback must retain explicit cost/storage accounting.
