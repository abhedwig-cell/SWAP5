# Energy13 explicit phase-enthalpy and mass/energy residual interface

Status: implemented and four-host qualified for the explicit caloric residual
component below; canonical admission pending. No phase equilibrium, coupled
legacy phase model or whole SWAP energy qualification follows from this status.
Baseline: 7d8363ca1340fddb7942b82f28127fee7cc0f2db.

## Source finding and ownership

The original SWAP source ZIP has SHA256
1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151.
Its snow.f90 explicitly uses melting heat333580J/kg and fixed snow temperature0C;
MOD_meteo.f90 computes lambda=2.501-0.002361*T MJ/kg. Original thermal water
heat capacity is4180J/kg/K. A linear caloric relation consistent with that
lambda expression has vapor-minus-liquid heat capacity -2361J/kg/K, hence
vapor Cp1819J/kg/K when liquid Cp4180 is selected. This is a derived candidate
caloric relation, not an already qualified historical vapor-energy interface.
Ice Cp is not supplied by those expressions and must remain an explicit input;
a labelled control value is not a historical soil measurement.

The original FrozenCond routine determines RFCP from temperature thresholds and
depth diagnostics. RFCP is not an owned ice mass inventory. The current vapor
native extension binds hydraulic/thermal history and domain; original HeadCalc
uses combined conductivity/flux. Neither provides the explicit complete phase
mass/enthalpy packet required below. Do not recover phase masses from reduction
factors, or arbitrarily split total liquid-equivalent flux by conductivities.
No original B1 source is changed by this work unit.

## Component boundary

Add a small independent read-only caloric/residual component, not a second
temperature solver. It evaluates a supplied phase trajectory and its actual
fluxes; it does not invent a freezing curve, vapor equilibrium, heat flux,
phase partition, donor temperature or legacy inner rollback guarantee.
Existing energy kernels, state/restart schemas and application selectors remain
literal. No active vapor/frost/snow application is enabled by this component.

The explicitly selected active phase catalog contains unique, ordered IDs:
liquid water1, water vapor2, ice3, dry gas4. Allocate state/flux rows only for
those phases. Parameters provide common reference temperature and allowed
temperature interval, and for each active phase constant Cp[J/kg/K] and reference
enthalpy[J/kg]. All coefficients are required; there are no active-phase defaults.
For coexistence, water phase enthalpy contrasts must remain positive in the
declared interval: vapor>liquid>ice, and vapor>ice when both are active.

    h_p(T) = h_ref,p + Cp_p*(T-T_ref).

Inputs use SI amounts per area: masses and oriented step-integrated phase
transports in kg/m2; energies in J/m2. Required arrays are initial/final mass
[phase,node], initial/final node temperature, fixed solid sensible capacity
[node], signed downward phase face transports, nonnegative external phase
source/sink amounts, explicit incoming source/boundary donor temperatures and
nonnegative internal transfer amounts[from_phase,to_phase,node]. Diagonal
transfers and water/dry-gas transmutation are invalid. Availability markers and
phase/conduction owner identities are mandatory; missing is not zero.

Internal transfer carries no independent external latent heat. Its latent effect
already appears in the changed phase inventory. Each phase must satisfy

    M1-M0 = face_in-face_out + external_in-external_out
            + internal_transfer_in-internal_transfer_out.

Water species and dry-gas column balances are also reported. Use absolute
mass limit1e-12kg/m2, with no adjustment of the original hydraulic tolerances.

Solid and all selected phases share the supplied local node temperature:

    U_i = Csolid_i*(T_i-Tref) + sum_p M_p,i*h_p(T_i).

Energy transport uses actual phase mass times phase enthalpy. Internal and
outgoing donors use final node temperature; incoming donors must be available.
Add actual signed conductive-only face energies and declared direct cell heat.
The operator reports local and column residuals of

    U1-U0 = conductive_in-conductive_out + phase_enthalpy_in-out
            + external_phase_source_enthalpy-sink_enthalpy + direct_heat.

The absolute energy limit is1e-5J/m2, exactly1e-9J/cm2. Calculate inventories,
transport and sums in extended precision; published diagnostics must remain
finite and meet their explicit representation checks. No residual correction,
mass correction, inferred external heat or adaptive tolerance is permitted.

Conductive energy role must be explicit. Legacy apparent thermal flux is allowed
only in the old liquid/dry-gas catalog. With active vapor or ice, require a
separately owned pure-conduction flux; unknown/apparent latent overlap is refused.
Solid capacity must be declared sensible-only. This prevents silently counting
latent heat both in an apparent heat coefficient and in phase enthalpy.

Invalid properties, shapes, missing data or unsupported roles yield no evaluated
ledger. A well-defined but unbalanced candidate yields diagnostics with
admissible=false. It returns no updated physical state and never changes inputs.
Only closed mass and energy may set admissible=true. Phase equilibrium and whole
SWAP energy qualification remain false: a future coupled owner must provide and
qualify those physical relations and native transaction/state identities.

## Proportional qualification

Persist before compilation. Use a small actual production driver, independent
100-digit reference and measured compile/link closure, first O0/O2 locally.
Cover closed sensible transport, adiabatic evaporation/condensation, isothermal
melting/freezing, sublimation, liquid/gas counterflow, source/sink donors,
enthalpy-reference gauge invariance and phase-specific mass balances. Failures
include missing active inventory/donors/energy, unknown or duplicated phase IDs,
transmutation, wrong latent sign, unsupported apparent-heat overlap, malformed
shapes, nonfinite/out-of-domain data and late imbalance. Same-process retry and
complete request byte/allocation invariance remain explicit requirements.

Reuse original accepted E12 primitive input/temperature bytes for the liquid/
dry-gas mapping where applicable, converting actual volume transports and
inventory with the original1000/1.2kg/m3 densities. Do not rerun model periods.
New phase tests are labelled controlled caloric trajectories, not field inputs
or evidence that legacy Snow/Frost/vapor has a complete physical energy model.
Select targeted portability/source admission only after local evidence exists.
SWTILL1/SWBOTB9 has zero model or negative selections.

## Observed qualification

Science eb3c313e848612db22fd87c590d84931852c3165, run47927543208, completed
successfully on Windows/Ubuntu O0/O2. Each original HTTP artifact independently
provides27 physical controls,29 refusals and48 exact accepted E12 trajectories
fed to the new ledger only. All104 query inputs remain byte-identical across
evaluation; a separate accepted control has identical before/retry output in
the same process. Maximum independent residual is2.2212325434664121e-9J/m2.
No thermal/historical period was repeated. The original source tree and default
B1 model remain literal. Initial local control wall time was about98seconds
per optimization, including executable startup and filesystem overhead, rather
than the initial under30seconds estimate; the compile closure remains one
production module and a driver. No tolerance or physics was changed for timing.

Original raw custody is e3a5079dbd13a19a52d898504ad2f7c17e3a6123,
ENERGY13_RAW_V1.zip,4392094bytes,2085members,
SHA256 2f27979b0d73c90a1db34fc72ca9d37bcbd32ab0c1937d420575efce32f10e4f.
The original E12 archive stays once at f8fbe82c; it is referenced, not copied
into this raw archive. Original decoded CI logs are retained losslessly as JSON
strings; adjacent .log files are normalized viewing copies. The driver digest
is its canonical generated text; actual compiler input line endings and binary
bytes are separately retained in each original HTTP artifact.
