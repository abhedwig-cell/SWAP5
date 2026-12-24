# SWAP-020: uninitialized microscopic root-uptake lookup at the wilting cutoff

Status: qualified reference admission candidate for B1.13 (canonical only after merge).
Audit issue: [#2137](https://github.com/abhedwig-cell/SWAP5/issues/2137).

In the immutable SWAP 4.3.1 B0 and ordered B1.12 target `SWAP/RWU_micro.f90`, get_MFLP_K uses floor-index 430 for h=-20000 cm, initializes M(1:430) and K(1:429), then queries up to element 431. At h=-19990 cm both interpolants consume unwritten entries; at grid point h=-10^4.30 K(430) is unwritten. The defect is independent of the accidental allocator contents. A deterministic negative control poisons the newly allocated arrays with a finite marker before the original initialization loop; the exact B0 target demonstrably propagates the marker, and the corrected source eliminates it at -O0 and -O2.

Required formulation: keep h_wilt=-20000 cm and M(h_wilt)=0; integrate K(h) from that exact cutoff using the existing trapezoidal rule; include K at the cutoff from the existing hydraulic constitutive function. The last logarithmic grid interval is shorter than one full index step, so normalize interpolation by its actual width. Preserve existing dry-side M=K=0 for h<h_wilt. This retains a possible K jump at the cutoff; no continuity of K across that branch is claimed. The M offset over the previously omitted partial interval is intentional. No water-balance equation, solver criterion, hydraulic constitutive formulation, time step, or macro root uptake changes.

Evidence: canonical B0 target and archive SHA verified, ordered B1.12 predecessor verified, B1.13 manifest verified, negative-control O0/O2, isolated extracted routine and full-model B1.12 A/B cases recorded in qualification.md and qualification_results_20261224.json. Exact B1.12 comparison is required; historical pins remain unchanged.
