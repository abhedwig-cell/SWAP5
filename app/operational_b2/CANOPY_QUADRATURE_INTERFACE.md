# Stable native signed-canopy quadrature

`canopy_quadrature_patch.patch_canopy_interval(path)` patches only an owned
copy of `mod_b2_canopy_interval.f90`. Apply before compiling native phase
modules; it is independent of, and may precede, material/probe generators.
Canonical native sources and original archives remain unchanged.

For negative `b=EW-Ec`, `d=-b/C>0`, the existing uncapped solution is
`S1=S0*exp(d)+a*phi(d)` and `meanS=S0*phi(d)+a*psi(d)`, with `a=P-Ec`.
For `d<=1`, positive sums evaluate the SAME moments without subtracting
`a/d` or dividing an endpoint cancellation by `d`. Rounded-sum convergence
ends the positive series; its fixed maximum is 64 terms. For `d>1` the
original logarithm-safe branch is literal.

The capped integral uses the same moments at `d*u`. Its first-hit expression
uses `u=(C-S0)/initial_rate * log(1+y)/y`, `y=d*(C-S0)/initial_rate`, when
`d<=1` and the ratio is at most two. This includes every hit within the
interval because `phi(1)<2`; the bounded ratio also prevents overflow.
For `y<=0.5`, an alternating sum avoids loss in `log(1+y)`; otherwise the
ordinary logarithm has no small-increment subtraction. Other hit branches
remain literal. The 64-term alternating tail at 0.5 is below 5e-22.

No stock/phase/Cp floor, clipping, physical parameter or budget changes.
All native allocation, PW31/E13, full surface, actual root, water and heat
certificates remain required. Twenty unsigned cases are byte-identical at
O0/O2. Sixteen cap/no-cap, domain-boundary and minimum-subnormal cases agree
with the real128 oracle within 1.12e-16 in mean wet fraction. The minimum
positive binary64 stock remains positive.

On the actual public cold-canopy packet, including the actual fresh EW and
adjacent ULPs, the dry-condensate error against the real128 oracle falls from
2.15e-12 to 8.93e-20 mm. Native PW31/E13 hybrid and self maps all produce.
Original-to-fresh gross differences are 1.57e-17 mm and 3.92e-11 J/m2.
These are component proofs. A new complete chronological field run is still
required; no old-image or accepted-state substitution is authorized.
