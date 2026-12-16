# Experimental local-anchor transfer root selection

The actual Catforest failure at 51332400 s has three solutions of the **same**
native Monin–Obukhov residual at inverse lengths 1.232783426615697,
1.259229741891756 and 7.382430473405673 m⁻¹. The doubling-bracket sample
1.259230235301777 m⁻¹ lies close to the middle solution. Changing node humidity
by 1e-10 kg/kg switches the original bracket's selected root and changes
`ra` from 2040272.8 to 170011.7 s/m. The reference bisection route also switches.
Consequently shrinking surface Newton steps do not approach their base residual.

The opt-in copy generator adds an immutable anchor and local Newton search of
the unchanged native transfer equation. The absolute search window is
`anchor ± 0.25*max(abs(anchor),0.01/max(reference_height,1))`. A local search may
have multiple roots; this is **not** a unique-root, branch-identity or dynamical
stability theorem. A failed local search refuses rather than selecting a global
bracketed solution. There are at most 40 Newton iterations, each with at most
20 residual-decreasing line candidates. The original root-residual threshold is
unchanged. No transfer resistance, flux, temperature or condensate is clipped.

The operational caller copies the previous **accepted, produced** transfer's
inverse length into its current request. The anchor stays unchanged for all
FD, line, FULL certificate and native-water-corrector queries of that interval.
Unaccepted corrector results never choose the anchor. The exact local transfer
cache owns a complete immutable parameter copy, including the selection fields.
No accepted anchor, a change of stability sign, and the original near-neutral
band retain the original predictor route. The default public flag is false.

`transfer_root_continuation_test.py` proves O0/O2 full-field disabled parity,
three local selections on the exact public tuple and nearby actual line points,
repeatability, original residual compliance, near-neutral parity, invalid-anchor
refusal and no global rescue outside the window. This is component evidence;
the new coupled chronology and full 1035/669-day gates remain required.
