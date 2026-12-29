# Atomic matrix-origin conductivity binding

## Proven scope and defect

The selected original application constructs macro unsaturated conductivity
from initial MvG K(h), rather than a declared material constant. The template
then remained immutable through later accepted states. At the actual own
day2.044 refusal origin, node48 K is still its initial1.4044529171269386cm/day;
the same MvG provider at the actual accepted heads returns2.506315026856362.
Both O0/O2 reproduce these values exactly. This is separate from the observed
entry-head discontinuity and from the accepted water/mass ledger.

Original HeadCalc explicitly resets K from the current origin before beginning
Newton. SWKIMPL0 freezes that value inside its iterations. Manual Report2780
printed100equation6.32 describes K as dependent on matrix pressure head.
Neither establishes a justification for freezing initial application K forever.

## Minimal binding

An explicit matrix_origin_conductivity physical-input flag selects the actual
matrix constitutive provider instead of the independently prescribed constant-K
verification profile. Default false preserves that existing profile.

The existing macro runtime demands K once at each atomic base-state pressure
profile through the existing constitutive interface. It updates only its local
rate-template copy. Every full/half/retry atomic call therefore receives its
own accepted-origin K, frozen during that SWKIMPL0 solve and its correctors.
The immutable template, supplied/accepted owners, rejected trial and sibling
trial state are never edited. Nonfinite/negative K, missing provider and
conductivity-implicit modes other than0 refuse this explicit binding.

This retains the already declared template K units: intrinsic matrix-provider
conductivity, without adding a second cross-section factor. The existing
matrix-area projection and shared exchange ledger remain separate. This does
not assert literal equivalence to every original global K scaling/anisotropy
combination. A different prescribed lateral K remains an explicit constant
profile; it is not silently replaced by vertical K.

No entry-head gate, sorption law, geometry, flux reduction, residual criterion,
Jacobian, state/native shape, budget or nonmacro path changes. One constitutive
conductivity demand is added per selected atomic call; original Newton and
transaction budgets and hard20snative route cap remain.

## Identity and qualification

The controlled same-physical-origin comparison imports the old native state
under its old509101parameter identity, then explicitly selects the K(h)profile
with new509201identity. Its first written native differs from the old input
only in parameter word3andCRC; every physical/history/revision/clock word is
exact. This is a declared configuration transition, not an own K(h)prefix from
the original initial state. Own subsequent cold reads require509201.

Both original same-step native executions converge with the entry law unchanged.
The first postcheck incorrectly required old and new parameter identity to be
equal; those raw incomplete receipts are retained. The corrected observer
checks the exact one-word identity transition without replaying physical work.
Native execution and independent artifact verification remain distinct.

Required next controls: actual origin-K observation, immutable input, standard
constant-K/nonmacro preservation, own current-identity restart, genuine refusal
and direct smaller retry, then one short own K(h)trajectory. Entry-law scientific
assessment remains separate; convergence here does not prove that the original
GEM cutoff is physically unique or that historical full-period work is complete.
