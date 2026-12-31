# SCALE-E1P pilot 1: failure analysis and bounded replay

Tested commit `e82ba608cd035f8f29db5a44c9b7b409d204811e`, [workflow 52854501503](https://github.com/abhedwig-cell/SWAP5/actions/runs/52854501503), [raw artifact 18288741411](https://github.com/abhedwig-cell/SWAP5/actions/runs/52854501503/artifacts/18288741411). The artifact ZIP was downloaded and SHA256-verified against the upload log (`5781dcc9aa546174502f8c208ded8060e825ef8a57bcc5aa754298ca5cfc369c`). The accompanying JSON retains original endpoints/receipts, hashes and the separately labelled retrospective calculations. O0 and O2 each compiled and ran 14 D1 cases; seven passed and seven failed. No full matrix or owner admission claim.

## Independent calculation, not production admission

All 14 independent oracles completed. For the primary pairs, using the explicit uptake as denominator throughout:

| Initial condition / C | Common-head aggregation (%) | Feedback (%) | Coupled contrast (%) |
|---|---:|---:|---:|
| dry / 0.005 | -0.842826 | +0.385791 | -0.457035 |
| dry / 0.020 | -0.846678 | +0.147909 | -0.698769 |
| wet / 0.005 | -0.835298 | +0.464346 | -0.370952 |
| wet / 0.020 | -0.812988 | +0.193686 | -0.619301 |

The numerical range agrees closely with the historical 0.37 to 0.70 percent; it does not qualify the production route. Feedback partially compensates the negative common-head aggregation effect. Initial absolute storage remains distinct. D1 alone is not a discretization-error bound.

## Cause 1: research receipt interpretation defect

The authoritative production context (`src/runtime/mod_fmr_groundwater_application_context.f90`, `application_context_prepare_ledgers`) stages `area_fraction * bottom_outward_exchange_cm * CM_TO_M`. The original research Python runner compared that already-weighted ledger amount directly with the native per-column storage change, then averaged the weighted ledger values again. This is a dimensional error in the research runner, not a defect demonstrated in production. Correct per-column gate: native delta storage plus 100 times ledger outward exchange divided by tile area fraction, absolute residual at most **1e-12 cm**. Cell uptake is the negative sum of the weighted ledgers times 100. Cell weighted storage change must equal that uptake at the same tolerance. Per-ledger equal/opposite closure remains unchanged.

Retrospective calculation on all 12 published receipts, including the homogeneous N:1 control, closes within the original gates. The N:1 and 1:1 homogeneous uptake and head are exactly equal in pilot 1. This is a forensic check, not a new live PASS. Refusal receipts are retained; the original status is not overwritten.

## Remaining failures

* Dry C=0.005, explicit and effective: signed head errors +5.7765e-10 m and +5.5447e-10 m exceed the frozen 5e-10 m guard. Signed independent physical flux residuals -1.2568e-16 and -1.2102e-16 m/s meet the separate 1e-15 m/s gate. Do not equate affine closure with physical endpoint accuracy.
* Wet C=0.020, explicit and effective: production refused at 40 coupling iterations. Affine residuals were near zero on the last candidate but the conjunctive convergence requirement was not fulfilled. Both retained revision/ledger zero, with initial storage unchanged. No accepted uptake is assigned. These are native convergence/refusal observations, not aggregation errors.

## Next bounded replay

Repeat exactly the original D1 model, IMS settings and 40-iteration ceiling, at O0/O2. Change only research receipt arithmetic and passive observation of each actual production session's MF6 convergence flag, head, affine coefficients, corrector candidate flux/tangent, independent physical residual, and authoritative state. Do not change production code, priors, case definitions or gates. Record new native API and budget evidence. Distinguish corrected acceptance accounting from any subsequent, separately registered solver configuration diagnostic. No refinement if this replay fails.
