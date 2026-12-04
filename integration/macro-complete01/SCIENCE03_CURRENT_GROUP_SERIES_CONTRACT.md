# Current-group chronological production series: next bounded component

This is a derivation contract, not implementation/admission. Apply only to the same selected growing current affine group, b in[t0,q], original endpoint-proved uniform old birth0, positive S0 and Gamma, actual new-contact entries E, and unbounded end front <=1. Earlier wet/dry episodes remain in their original prefix; they are not averaged. A reactivated wall above the initial wet front has a genuine dry interval before its current activation, so its current S0 is evaluated at that actual current birth. Unsupported families retain the existing explicit refusal/fallback policy and all work.

For one newborn domain, put L=t-E, a=theta_slope/(theta_s-theta(E)), c=-capacity_slope/C(E), g=-sum_capacity_slope/[H Gamma(E)^2]. These selected a,c,g are positive. Let S_E be original Smax[(theta_s-theta(E))/(theta_s-theta_r)]^alpha and F'_E=kappa/[span C(E)^2]. Define normalized coefficients f_n of(1-aL)^alpha/(1-cL)^2. Then

f_0=1, f_1=2c-alpha*a,
(n+1)f_(n+1)=[n(a+c)+2c-alpha*a]f_n + ac(alpha-n-1)f_(n-1).

Abel integration of the original1/(2sqrt(age)) kernel multiplies f_n by B_n=(1/2)Beta(n+1,1/2), with B_0=1 and B_(n+1)/B_n=(n+1)/(n+3/2). Thus b_n=B_n f_n obeys the two-term recurrence

b_0=1, b_1=(2c-alpha*a)/(3/2),
b_(n+1)=[n(a+c)+2c-alpha*a]/(n+3/2)*b_n
          + ac(alpha-n-1)n/[(n+1/2)(n+3/2)]*b_(n-1).

Expand sqrt(1+gL) as h_0=1, h_(n+1)=h_n*g*(1/2-n)/(n+1), and p_n=sum_(j=0)^n h_j b_(n-j). The exact current newborn contribution is

T_new(t) = K L^(3/2) sum_(n>=0) p_n L^n/(n+3/2),
K=(4P/diam)(H/M) Gamma(E) S_E F'_E,

for t>=E, and0 before entry. The current window is the sum of T_new(q)-T_new(b) plus the unchanged analytic old-uniform-birth0 production over[b,q]. No reference or clock is reset. Near q, stable difference evaluation and propagated rounding are required; a rounded equality is not an interval identity.

A usable conditional Cauchy tail bound follows by choosing rho with max(a,c,abs(g))*rho<1. On |L|=rho, the normalized analytic factor has modulus <=M_rho=sqrt(1+abs(g)*rho)*(1+a*rho)^alpha/(1-c*rho)^2, because the normalized Abel weight integrates to1. For z=abs(L)/rho<1, truncating after n=N gives

abs(tail) <= abs(K)*abs(L)^(3/2)*M_rho*z^(N+1)/[(N+5/2)(1-z)].

Use fixed N40 and rho=3/[4*max(a,c,abs(g))] for the first selected discrimination, with an explicit degenerate-zero-slope branch or refusal. Propagate guarded coefficient, recurrence, convolution, evaluation and tail errors; no empirical difference of orders certifies the tail. Compare against the preserved independent true windows and native hyperbolic references, including near-tip, exact-entry and tiny-positive cases, under one20000visit/256panel/64depth/20second ledger. Charge all actual coefficient/convolution accesses, failed proofs, maps and evaluations; do not hide preprocessing in a new cap. It is an independent current-window component until typed ownership, native O0/O2, real refusal and recovery are qualified. No absolute q-reference preparation or full-source work is free.

For the later outer complex bound, the same source has

T'_new(b)=K sqrt(b-E) sum p_n(b-E)^n.

A direct norm bound is also available from the normalized Abel integral when |a(b-E)|<1 and |c(b-E)|<1. On a beta4 chart ending at R_E=sqrt(q-E), b-E=(1-v)^4 Q(v), with Q=(R_hi-R_lo)*(1+4v+10v^2+20v^3)*(R_E+R(v)). Factor sqrt(b-E)=(1-v)^2 sqrt(Q), checking Q's branch/range separately. Consequently d[T(q)-T(b(v))]/dv=-T'(b)*b'(v) has an analytic bounded continuation without assuming the unfactored square root is analytic across its zero. Combine this derivative modulus with a paid real-centre source enclosure to obtain a complex gap disc. The positive real deficit alone does not grant a complex branch. Use that disc, the original rational F'(b), positive coordinate Jacobian and a valid Gauss/Cauchy remainder for the full smooth phi integral. Retain all failed contour checks and positive-range fallbacks. This final outer certificate remains open.
