# Architecture and release review

Pinned canonical306589fea3353cde0fe61d04d018d3bf93cef759 and frozen RC3 are
different products. This assessment follows actual executable ownership and
interfaces, not a target-architecture diagram.

The named hybrid applications execute original private Fortran donor workers
through a Python daily controller and a typed kernel transaction gateway.
app/hybrid_water/donor_adapter.f90:17..25 holds the gateway's stock/components,
pressure and ticket. Its advance routine receives a worker reply and sets solver_ok
after protocol/finite-value checks; it does not independently solve Richards.
daily_host.py:1584..1695 validates actual origin, inventories, clock and reply;
source-bound adapters own additional process/native state. Physics and much saved
state remain in original worker modules and native auxiliary codecs. This is a
real functioning architecture, but a kernel PASS must not be described as a
second independent physical solution of the donor's PDE.

External prepare/discard/accept is distinct from private worker convergence.
daily_coupling.py:542 onward restores the same accepted native origin for each
proposal and publishes only on accept. The independent caller verifies exact
candidate replay, stale refusal and instance isolation for the three RC3 profiles.
Water-trial rollback is separately observed in original HeadCalc. Neither test
establishes arbitrary hidden coupled-state rollback across every process.

The experimental frontend is broader than three hard-coded cases: the audit
actually builds and runs new DTMAX and grid configurations through its public
interface. However experimental_project.py:95..120 and234..320 contains explicit
family/composition guards and crop-structure binding to registered examples.
Source generation adds further conditional literal transforms and native
providers. The source inventory records1899 matched error/codec lines in167
hybrid files and172 distinct eight-character S5 tokens. These are lexical
maintenance indicators, not172 usable codecs, feature counts or a denominator.
The underlying sources remain evidence for every count and no ratio is used as
a scientific completion metric.

Positive architecture properties include explicit opt-in numerical policies,
actual file/source/compiler binding, private worker ownership, own-state native
validation and refusal rather than automatic process disabling. The separate
RC3 source ZIP contains its required original archives and selected inputs;
all947 manifest-bound members verify and a fresh outside-Git preparation/build
executes all three full named periods. This independently demonstrates the
standalone source route in the available Windows/GNU16.2 x86-64 environment.

Costs and risks remain substantial: exact source guards couple packaging to
generated code spelling; independent process families require many native schema
variants; numeric behavior is selected through interacting source transforms and
input guards rather than one demonstrated general physical contract. A restart
bound to source/compiler/input cannot be treated as portable across foreign
builds, and token diversity is not a proof of complete live-state capture.

Historic Windows/Ubuntu raw cohorts are reread independently, including full
daily balances and actual terminal native bytes. No fresh Ubuntu, GNU15, macOS,
ARM or other independent-user institution was available in this audit. Supported
GNU-major and x86-64 arithmetic checks in user_prepare.py:20..70 are real product
constraints. Existing remote logs are evidence from their original producers,
not new independent compiler/platform executions. A clean build by this auditor
does not prove every outside user can build arbitrary input configurations.

Actual-merge review independently verifies the prior HYDRAULIC25 receipt's ordered
parents and whole qualified tree. The audit pin is itself the later inactive-
aquifer merge, with parents b574e1b677ceead5a80ccafb0bf28c3d9b571a4c and
cf8f96ce711d131fcf1bb23926258c6078cf7e4b. Its complete tree equals its second
parent. Earlier status fields still describe that work as pending and no self-
merge receipt exists at this pin. A Git graph check is PASS; independent replay
of all actual latest-merge public/CI owners is NOT_TESTED. Do not equate old
qualification, a merge title, or tree equality with that full execution gate.

Product judgment: the named RC3 source distribution is technically usable in
its stated three-profile boundary, and canonical has additional functioning
experimental input domains. The evidence supports a collection of explicitly
bounded scientific/configuration routes. It does not establish a general public
nonmacropore SWAP successor with complete original valid-domain coverage,
universal native portability or whole scientific equivalence. General release
or certification language must wait for the missing domain/reference and
refinement evidence. No production change or proposed tolerance relaxation is
part of this audit.
