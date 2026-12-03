This is a candidate error contract for a restricted frozen constitutive response,
not an accepted temporal metric or a coupled future calculation. It reads the
actual preserved clock/birth-transport archives, checks their real SHA256/member
bytes, and binds the law to the compiled growing-history source. The separate
point-process reference module is also identified, but is not falsely counted
as part of the current198 runtime closure. Native flux validation remains pending.

Let the common-time prefix be t0 and H its existing fixture remainder. Keep its
contact geometry fixed, add no wet material, use the actual128 matrix h/theta as
common probe inputs, and declare K=1, shape=1 and parallel=0.33. Each history keeps
its own frozen macro head equal to its actual wet height. No stock, clock or
native payload is averaged, advanced or published.

On material height z, the source-bound point law is

    Phi_i(z,s) = A*(d + T_i(t0+s) - B_i(z))^alpha / (2*sqrt(s+a_i(z)))
    D_i(z)     = Dcoef*(w_i - z - h)
    q_i(z,s)   = max(Phi_i(z,s),D_i(z))

Here a_i=t0-b_i is material activation age, B_i=T_i(b_i) is its actual birth
reference, d=theta_s-theta>0, and0<alpha<=1. A and Dcoef are exactly the declared
point-law coefficients. Initial inherited support has identical activation,
birth reference and wall extent in all four checkpoints.

Two facts transfer the measured clock/birth diagnostics into a response bound:

* The maximum is nonexpansive; using the sum of potential differences is safe
  even where the sorption/Darcy winner changes.
* For nonnegative gaps bounded below by g>0,
  |x^alpha-y^alpha| <= min(|x-y|^alpha, alpha*g^(alpha-1)*|x-y|).

The paired clock gap error is bounded by the future clock error plus the
common-wall birth-reference error. The initial support uses only the future
clock error. On new support, a common gap upper bound uses the largest final
frozen clock minus the identical reference at fixture start.

The age singularity is integrated, not clipped. Put

    F_H(a) = sqrt(H+a)-sqrt(a).

For two fixed ages, the time integral of their absolute half-root kernel
difference is |F_H(a)-F_H(b)|. Their affine birth maps cross only at a computable
wall breakpoint. Splitting there gives the exact common-wall kernel integral
using the primitive2/3*((H+a)^(3/2)-a^(3/2)). The unmatched wall is integrated
separately. Coarse independent checks are

    I_age <= min(L_new*sqrt(delta_birth), 2*vmax*delta_birth*sqrt(H))
    I_unmatched <= delta_wall*sqrt(H).

For an endpoint flux bound, repeat the same calculation with kernel
1/(2*sqrt(H+a)) and primitive sqrt(H+a), then multiply the resulting rate bound
by H. This is a separate endpoint response amount: the integrated-time bound
must not be silently used as a backward-Euler endpoint bound.

Darcy geometry/head differences integrate exactly as

    H*Dcoef*abs((w_A^2-w_B^2)/2 - h*(w_A-w_B)).

The computed candidate full-window amount bounds are4.5727e-13,2.3860e-13 and
1.2195e-13cm for16/32,32/64 and64/128. In the finest pair, about1.1987e-13cm is
ordinary geometry/head Darcy response; the combined Phi/history terms are about
2.073e-15cm. These are differences between hypothetical constitutive responses,
not mass-balance defects, actual future solution errors or new tolerances.

All algebra uses actual native affine maps and conditional Decimal100 guards;
each pair stays below20000 priced operations and20s. It is not a formal IEEE/libm
certificate. The family excludes geometry evolution, new births, drying, phase
changes, storage limiting and an evolved matrix state. The next safe action is
charged native actual-birth-reference/point-law and frozen-exchange controls,
including numerical time/reference allowances. Do not yet change the runtime
temporal metric, coalesce accepted history, or start a finer solver campaign.
