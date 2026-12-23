# Original fixed crop and first daily boundary

This batch qualifies the original Andelst **water-only** trajectory from the
original initial state to day1.002. It does not qualify the original SWHEA1 heat
application, the complete period, day65/66, a second application or admission.
The central raw archive and receipt are `PRIORITY04_DAY_BOUNDARY_EVIDENCE.zip`
and `PRIORITY04_DAY_BOUNDARY_RECEIPT.json` on the scientific evidence branch.

## Existing owners and source equations

The input selects CROPTYPE1, IDEV1, LCC232, SWRD1 and SWRDC0. Existing
`mod_crop_fixed_phenology` proposes one biological day: DVS increases by2/232,
capped at2. Existing AFGEN-compatible tables supply LAI, crop factor and root
depth. Existing static root distribution integrates the prescribed relative
density and resamples it to the current root depth. It is not a uniform profile.
Existing canopy evaluation supplies `1-exp(-KDIR*KDIF*LAI)` and the selected
unit CO2 factor. Canopy capacity is SICCAPLAI times LAI.

`mod_crop_fixed_forcing_view` only composes those existing interfaces. It has no
calendar, file reader, soil solve, state commit or persistent mutable history.
The selected test fixture reads immutable source inputs and resolves the exact
first daily boundary; it is not a second production runtime.

An opt-in oracle calls original `cropdevelopment(3)` once after capturing the
first prepared request. It captures a **component proposal**, not an accepted
soil step or completed original model day. Source DVS, LAI, CF, capacity, root
depth and cumulative root profile match the existing typed components. The
root profile is byte-exact. An explicit8epsilon bound covers decimal reader
rounding only; solver and mass criteria are unchanged. IDEV1 does not consume
TBASE for development. The observed original TBASE/temperature sum are diagnostic
bytes, not a normative mode1physical input.

## Actual weather and source intersections

The existing daily weather reader supplies original `andelst_meteo.998` ETref:
Jan1 is0.368mm/day and Jan2 is0.1314mm/day. The actual detailed rain interval
crosses midnight: rate0.1999999999955136cm/day from day0.8664999999964493 to
day1.0169999999998254. Split this source at day1 so daily process parameters
remain constant within each bound canopy window. Preserve actual canopy stock;
do not reinitialize SICACT at the daily event. The full original DATE3/HAQUIF
table replaces the initial two-point fixture. Jan3head-70.2cm is required for
the Jan2 aquifer trend; clamping at Jan2head-80.5cm is invalid beyond day1.

Each accepted atomic origin still executes the existing root and ordinary
drainage owners. All accepted intervals enforce fresh full residuals, the
existing allocated mass budget and independent matrix/macro/combined canopy
inventories. Original iteration, retry, DTMIN and DTMAX limits stay unchanged.
No flux reduction is introduced. Ordinary drainage remains zero in this
selected first-day trajectory; this is not an active-drain field qualification.

## Exact checkpoint phase

Write native version3 at committed clock1.0, with the old source window complete
and **before** applying the next daily forcing. All owned matrix, macro,
Boesten and canopy histories remain in the existing water-state envelope.
For this fixed IDEV1/SWRDC0 fixture, reconstruct the next daily crop view from
that clock and identical pinned calendar/weather. Warm and fresh cold processes
then apply the same one day proposal and advance1.0to1.002. O0/O2 checkpoint
bytes and both final bytes are exact. Repeated resolution at the same clock
does not advance development again; rewind/unsupported day requests fail
without publishing a new crop state.

This does not extend the general production crop checkpoint contract. Input
manifest binding, production application bootstrap, rotation/harvest,
adaptive/stateful crop, cumulative output history and production placement of
the interval-budget allocation remain explicit integration work. This boundary
has increasing canopy capacity and does not qualify capacity loss/harvest.
