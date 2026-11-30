# Original implicit RIA12 without heat

Original SWAP 4.3.1 permits implicit model12 without numerical heat. All sixteen
retained NoHeat decks previously hit the numerical-heat-only composition guard.
Their accepted RIA12_CORRECTED_KSAT_INPUTS_V1 source at canonical M19 has SHA256
4a1ffad231cf2421ba13d57bbc3b99110f84af31cb166414d8636e537726db57. Only the original
SWKIMPL0 to1 byte changes. Dates, meteorology, geometry, RIA parameters and chemistry
remain exact. The original period is 1 January through 4 February 2002 inclusive.
Wet primary and wet bottom8 cases keep their original separate scientific roles.

The new owner composes the existing original-output NoHeat water/CDE carry with
the already tested liquid RIA derivative. Separate S5RNW001/S5RNC001 codecs bind
immutable inputs captured before native reading. Original layer models and DP
parameter words are checked twice and never deserialized as input. Existing
thermal native and corrected explicit owners remain unchanged. The new selector
covers all-model12 NoHeat, bottom5/6/8 and drainage0/1, inactive Snow/Frost/history/
HeatOn/VaporCond and original daily output. Helper means1..6 are experimental;
original implicit mean7 remains excluded by the original reader.

Production preflight passes for all sixteen inputs. No new model period has yet
completed: this implementation is NOT_QUALIFIED and is not canonically admitted.
Parent PR1818 stays frozen at e785c9f030d16bc853740a82f05f885f3eea8e24 while CI runs.
Its required CI and actual canonical postimage checks remain mandatory.

Next: both optimizations, original full periods and exact cold windows, native
poisoning, public transactions, independent water/CDE checks, unchanged prior
emitted sources and portable qualification. No tolerance, date or scientific
ledger normalization. Whole migration remains PARTIAL / NOT_QUALIFIED, valid
reachability incomplete and global counts unknown. No macropore work included.

Three Windows contexts now pass complete original35 periods, nine exact cold
windows, three own native positives, sixty zero-day native refusals and three
public transactions with independent original ledgers and complete native
endpoints. They are water primary O0/O2 and CDE primary O0. Original periods are
retained, not replayed. The first native observer incorrectly read inactive
SWCALT from input; original swap_base initializes0 and reads SWCALT only with
SWHEA1. Its failed observer version remains in Git; actual physical provider
and original full periods were unchanged. Wider NoHeat qualification remains
pending. Actual parent merge ac6721b1c9b1303e2e7643352400415ff8489cc6 passes clean
PUBLIC and ordinary Python publication; final canonical preservation CI remains
pending.

The first broader CDE bottom5 O0/O2 contexts compiled successfully, then the
read-only complete HeadCalc guard rejected the wrong parent category before
model days. Both complete actual postimages, after the literal bottom5 receipt
inverse, equal existing B96 water SHA256
1ba937ea6db926f0a91d985c9e9db386ae8322e3ed253b81ff6bf82566c73150.
The selector now binds the new daily NoHeat RIA CDE domain to that whole water
parent. No hash constant or numeric provider changed. The earlier three complete
periods retain their true producers and are reused only after the exact sole
read-only guard addition is independently inverted; no old BUILD is rewritten.
