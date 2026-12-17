# Experimental sampled-segment transfer root selection

The actual Catforest failure at 51332400 s has three solutions of the **same**
native Monin–Obukhov residual at inverse lengths 1.232783426615697,
1.259229741891756 and 7.382430473405673 m⁻¹. The doubling-bracket sample
1.259230235301777 m⁻¹ lies close to the middle solution. Changing node humidity
by 1e-10 kg/kg switches the original bracket's selected root and changes
`ra` from 2040272.8 to 170011.7 s/m. Reference bisection also switches.
Consequently shrinking surface Newton steps do not approach their base residual.

The earlier fixed ±25% anchor window (166c738) failed the genuine new chronology
at 7200 s. Its OFF1035 audit passed; it is **not** a functional recovery.

Write the unchanged native root equation as `B(invL)=factor`, where
`B=invL*ustar(invL)**3*ra(invL)`. B depends only on immutable constitutive
parameters; node temperature/humidity change the factor. The opt-in copy
generator prepares an anchor-containing segment by sampling native B derivatives
on both sides of the accepted anchor. Up to128 geometric samples per side
(ratio1.25) seek a derivative sign change; up to64 bracket refinements retain
the turning-point uncertainty. Two derivative step sizes must agree in sign.
The anchor-facing uncertainty bounds are excluded. The finite upper search
extent remains a numerical work bound. **This sampled descriptor is not a
global monotonicity, uniqueness, branch-identity or dynamical stability theorem:**
same-sign samples can miss two intervening turning points.

The descriptor is immutable in prepared geometry. Its identity includes all
native geometry parameters and exact selection flag/anchor bits. The exact
transfer cache copies the complete parameters and geometry. Every root candidate
stays within this descriptor; at most64 safeguarded Newton/bisection iterations
must meet the original native residual threshold. Missing/ambiguous segments
and a missing root refuse, without a global-root rescue. No state/flux is clipped.

The operational caller copies the previous **accepted, produced** transfer's
inverse length into its current request. FD, line, FULL certificate and all
native-water-corrector queries retain this same anchor. Unaccepted corrector
results never select it. No positive accepted anchor, unstable forcing and the
original near-neutral band retain the original predictor route. Default is off.

Focused O0/O2 tests prove disabled full-field byte parity, B algebra and
original residual compliance on the actual three-root tuple, nearby node-point
continuity, disappearance refusal despite another global root, descriptor-key
refusal, neutral parity and large ordinary root motion in the real sparse
first-day geometry. The latter node query is a component mechanism fixture,
not an actual accepted coupled endpoint. New full1035/669 chronology remains
required; these proofs do not grant field or population qualification.
