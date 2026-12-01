# Original tillage initial and post-event state ownership

This technical component adds a distinct pre-event private state owner beside
the retained post-event owner. It does not activate SWTILL, invent a management
or density table, or qualify an active physical trajectory. External physical
BDENS/MvG/water state and immutable original input identity remain caller-owned.

The original `tillage.f90` SHA256 is
`731a873e0aa5ac25626a6d392c1668e66e57ee3fdc1d94b3eab127b8e343a486`.
DoTillage(1) allocates density/matching workspaces without defining their values;
its input reader defines the management tables and selectors, set_iTill starts
at1, and Slope_match is explicitly zero. Consolidate_Bdens returns while iTill1.
The new initial state stores only20 defined private fields. Restore stages all
allocations before mutation, recreates original workspace shapes, sets only the
originally defined matching slope to zero, and leaves undefined workspace values
unread. Capture refuses a post-event iTill. The post-event owner still refuses
iTill1. Neither owner calls a physical event or changes an original equation.

The initial codec uses SW5TIP01. The unchanged post-event codec uses SW5TIL01.
Both bind the original source hash and a caller-supplied64hex immutable identity.
The composed module keeps both types and codec implementations distinct; it
renames only the initial private validator to avoid symbol collision. Each stream
is rejected by the other codec. Literal removal of the appended seams must
recover the original physical module bytes exactly.

Windows O0/O2 initial components from21eb1748d385683fc6a14a44beec0f738a4d4e2c
pass deep-copy/rollback, exact344byte cold streams and16corrupt-stream refusals.
Their complete original bytes and independent audit are retained in
ORIGINAL_TILLAGE_INITIAL_STATE32_WINDOWS_RAW_V1. The first combined driver failed
on an existing post-state.bin in a negative process; that original harness failure
is preserved separately. The corrected composed O0/O2 components from6cb1cbcf46
pass mutually exclusive phase capture, explicit restore, reciprocal codec refusal
and the initial cold/corruption controls. No model days were executed.

Next qualification selects only the same composed technical component on the
accepted original Ubuntu O0/O2 SDK, with the current exact compiler identity.
No unchanged physical model period or original reader compilation is selected.
Original source/SDK/provider identities must remain genuine; neither prior BUILD
nor native/source envelopes are rewritten. Component PASS never constitutes
active tillage admission. Authentic active management/density inputs, complete
external physical state integration, numerical process qualification and canonical
admission remain required. Original process defects need their own decisions;
in particular this seam does not repair the original set_iTill condition or
unconditional matching-table reads in Change_Tillage_Info.

NAMED_RELEASE_READINESS=QUALIFIED_TECHNICAL_ONLY_FIXED_RC3

NOMACRO_FUNCTIONAL_COMPLETENESS=PARTIAL_DENOMINATOR_UNKNOWN

NOMACRO_SCIENTIFIC_EQUIVALENCE=NOT_QUALIFIED
