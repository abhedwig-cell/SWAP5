# Explicit abort of a private coupled worker trial

The actual116 boundary read shows that an original thermal refusal restores
local thermal state and terminates the private legacy worker before it returns
the daily proposal. The kernel is then waiting for that proposal. Its committed
state and the last accepted native water/heat checkpoint remain the authorities.

Add an opt-in day-pipe protocol, keeping the old default files and protocol
literal. A reply is preceded by an explicit kind, column and requested day.
Kind0 supplies the unchanged original numerical reply on the next record.
Kind1 aborts the private worker trial without fabricating a numerical/mass reply.
The control record has exactly three integers and at most127 characters;
oversized records terminate the protocol, and extra fields are refused.
Wrong kind, owner, day, malformed or missing records fail closed. An aborted
trial cannot become a candidate, commit, advance time/revision or overwrite any
accepted physical state. A read-only typed snapshot exposes the kernel's own
water stock, components, pressure, ticket, revision and clock for independent
comparison. It never reads HeadCalc internals.

After abort, the same kernel may receive a new trial for that accepted day.
An application using this facility must retire the failed private worker. A
replacement legacy worker must be initialized and independently checked from
the last accepted native checkpoint before direct retry. It must not reuse
possibly dirty private water/crop state. No claim of same-legacy-process heap
restoration or universal internal private-state capture follows from this route.
The admitted local B1 private rollback remains a separate unchanged guarantee.

First implement and test the actual transactional kernel interface at O0/O2:
full typed state equality before/after repeated aborts, direct-retry equality to
a clean control, column isolation, physical mass refusal and malformed control
refusal. Those manufactured protocol tests do not qualify a SWAP trajectory,
energy balance, real legacy-worker replacement or native cold continuation.
Then bind the real host and a discriminating current warm E26 managed refusal
to this interface, preserving all original input, build and acceptance identities.
No original full period is replayed. No physics, budget, tolerance or default
solver changes. SWTILL1/SWBOTB9 has no actual or negative selections.
