# MIGRATION18 — DATAQUAL15 V1–V7 private research overlay static compatibility

**Both exact scientific trees render all legacy research overlay stages. This is static compatibility only; no full actor compile, native run, or historical equivalence.**

Baseline `a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5` (tree b63f6928d78b9df6a4939fab7758e600b0ea8117); candidate `c3bdf4f7875c95f1e4782774176c6b8d5b00e1ce` (tree ba27df278408b3adfa9938a75c9a95f8abbb6966). Actual sparse exact source trees with complete src and all materialized builder/includes hashed. All 21 builder/include blobs are identical in both checkouts. Imported and invoked only the old `render(folder)` functions in separate fresh output directories outside repository. No compiler calls or model executable. Both checkouts remained clean. All source replacement occurrence assertions and rendered model hash checks succeeded.

| Original rendered stage | Shadow source paths | Changed rendered paths, canonical → candidate |
|---|---:|---|
| V1 entry | 4 | inner macropore provider, macro single-column runtime |
| V2 perched | 5 | same 2 |
| V3 current groundwater | 6 | same 2 |
| V4 drainage | 8 | same 2 plus serialized Reference backend |
| V5 lower contact | 8 | same 3 |
| V6 saturation | 9 | same 3 |
| V7 connectivity | 12 | same 3 |

The exact static output maps prove renderer compatibility, not compiled module/link or scientific equivalence of the full private actor. In particular, the three V7 rendered providers differ, so no old full-actor evidence should silently inherit.

## Effective original small component path

For the existing `run_joint_entry_contracts.py --connectivity-contact` entry (six original contract cases per optimization), independently reconstructed exact effective source paths by its own shadow-or-original selection. Border and saturation compiled path bytes remain identical. Rate, perched, ordinary and bottom each have exactly one changed effective input: direct `mod_ppa_wu05a6_sorptivity_rate.f90` (added fused rate+tangent entry; original rate implementation unchanged). The private rendered unsaturated and history component inputs are identical. These observations justify only the separately selected small original component witness; do not extend to an original Andelst trajectory, full V7 solver, or default production contact-law activation. Other original joint-contact workflow steps have distinct source/provider scope.

[Exact static receipt JSON](MIGRATION18_DQ15_V7_STATIC_RENDER_20261226.json) includes raw original/overlay source SHA and per-case effective input hash maps. SHA-256 `fd607322616a1d64602483eeff1f24930038a498b5890275d6de29d75ff54947`. Reproduce with `dq15_overlay_static_readback.py CHECKOUT OUTPUT_DIRECTORY RESULT_JSON` on each exact sparse source tree, then `dq15_overlay_compare.py BASE_REPO CANDIDATE_REPO BASE_RENDER_DIR CANDIDATE_RENDER_DIR BASE_JSON CANDIDATE_JSON OUTPUT_JSON` (from integration/architecture-modularity01/dot-owner-witness-20261226). Comparison was independently rerendered exact. These diagnostic helpers do not change production code or original owner gates.
