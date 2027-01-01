# Proposed literature-to-research mapping

| Theme | Lines / owners | Existing overlap / next safe step |
|---|---|---|
| Tangent fidelity | COUPLE / ACCELERATE; RT/HY/VQ | Verification principles already require finite differences and head/flux residuals; locate existing evidence before adding a case. |
| Integrated Richards reference | COUPLE; RT/VQ | Evaluate research implementation and matched physics; no official-release assumption. |
| Storage ownership | COUPLE; RT/VQ | Existing architecture and conservation contracts lead; check fixed versus moving domain and overlapping storage before selecting a gap. |
| Wetting fronts | ACCELERATE; HY/VQ | State and flux accuracy already required; compare test-bank coverage before adding benchmarks. |
| Parameter versus numerical uncertainty | NUM-UNC; VQ | MRS sensitivity not transferable without testing; compare uncertainty for same outputs. |
| Aggregation | SCALE; VQ/MP | Multiple independent outputs, not discharge alone; locate existing reduction evidence. |
| Bidirectional water/solute | ANIMO5 cross-reference only | Christiansen2026 appendix requires review; no ANIMO5 changes or claims. |

No new work-unit IDs, no new issues and no numeric tolerances. Candidate experiments must use existing accepted criteria for ET, signed recharge, head, local/global mass, retries and total runtime. TRACE can cite this provenance but not treat it as qualification. Detailed owning-work-unit and test-case reconciliation remains open; no assertion of missing coverage.
