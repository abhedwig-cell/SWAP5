# Explicit shared core operator and iteration selection

Status: designed after the independently preserved original67day result;
implementation and affected qualification pending. No new physical law.

The same physical flags used by selected509401Andelst must be selectable
through a public runtime-configuration module, without private test wiring or
a second Richards/runtime. Keep physical selection separate from numerical
iteration policy. Legacy constructors/defaults remain unchanged.

configure_fmr_macropore_core_operator(config,swkimpl,ok) requires a valid
constructed immutable standard config, SWKIMPL0and zero entry smoothing.
It changes exactly matrix_origin_conductivity=true, entry_head_gate=false,
perched_surface_connection=true. No geometry, material coefficient, optional
process enablement, source amount, history, state or parameterID changes.
Callers must declare the selected material identity before binding owners.
Unsupported selection returns false before changing the supplied config.

configure_fmr_macropore_core_iteration(policy,ok) opts into the existing
inner Richards exchange and perched tangent. Source-reduction retry is
unsupported in this conservative profile and refuses without mutation.
Preserve all numerical tolerances/counter limits. Only non-scientific stage
text diagnostics are disabled by this public selection; accepted scientific
flux/state observations remain available. No persistent field is added.

Qualification: current authentic own day65cold continuation must exactly
match the archived unmodified native endpoint O0/O2, with current fresh
residual/inventory and imported owner exact. Source/default181unit surface
remains unchanged except additive unreferenced module. Public negatives
cover unsupported matrix implicit mode, incompatible smoothing and
unsupported reduction without accepting a mutated declaration.

Limited representative process set is predeclared in
REPRESENTATIVE_CORE_CASES.json. It isolates unsaturated macro processes in
a manufactured10cmsoil column with a separate declared material identity;
it establishes process/interface behaviour, never historical field equality.
The original112cell5domain Andelst0to67.002supplies the authentic integral
water stress and perched/pond/day-boundary scope. Full480day/crop harvest/
output-history and canonical admission remain separately open.
