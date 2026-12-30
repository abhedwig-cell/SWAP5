# Experimental native Darcian top-face gate

**EXPERIMENTAL_NOT_QUALIFIED.** Owning scope is the new optional evaporation
capacity provider and B2 application composition, not production solver admission.
Arithmetic remains the default. No SWKMEAN7 switch, internal-face conductivity,
signed rainfall/infiltration boundary, native MvG formula or accepted-state
transaction interface changes.

`mod_b2_darcian_surface_capacity_provider` extends the existing abstract capacity
contract and calls `evaluate_b110_default_mvg_conductivity` for every quadrature
point and endpoint. For positive upward q, the homogeneous top-half-cell relation
is d=integral(hs,hn) K/(K+q) dh. Log-suction64point Gauss-Legendre and bracketed
bisection use the gravity-free integral as the upper bracket. No K floor,
arithmetic fallback or evaporation-total tuning is introduced. Atmospheric head
is the existing B110 constant -275000cm. No-positive-upward branch returns zero
cap, not a zero signed hydraulic flux. The diagnostic tangent is not a full
coupled Jacobian or a derivative at the clipped hydrostatic kink.

Supported: finite dry heads<=-.01cm, positive distance, standard main-drying
homogeneous MvG over the face. Ponding, frost, macropores, nonzero air-entry head,
different wetting alpha, elastic storage and conductivity extension/tail options
are explicitly refused. This local face assumes no storage or vapour transport;
it is not a layered replacement for transient Richards transport.

CLI arguments retain positions1CASE,2FORCING,3NEW_OUTPUT,4maxstep,5restart.
An explicit '-' in position5 denotes no restart. New optional position6 is
`arithmetic|darcian`; omitted mode remains arithmetic. Mode is retained in
capacity_mode.txt. Darcian restart is refused before output creation until
physical-mode identity is persisted in the native restart contract. Arithmetic
restart meaning is unchanged. Caller provenance must include physical mode.

```
python -B app/b2_native/build.py <registered-build> --opt O2
b2_native CASE FORCING NEW_OUTPUT 900 - darcian
python -B tests/b2-native/darcian_verify.py <registered-provider-build> --opt O0
python -B tests/b2-native/darcian_verify.py <registered-provider-build> --opt O2
```

## Completed local evidence

46 provider cases per optimization include18 manufactured steady profiles,
hydrostatic/non-upward zero capacity, dry-domain refusal and frost/macropore/
ponding refusals. Independent160point standard-MvG quadrature gives maximum
relative flux error1.60e-12; manufactured flux error7.11e-13. This independent
Python oracle is test-only and does not enter the native executable.

Actual Helsinki52cell18h forcing/state application completes72steps for both
routes, with E3.555419553mm and T3.178503617mm. Capacity is nonbinding, so equality
is a valid negative control, not proof of improved ET. A separate explicitly
controlled initial-pressure scenario sets every initial head to-30000cm; original
forcing, material, temperatures and root parameters are retained. It is not an
observed drought profile or actual historical checkpoint. Soil E becomes
0.635272584mm arithmetic versus0.505931822mm Darcian; T=0 in both. The numerical
capacity difference does not establish which route is scientifically preferable.

All eight applications (two scenarios, two routes, two optimizations) pass
independent accepted-state water/caloric stock, boundary, component transport and
root-sink audits. O0/O2 interval/profile/material/initial-state/final-restart bytes
are equal within each scenario/route. Maximum absolute whole caloric residual
is0.1143J/m2 over18h; water residual is below5.65e-10mm. Default omitted mode and
explicit arithmetic produce identical outputs; invalid mode and Darcian restart
are explicitly refused. Raw source, executable, command and result evidence is
retained in SYMPHONICA's native-runtime-r3Darcian package.

O0 CLI compilation began at gitHEAD f77a480 with the pending Darcian postimage;
its complete recorded source-hash map is identical to O2 built at committed
e06b2ab9b7a. This distinction is retained rather than rewriting the build receipt.
Provider tests were run after source persistence. Documentation-only commits do
not alter that source closure. No Linux, spatial convergence, winter, rain or
full669-day qualification is inferred from this bounded gate.

## Leaf resistance correction

Separate source correction f77a480bcf6 changes the CLI foliage resistance factor
from1-exp(-attenuation) to1-exp(-attenuation/2), matching Lhomme et al.(2015)
AppendixB Eq.(B2), [primary paper](https://hess.copernicus.org/articles/19/3287/2015/hess-19-3287-2015.pdf).
Prior physical results remain preserved as superseded controls. This correction
changes physical exchange; it is not an adjustment to obtain a preferred ET.

Selection of a production discretization or face method still requires coupled
space/time convergence, transition and atmospheric-observational qualification.
