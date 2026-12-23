# ARCH-MOD10: complete crop/root/temperature owner state

Baseline canonical afec0682814f98765be2829ad913b74d9bab4b30 (PR2125).
The published water release remains frozen. No release or tag is authorized.

The existing management capsule retains irrigation and WOFOST rates, not every
private crop/root/temperature owner. Inventory the pinned original sources,
including module variables, implicit SAVE, local SAVE, allocation status, bounds,
contents and the dependency surface. Distinguish persistent physical memory,
immutable parameters, file handles and recomputed scratch. An inventory count or
an unchanged public head/temperature array alone cannot establish completeness.

Add source-owned capture/rollback and staged native read/apply at existing owner
boundaries. Retain the original equations and execution order. Native restore
must not publish a partially read owner set. Runtime I/O stays in the application
adapter. No second general state framework is introduced. Existing default
builders and the frozen release stay literal unless their own affected admission
is explicitly qualified.

Qualify actual original crop, root and heat execution on O0/O2. A real refused
candidate must preserve every declared persistent value, allocation and bound;
an immediate valid retry must match an independent direct execution. Cold
restore in a fresh process must reproduce the complete declared owner image and
the physical continuation, with original water/energy/retry limits. Exercise
active biomass/cohorts, root history/heap and numerical/analytic heat where
supported, plus inactive owner transitions and malformed native input. Retain
failed roles. Do not equate complete state coverage with full seasonal physics
qualification.

Affected invariants: 2,3,4,5,7,8,21,23,27,30. Ownership and transactional state are
strengthened; no physical option or solver acceptance policy is changed.

Final source audit: the conservative whole-owner image includes inactive static
storage. Define that storage explicitly once, before the original model
initialization, retaining every explicit original initializer. Do not rely on
implicit compiler/BSS zero bytes or serialize an undefined legacy microscopic
lookup tail. The executable state profile is scoped to the qualified Feddes
water/crop/heat domain; active soil-N and unqualified microscopic lookup domains
are refused by this new optional policy. Generic heap representation is tested
separately as storage, without admitting another physical root configuration.
