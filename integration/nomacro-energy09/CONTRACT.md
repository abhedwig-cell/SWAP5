# Energy09: accepted cumulative soil-energy ledger

Baseline: d56e57b62c218df6970e6278a3e38158d3a899a8. Implementation contract,
not qualification or admission. Energy08/B1 physical models remain unchanged.

The E08 kernel enforces each physical step; its independent qualification also
checks cumulative energy. The existing public EnergyColumn adapter does not
carry that cumulative budget across accepts or disk restarts. Add an explicit
guarded adapter, retaining the existing default route and all closed owners.

The new guard independently reconstructs inventories, conductive contacts and
upstream liquid/dry-gas enthalpies from complete actual E08 request/result frames.
It does not solve a temperature equation or trust the reported residual. It
requires local and column residuals and every cumulative prefix <=1e-9 J/cm2,
phase-volume closure, trajectory/time/material continuity, explicit active donor
availability and the unchanged liquid-only fixed-soil domain. Reference
temperature, forcing, original native bytes and source identities are bound.

Persistent state contains initial stock, accumulated external energy, final
temperature/water/material/clock and frame count, all required to continue the
same cumulative budget. It is embedded in the existing checkpoint receipt;
original result.end and macro.bin bytes and the shared native codec are unchanged.
An old checkpoint without this cumulative origin is refused by the guarded
route; it is not silently assigned zero prior imbalance.

Prepare audits private output before exposing a proposal. Discard/refusal leaves
the accepted ledger and native origin unchanged. Accept atomically publishes
physical bytes and ledger together with the existing durable publisher. Source,
trace, ledger, receipt or native mutation after prepare is refused. Publication
failure requires disk recovery. Cold continuation must reproduce the warm
ledger exactly. Evidence reuse first: actual retained four-host E08 traces and
native images, original source identities and failure roles. Only an uncovered
adapter/process interaction can select a new bounded model execution.

Invariants:1,2,3,4,7,9,13,21,22,23,25,26,30. No SRC, old app, reference physics,
default practical release or active macro source change. No full historical,
soil/plant/atmosphere or universal internal rollback claim. SWTILL1/SWBOTB9
remains excluded with zero model or negative selections.
