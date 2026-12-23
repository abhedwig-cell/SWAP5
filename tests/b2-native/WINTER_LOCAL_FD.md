# Native phase-storage derivative resolution

The actual Helsinki April4 and Bratislava grass January26 failures reached
near-zero frozen temperatures with native leaf residuals still nonzero and
Newton steps of only a few nanokelvin. The old 0.0001 K difference remained
far wider than those steps, even when both samples stayed on the native ice
branch. This is a numerical derivative issue, not permission to change SF57.

The additive Newton adapter now reduces its difference to four times the
previous accepted displacement when the measured residual reduction stagnates
(remaining above one quarter of its previous norm, after two iterations,
and with local displacement below one sixteenth of the coarse FD width). The old upper
difference and a numerical 1e-12 K lower difference bound remain. The native
SF57 branch selection, true PG62 residual line search, 24-iteration limit,
E13/E56 gates and original PG62 public solver are unchanged. No onset or
phase-storage formula is reconstructed. The last optional `adaptive_fd=.false.`
on the adapter and winter heat wrapper retains the previous numerical control.

`winter_front_driver.f90` supplies saturated native soil at -1e-6 C and six
explicit warming pulses, 0.0001 to 10 J/m2. In the same executable every old
control reaches status9005/24 iterations, while the adaptive path reaches the
unchanged native caloric gate in 3--9 iterations. It independently checks
the full enthalpy increment, phase water conservation and exact discarded-trial
repeatability. The existing non-stagnating frozen case retains all native
temperature/ice/E13 stock words. O0/O2 are required; actual chronological
continuation is a separate gate and is not inferred from this focused proof.

This changes only the experimental numerical adapter. It does not qualify
regional winter, alter production dispatch, or relax a native acceptance gate.

The first half-norm trigger (2b29) crossed the former actual April4 freezing
front, but a further cooling front reached factor0.496 residual reduction and
again exhausted24 iterations. The genuine native material at cell16 has
theta_sat0.4934480516499, n1.352107728226 and priorT=-7.210434779268169e-6 C.
`winter_front_slope_driver` uses those exact native material/stock parameters
with explicit cooling pulses, rather than importing a foreign-image state.
It reproduces the missed roughly half-linear slope under the previous trigger;
the refined local-resolution trigger must reach the same caloric budget.
