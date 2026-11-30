# Original implicit RIA12 numerical means2 through6

This batch composes the five remaining original implicit hydraulic means with
the existing NoHeat water/CDE owner. Original readswap accepts SWKMEAN1..7 and
explicitly rejects mean7 with SWKIMPL1. Original functions.f90 implements the
arithmetic, geometric and harmonic weighted/unweighted means; HeadCalc retains
its original dkmean derivatives. The admitted boundary derivative correction
already differentiates the actual selected original mean. These equations,
native layout, immutable mean/input capture and all mass criteria are unchanged.

The current precision selector rejects means2..6 solely through its mean1
composition guard. Its Newton polishing body has no mean1-specific formula.
This batch removes that restriction within the original NoHeat primary
bottom6/drainage1 domain. Precision still requires an explicit paired selection
of ria12-strict-water-1e-12-polish-v1 and configured-dtmax-physical-growth-v2.
There is no automatic fallback. Original mean7 and all other scope guards remain.

Forty declared inputs cover five means across eight original dependency surfaces:
water-d0-b5, cde-d1-b5, water-d1-b6, cde-d0-b6, water-d0-b8, cde-wet8-d1 and the
separate water/CDE wet-primary inputs. Each changes exactly two selector bytes
from the accepted RIA12_CORRECTED_KSAT_INPUTS_V1 input: SWKIMPL0 to1 and SWKMEAN1
to the selected2..6. All dates, forcing, geometry, parameters and chemistry remain
exact. The original complete period stays1 January through4 February2002.

The actual canonical preimage574d6fa2952fde87cec6157cd7bf401f3a1e1ab8 accepts all40
inputs under its default frontend, but refuses all10 explicitly paired wet-primary
precision configurations with the mean1-only gate. Original preimage observations,
all40 raw inputs, original source bodies and compiler reader sites are preserved
in IMPLICIT_RIA12_MEANS22_INPUTS_AND_ORIGINAL_READER_RAW_V1, SHA256
55f1f4c7f6f3884c3f320e54a0587273cd40c0f3f86617cb52c01dbf817d33ee.
No new mean2..6 model period has yet run. The batch is NOT_QUALIFIED.

The selected full batch requires both optimizations on Windows and Ubuntu:
40 complete35 applications per optimization, each with3 exact cold windows,
complete native/input poisoning, public discard/replay/accept/recovery,
independent daily and complete-period water budgets and every CDE prefix.
Ten wet-primary inputs per optimization explicitly select precision. Default
and precision remain separate roles. Mean1 parent periods are reused only after
actual source/flags/SDK preservation; their original producers and BUILD records
remain unchanged. Scientific limits stay1e-10 cm water and1e-10 mg/cm2 CDE.

The actual NoHeat parent merge passes clean current PUBLIC and ordinary Python
publication. Its canonical CI is pending, so no final parent admission receipt
is claimed yet. The complete migration remains PARTIAL / NOT_QUALIFIED, global
family/gap counts UNKNOWN and fixed named RC3 unchanged. The source inventory
additionally excludes44 original macro-only reader sites at SWMACRO0, using the
sole guarded read_macropore call and all original code references; other valid
reachability is still unresolved. No active macropore work is included.

The WOF43A preservation workflow keeps full history and every original ancestry,
BLOB and component assertion, but fetches blobs on demand and uses the same
actual three-pattern sparse checkout as clean public qualification. Explicit
historical fetches also request blob:none. A literal inverse proves no authority
or preservation command changed. The workflow additionally qualifies itself on
PRs changing that exact file. This avoids repeatedly downloading all historical
proof archives for unrelated preservation checks; real required Git blobs remain
available through Git. Its new execution remains pending qualification.
