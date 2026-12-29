# Prospective actual melt delivery into frozen soil

Fixed before SCIENCE82 compilation or model execution. Baseline is actual
canonical metadata787544cc71ae84fafadbf683a64153c9a007454a, containing code
admissionaacee5e9b29a0757672f83c8f65526f694ee0b3e. No production, application,
reference, original/default B1 or closed owner change is selected.

The original/default numerical heat call closes a frozen-coefficient conduction
equation. Its existing read-only observer correctly refuses to promote that to
a complete sensible inventory balance when mass-carried donors are absent.
That distinction is not a newly demonstrated B1 numerical defect. The three
practical profiles retain SWHEA1/SWCALT2 and their original qualification.

The concrete new B seam is liquid produced by the already implemented open
surface phase law entering an actual frozen75 Reference water solve. Existing
SG63 already admits cold soil on its original phase33 branch. E80 deliberately
binds both outer liquid faces to zero and forbids melting; SCI81 supplies actual
rain/pond liquid ports but deliberately forbids surface ice. Their accepted
proofs do not establish this new shared mass/enthalpy feedback.

Reuse the exact existing PG62/SG63, phase13/31/33/57, frozen75, actual Reference,
atmosphere39 and observer75 equations. A test-only carrier may compose them.
There is no new production kernel and no new historical coefficient. Preserve
every old public entry, native schema, original failure and scientific role.

For each trial, accepted soil/surface state remains immutable. Preview Reference
with an explicit trial infiltration rate, observe its actual mass faces, and
preview SG63 using those interior/bottom faces. Its independently produced
surface liquid export is the infiltration donor. Iterate that shared mass seam
from zero; never accept either preview as a joint physical state on its own.
Do not infer a missing face from a residual or force a stock to balance.

The legacy Reference top flux is outward-positive, whereas the observed
top mass face and phase export are downward-positive. The unchanged observer
defines mass=-10*actual_dt*qtop; therefore the next requested qtop is
-phase_liquid_export/(10*actual_dt). Both fixed and dynamic adapters retain
the same legacy convention. The first pilot used the opposite conversion,
exhausted16 previews, and committed no interval. Preserve that original
protocol refusal; it establishes no production B1 heat defect. The corrected
pilot changes only this conversion and uses a symmetric overflow guard.

The actual representable duration is(time+dt)-time in both producers. A joint
candidate requires the actual Reference top mass and phase liquid export to
agree within the existing ML/16=1e-12/16 kg/m² interface budget, followed by the
same per-cell hydraulic/thermal inventory representation check. No budget is
relaxed. Reject nonfinite, negative, unsupported or nonconvergent delivery.
Use a bounded16-preview pilot policy; do not silently clamp or alter donors.

First pilot: one frozen N2 interval, local O0 only, using the literal E80
manufactured geometry/material, initial soil temperatures[-.02,-.03] C,
initial surface10 kg/m² ice at-1 C, dt.001 day, literal snow/sublimation,
and the existing optical/contact inputs. Select shortwave400 W/m² instead
of E80's1 W/m² to cross the independently known ice warming threshold.
This is a declared manufactured discriminator, not historical weather or a
field calibration. Soil background heat remains500 J/cell for this interval.
No old original-project period, grid campaign or extra public option is selected.

The pilot surface retains positive ice at0 C while draining produced liquid;
no retained liquid pond, rain, ice exhaustion, runoff, crop, mechanical/tillage
work, original frozen-material transport or universal private rollback is
qualified. Phase retention is explicitly zero. Surface/soil liquid transfer is
internal to the combined control volume, counted once with the actual phase
donor temperature. Atmospheric radiation, snowfall/vapor, soil heat and gas
ports remain external. Use fixed origins and independent per-cell balances.

All ordinary limits remain: energy1e-5 J/m², mass1e-12 kg/m², primitive
energyEL/1024 and representationML/16. Require complete unmodified before/
after images and source/compiler/object custody. Pilot success alone does not
qualify persistent multi-interval rollback, cold continuation or native four;
select those only after independent local physical evidence passes.

Whole-SWAP energy, historical scientific equivalence and default heat repair
remain NOT_QUALIFIED. SWTILL=1 with SWBOTB=9 remains excluded from every model
and negative control. The root task remains active.
