# Original implicit RIA12 without heat

Original SWAP 4.3.1 permits implicit model12 without numerical heat. The new
composition implements original-output NoHeat water and CDE carry for all-model12,
bottom5/6/8 and drainage0/1, with mean1 and inactive Snow, Frost, hysteresis,
HeatOn and VaporCond. Separate S5RNW001/S5RNC001 native codecs check immutable
layer models and paired DP parameter words before and after native reading.
The existing thermal native provider and corrected explicit owner are unchanged.
Helper means2..6 remain experimental and have no runtime admission.

All sixteen inputs derive from the accepted RIA12_CORRECTED_KSAT_INPUTS_V1 archive
SHA256 4a1ffad231cf2421ba13d57bbc3b99110f84af31cb166414d8636e537726db57.
Each changes exactly one SWKIMPL0 to1 byte. Dates, forcing, geometry, parameters
and chemistry remain exact. The complete period is 1 January through 4 February
2002 inclusive. The portable materializer independently reproduces every original
Windows input byte.

## Windows qualification and retained numerical failures

Thirty-two contexts pass the complete original35 period: fourteen default input
cases plus two explicitly refined wet-primary cases, each at O0 and O2. They
provide1120 primary days,96 exact cold windows,32 native own positives,640
zero-day native refusals and32 public discard/replay/accept/recovery transactions.
Independent readers check original daily and full-period water conservation,
every cumulative CDE prefix and complete macro.bin/result.end state.

The default wet-water O0 run fails at day7 after six accepted days with clock
resolution exhaustion; its unchanged O2 counterpart was not executed. Default
wet-CDE O0/O2 complete35 days but fail the existing1e-10 cm full-period water
criterion at -6.52888932E-10 cm. Their daily passes and native/transaction passes
remain in their original roles and do not qualify those failed full periods.

The two wet-primary cases require explicit selection of the existing
ria12-strict-water-1e-12-polish-v1 policy together with
configured-dtmax-physical-growth-v2. Both original35 periods pass at O0/O2.
Full-period water residuals are4.1943E-14 cm (water) and2.1646E-14 cm (CDE).
The original daily/full-period1e-10 cm water limit and CDE limits are unchanged.
No automatic fallback, stock correction, flux correction or input rewrite occurs.
The actual precision producer is82a75884aaf08bfe99c621afa779fe4a0f08b168.
The bounded8-day discriminator remains separate from full-period qualification.

Technical observer failures are preserved: inactive SWCALT is initialized0 by
original swap_base and read only with SWHEA1; the first observer incorrectly
expected the inactive input value. A read-only HeadCalc guard initially chose the
wrong CDE parent; its complete actual postimage equals the existing water-parent
SHA256 1ba937ea6db926f0a91d985c9e9db386ae8322e3ed253b81ff6bf82566c73150.
The precision guard also binds existing physical-growth instrumentation at exact
source positions. Numerical and relocated-instrumentation poisons are refused.
These technical failures did not justify replaying unchanged model periods.

## Preservation, portability and admission

Sixty actual source/flags/SDK/input closures were compared at genuine checkouts:
32 inherited contexts at actual canonical M20,28 new default contexts at producer
582a447e6e824a49aa365559c73b7bff6342d4d3, then all60 at the actual current precision
producer. All relevant complete closures are byte-exact; no source namespace,
HEAD or producer identity was substituted. The separate raw archive has SHA256
103e479d5d01d02e54c69c6e66290ded55d2d1fc0dacb844b436f237cf03f315.
Source generation executed no compiler and no model periods.

Parent PR1818 is merged as ac6721b1c9b1303e2e7643352400415ff8489cc6, with the real
ordered parents, exact candidate/merge trees, clean current PUBLIC and ordinary
Python publication, original successful required PR and canonical CI, and four
actual committed negative controls retained in its admission archive.

Current NoHeat stage21 is Windows and Ubuntu O0/O2 qualified and NOT
canonically admitted. Original Ubuntu run46466556873 has both jobs SUCCESS at
actual producer32d860d6da581011a8b2e80b98834b17eda369d6. Independent archive
readers verify64 complete contexts,2240 primary days,192 cold windows,64 native
own positives,1280 zero-day native refusals and64 public transactions. The Ubuntu batch completed fourteen default and two
explicit precision applications per optimization with original full periods,
cold windows, native refusals, transactions and independent budgets. Its actual
source, compiler, original SDK, controller bytes and raw results are retained.
The current PUBLIC/publication owner and actual candidate/canonical integration
checks remain required after portability; parent ownership is not projected.

The complete historical migration remains PARTIAL / NOT_QUALIFIED. The original
reader reconciliation retains all977 typed reader sites and232 integer reader
sites across211 source-key pairs. Its88 additional pairs are not inferred
functional holes. Valid reachability is unresolved and global family/gap counts
remain UNKNOWN. Next functional batches concern original RIA numerical means,
active thermal/vapor compositions and valid original coefficient-table input.
This work contains no macropore development.
