# Prospective isolated matrix-solver check

Compile the complete literal original tridag.f90 under O0/O2, with its actual
original MOD_arrays provider. A new small auditor caller supplies complete
tridiagonal systems. Independently solve the exact double-serialized inputs by
60-digit dense Gaussian elimination with partial pivoting in Python. This is
an isolated linear-algebra benchmark, not fabricated accepted model history.

Select N34/113/195 (the actual sampled project sizes), storage diagonal1 and
1e-10, layered conductances10**((i%7)-3), Dirichlet endpoint diagonal terms and
a known smooth trial vector. The low-storage family stresses the elliptic limit.
Freeze normalized forward error<=1e-10 and componentwise normalized backward
error<=1e-12. These concern the supplied linear systems, not PDE/field precision.
Retain an exactly singular system and an invertible zero-first-pivot system:
the latter documents the original algorithm's pivoting limitation, not a proven
reachable physical Jacobian. Every refusal remains explicit; do not fix production.
No additional model trajectory is selected. Expected cost a few seconds.
