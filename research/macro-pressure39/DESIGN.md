# MOD39: local-coordinate wall potential and contact

Baseline: cd00a529353ceeb01e0e265d79c9fd1a33f41920, following MOD38 independent pressure pulse failure.

The wall kernel and its consuming tangent branch currently subtract absolute
hydraulic levels after adding the cell elevation to the matrix pressure head.
This can quantize the difference, in particular close to equilibrium. Evaluate
the macro level relative to the cell centre first, then subtract the pressure
head. Express wall-contact boundaries and history geometry in those same
coordinates so the direction, contact and cap/tangent branches remain consistent.
This is the same continuum constitutive law, no interface or parameters change.
No solver tolerance, time stepping, state commit, restart or balance rule changes.

Scope: research candidate; the independent pulse is not field qualification.
Re-run existing wall-component and public project tests, including independently
checked stock balances and cold restart, before considering admission. Original
Andelst trajectory and affected canonical preservation gates remain separate.
