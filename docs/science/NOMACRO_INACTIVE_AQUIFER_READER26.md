# Original inactive aquifer input admission

Status: implemented, not qualified or admitted.

The original GNU AST has one `SWBR` reader, in `read_solute_cde`, under
`mod_solute.mod_solute_cde:swsolu == 1`. The private `swbr` belongs to that
submodule; its `swsolu` is an explicit import from `mod_swap_base`. The accepted
original parser archive and complete source declarations establish these
identities. Equal variable basenames in other scopes are not aliases.

The active RIA frontend previously required `SWBR=0` for water with `SWSOLU=0`.
That rejects a valid original input which retains `SWBR=1` after disabling
solute, or omits the unused card. The proposed change permits those two forms
only for water. Active CDE still requires its existing `SWBR=0` owner. Other
process/state restrictions remain separate.

The parent is the actual admitted M25 canonical merge
`b574e1b677ceead5a80ccafb0bf28c3d9b571a4c`. Its original admission is retained at
`22dc808d77fda62f1377cc8626c50eabb4427571`.

Qualification uses 12 accepted original water inputs spanning constant,
analytical and numerical temperature, Snow, active RIA flags, explicit/implicit
conductivity and representative means. Each gets two literal variants: SWBR1
and absent SWBR. Every other original byte and date must remain identical.
Both forms receive source and reader checks; one form per input is selected
for a fresh two-day native discriminator on Windows/Ubuntu O0/O2. Each actual
program must own a new BUILD and native checkpoint. Compare the entire two-day
ledger and complete native payload to the accepted original prefix, retaining
the original source and BUILD identities. Execute actual current native
own-positive and foreign-state refusals with the independent original reader.

Reusing old full 35-day periods requires whole generated program, flags and
original SDK dependency proof. The two already admitted M25 native permission
guards need their existing complete literal inverse when comparing older M24
programs. A new BUILD must never be attached to an old checkpoint envelope.
No old full period is selected for repetition by this block.

Keep genuine current PUBLIC, ordinary PUBLICATION, source/raw/inherited/
publication negatives, required PR checks and actual canonical postimage gates.
These are input admission controls, not new physical equations or codecs.
Water, substance, convergence and rollback criteria are unchanged. Whole
historical completeness remains PARTIAL, scientific equivalence NOT_QUALIFIED,
global counts UNKNOWN and fixed RC3 unchanged. Missing original coefficient,
Szymkiewicz and tillage inputs are not fabricated.
