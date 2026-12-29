# Next bounded root-owner projection: source decisions only

This note prioritizes the next implementation after the generic restart block.
It changes no production code, removes no physical field, executes no model and
admits no new profile. Its scope is the existing original-output, nonmacro,
SWDROUGHT=1 Feddes route enforced by `private_process_state10.require_project`.
Microscopic SWDROUGHT=2/3 and active soil-N remain outside this decision.

## Authority and read boundary

The 21 fields are the `MOD_re_global` row in
`COMPACT14_ORIGINAL_INVENTORY.json`. The existing materialization manifest names
retained authority `988b46c3246e835b6f9bcd97b3f2714c56de30d2`, blob
`8d5d088f31d1101b7224395e5413c1e1fac643d9`, archive SHA-256
`18396ecb9ec297e360d9ef720b8f5359522bca05070c6305c5d9608324247f4c`.
The following actual materialized source hashes were rechecked, without writing
another source copy:

| Authority member | SHA-256 |
| --- | --- |
| `SWAP/variables.f90` | `327a064ca74f6c4bebc327a38de367824c7fe535baa1a8611879f9a6a479c856` |
| `SWAP/rootextraction.f90` | `8b7b2846618a8f82f3ed676c2c489d2d34be8c44b0a0d952f7f22ff09af78cd5` |
| `SWAP/RWU_micro.f90` | `cac3d723cc11fb001878d53f2747bbff9fd53fb22949b682906df4361cb90477` |

These files reside in the already registered
`arch-state14-input-cache/authority` dependency. Line numbers below refer to
those exact original files. `I` denotes the existing production consumer
`src/legacy/b1_10_fci11_port/integral_part05.inc`; its lines 55-77 integrate
root outputs. `C` denotes original `MOD_cropdevelopment.f90`, lines 2191-2201,
which consumes the resulting daily potential/reduced uptake in root growth.
This is a bounded dependency review, not a complete new owner inventory.

## Decisions for all 21 fields

No member of `MOD_re_global` is an immutable parameter. Thresholds, switches,
root distribution and hydraulic state come from other owners. Names alone must
not turn these members into a parameter catalog or disposable scratch.

`R` below means original `rootextraction.f90`. The proposed first change retains
all field values and allocation semantics; only the nine fixed `macp` arrays
receive a validated active-node extent in the existing snapshot codec.

| Field | Actual route/read/write evidence | Next ownership decision |
| --- | --- | --- |
| `alpwet` | Allocated/initialized only by MICRO task 1, R109; reset/read by MICRO R136, R167-188, R251. MACRO uses its distinct local scalar, R314. | MICRO workspace/output, inactive in admitted Feddes route. Retain existing absent allocation flag; do not allocate, catalog or drop a field. |
| `alpsol` | MICRO allocation R110, reset R137, salt update R198-205 and composition R221-228/R251. MACRO scalar is local. | Same inactive allocation contract; no Feddes physical history. |
| `alpfrs` | MICRO allocation R111, reset R138, composition R221-228/R251; MICRO contains the legacy frost refusal R194 before later frost code R208-213. MACRO scalar is local. | Same inactive allocation contract; no new microscopic/frost admission. |
| `alpdry` | MICRO allocation R112, reset R139 and output assignment R259/R269. MACRO scalar is local. | Same inactive allocation contract; preserve absence. |
| `alptot` | MICRO allocation R113, reset R140 and combined reduction passed to `do_RWU_micro`, R239. MACRO scalar is local. | Same inactive allocation contract; preserve absence. |
| `hroot` | MACRO initialization R325 sets active range zero; no rate update in MACRO. MICRO clears it R133. | Initialized diagnostic compatibility image, not evolving Feddes root physics. Retain active slice in first change rather than remove/reconstruct it. |
| `mflux` | MACRO initialization R327; MICRO reset R135. No MACRO rate update. | Same retained active diagnostic slice. |
| `mroot` | MACRO initialization R326; MICRO reset R134. No MACRO rate update. | Same retained active diagnostic slice. |
| `qpotrot` | MACRO resets active nodes R337, assigns per-root potential rate R450; wrapper clears whole array when not emerged R45. I58/I60 integrates it; C2191/C2201 uses daily result. | Per-step physical flux/output with downstream physical use. Retain active slice, including exact pre-call snapshot. |
| `qrosum` | MACRO reset R344, accumulation R484, compensation replacement R548; wrapper R47. | Scalar rate/output retained exactly; not a new persistent root stock. |
| `qredwetsum` | Reset R346; summed R478; compensation R552/R558; wrapper R49. I67 accumulates. | Scalar stress attribution retained exactly, including compensation behavior. |
| `qreddrysum` | Reset R345; summed R479; compensation R553/R559; wrapper R48. I68/I72 accumulates and R497 uses it for the drought factor. | Scalar physical attribution retained exactly. |
| `qredsolsum` | Reset R347; summed R480; compensation R554/R560; wrapper R50. I69/I73 accumulates. | Scalar attribution retained; Feddes alone does not prove salinity disabled. |
| `qredfrssum` | Reset R348; summed R481; compensation R555/R561; wrapper R51. I70 accumulates. | Scalar attribution retained; Feddes alone does not prove frost disabled. |
| `qredwet` | Reset R339; writes R459/R472; I59/I61 integrates. Nonemerged wrapper R44-52 does not clear it. | Active diagnostic/physical attribution slice retained. Not unconditionally write-before-use on every wrapper path. |
| `qreddry` | Reset R340; writes R460/R473; I59/I61 integrates; wrapper leaves it. | Same retained active slice; daily result feeds C2191/C2201. |
| `qredsol` | Reset R341; writes R461/R474; I59/I61 integrates; wrapper leaves it. | Same retained active slice; no blanket zero reconstruction. |
| `qredfrs` | Reset R342; writes R462/R475; I59/I61 integrates; wrapper leaves it. | Same retained active slice; no blanket zero reconstruction. |
| `qredrwu` | MACRO task 1 sets active nodes zero R330; MACRO task 2 never resets it; MICRO resets/updates R127/R244. I59/I61 reads it unconditionally in the rooted range. | Inactive-route initialized diagnostic with a live integral consumer. Retain active slice in first change; any future zero reconstruction needs a proved initialization/route invariant. |
| `alpwetnoddrz` | Written in full MACRO evaluation R416-418/R489-491; skipped by no-root/zero-demand returns R351/R354 and nonemerged wrapper R44-52. I76 integrates into daily oxygen history. | **Retained process/history value.** Preserve across rollback/cold/reuse even when the next call has no roots or demand. |
| `alpdrynodrtz` | Full MACRO evaluation R495-497; same early-exit omissions. I77 integrates into daily drought history. | **Retained process/history value.** Never infer zero merely from current demand or root count. |

`reset_rootextraction`, R604-625, clears the potential and four component flux
arrays plus their five sums. It does not clear either deepest-root stress factor,
`qredrwu`, or the three root-interface diagnostic arrays. Do not silently widen
that reset while changing storage. Root depth, biomass and daily integrated
history have other existing owners and are not moved into `MOD_re_global`.

## Smallest useful shared implementation

Extend the existing `private_process_state10.codec`/copy emission contract with
an optional explicit active extent for fixed arrays. Use that single emitter for
this owner's nine fixed arrays; retain its existing owner-local `hps_state_t`,
`capture`, `rollback`, staged `read`, `apply` and `initialize` APIs and the existing
`private_process_state10` coordinator. There is no root parameter bank to clone
from the thermal renderer. All seven scalars and five allocatable fields keep
their current semantics. The projection metadata must name the exact admitted
route and bind `numnod` from the existing geometry; it must not infer the domain
from an array length or a field-name tag.

The shared extent contract must validate 1<=numnod<=macp and consistent staged
geometry before any owner applies; capture must reject nonzero omitted tails,
not silently lose them. Restore writes each retained active slice and explicitly
restores its proved zero inactive tail. It must not turn absent MICRO arrays into
allocated empty or node-sized arrays. Existing full-reference/compact14 paths,
magic prefixes and retained evidence remain intact. Any new private payload
schema needs an explicit successor and compatibility decision before admission;
this note does not authorize relabeling existing S5PVT010/S5PVT014 bytes.

Existing canonical typed contracts already express the separation:

- `mod_root_water_uptake_process`: `root_water_uptake_parameters_t` is the
  externally supplied parameter object; request contains current demand/root
  fractions; `root_water_uptake_flux_result_t` and diagnostics contain fresh
  per-call active arrays. `evaluate_macro_feddes_drought_uptake` initializes
  outputs before its early exits. That clean typed process behavior does not
  authorize changing the original owner's historically different exit behavior.
- `fmr_evaluate_committed_root_uptake` uses the committed hydraulic view and
  crop input, rather than a second root continuation store.
- `fmr_wofost_crop_transaction_state_t` already owns root depth/profile/growth
  continuation. Its persistence view and native codec are the current root
  physical-state owner, and its daily accepted aggregates feed the oxygen and
  drought extension gates (transaction source lines 1095-1102, 1144-1155).
  Keep that contract; do not duplicate it in a new root snapshot subsystem.
- `fmr_serialized_reference_model_t` already owns reusable worker workspace,
  substep root diagnostics, temporary root forcing and `qrot_unmodified`.
  Existing worker/job isolation and pool guards remain unchanged. A23BU's
  scratch is specifically hydraulic; this read review does not justify adding
  original root module globals to it or claim thread safety for original globals.

## Payload estimate and required negative cold case

Using accepted macp=5000 and REAL(8)=8 bytes, nine fixed arrays occupy
360,000 bytes plus seven real scalars (56 bytes): **360,056 value bytes per
image**. At the existing 113-node example, nine active arrays plus scalars need
**8,192 value bytes**, saving **351,864 bytes (97.72%) per image** before
compiler descriptors or a small extent header. Both current origin/pending
images would save 703,728 value bytes together. Five absent allocation flags
contribute the same serialized 20 bytes under the accepted 4-byte LOGICAL layout.
These are source/layout-derived payload estimates, not a new measured compiler
layout, full-column/population memory result or throughput claim. The shared
legacy module's live arrays remain necessary for original execution.

Before admission, manufacture a valid stressed rooted state with nonzero,
different `alpwetnoddrz` and `alpdrynodrtz`; capture it, dirty both fields and all
projected arrays, restore into a previously used worker, and separately restore
in a genuinely fresh process. Execute the real zero-demand Feddes call, then a
no-root call: both factors must retain their pre-exit values and the actual
integral/daily crop gate consequences must equal the conservative full owner.
Also exercise the nonemerged wrapper, which leaves the four reduction arrays
untouched. A negative variant that zero-reconstructs the two factors must be
observably different; otherwise this test has not reached the history dependency.

Require wrong-node/profile refusal before publication, nonzero-tail refusal,
truncated staged read atomicity, rollback/retry and dirty A-B-A ordering on
O0/O2 using actual source consumers. Keep existing 20s native limits and baseline
reference evidence. No model or compile was launched for this prioritization.
