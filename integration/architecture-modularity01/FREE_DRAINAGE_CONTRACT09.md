# Free drainage09: explicit continuous constitutive and consistent solve

Baseline canonical edb590270a9c8d87c6a7f3b6066d195a1efbcd0c, evidence a3c11926b84.
Only this chat owns the shared Task2/HeadCalc change. PR2122 remains separate;
its current11bd125 head is not admitted here. Preserve the published water tag.

The original real113-cell case reproduces a conductivity jump at the legacy
relative-saturation shortcut:25.81471 above the threshold,25.006326743582 below
it. The original dhconduc also differentiates the smooth law on the flat branch.
The unchanged strict solve stalls at its minimum step. Scalar law output and
the failed earlier bare tangent are retained, not relabelled as successful runs.

Diagnostic ablations use the already existing b110_default_mvg_provider option
continuous_saturation_conductivity. Continuity with frozen interior conductivity
does not complete; a sign safeguard does not complete either. The existing
consistent_provider_conductivity solve with that continuous physical owner
completes35 actual native days and normal donor exit100 within the20second cap.
This is diagnostic evidence, not yet ordinary application qualification.

Implement generic optional constitutive-provider injection and an independent
consistent-conductivity numerical flag through the existing Task2 boundary.
The existing legacy state binding keeps original root, drainage, top and process
owners; HeadCalc consumes the supplied provider and its existing Jacobian path.
Do not add another physical formula or another state framework. Unselected old
calls and the published package must remain unchanged.

Expose an explicit experimental typed-original-continuous-mvg-v1 interface for
the qualified bottom7 scope. It selects the existing continuous MvG law and
consistent conductivity iteration; it is not equality with the old discontinuous
Ksat shortcut or the old frozen-K numerical trajectory. Keep the v1 bottom2/6
route and ordinary default unchanged. Reject unqualified hydraulic models,
tables, frost, macropores, hysteresis, transport and elasticity configurations.
All existing water, compartment, head, rollback and wall-clock gates remain.

Require actual ordinary builder/CLI O0/O2,35days, own prefix and cold continuation,
real refusal before caller recovery, unchanged accepted/private state, immediate
retry against an independent direct process, and complete native endpoints.
Qualify affected core/interface owners and preserve default/v1 and macro users
through explicit dependency evidence and selected real tests. Bind all results
to exact sources and retain failures and corrected-reference semantics. Integrate
only after selected CI and review disposition pass against current canonical.
No release or tag is authorized by this work unit.
