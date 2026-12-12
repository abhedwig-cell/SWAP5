# Original implicit RIA12 liquid conductivity

Development status: **Windows/Ubuntu qualified; canonical admission pending**. This is a
new bounded numerical composition, not general RIA12 admission. Historical
functional closure remains PARTIAL, whole science NOT_QUALIFIED, family/gap
counts UNKNOWN and the fixed named RC3 profiles unchanged.

The original reader accepts model12 with SWKIMPL1 and means1..6. Original
`hconduc` calls `SingleKcomponents`, whereas original `dhconduc` dispatches model2
separately and sends model12 to its default MvG expression. The new explicit
reference correction adds a model12 branch and differentiates the unchanged
original liquid conductivity. It does not change retention, capacity,
conductivity, fitted parameters, tables, forcings, dates or numerical tolerances.

The derivative follows the exact original branch ordering and boundary
inequalities. Saturated and oven-dry constant branches have zero derivative.
The adsorbed branch gives `K*mu/h`. For the sigmoidal branch, writing
`G=(1+abs(alpha*h)**n)**(1/n-1)`, `A=abs(alpha*h)**e` and `F=1-A*G`, gives
`dlog(K)/dh=tau*dlog(G)/dh-gamma*A*G*(e/h+dlog(G)/dh)/F`.
The original routine supplies K and owns its Kmin floors. The correction is
explicitly restricted to inactive HeatOn and VaporCond. It preserves original
high precision DP. Nonselected source remains literal.

The first gate compiles the complete original RIA module, original TTUTIL and
the real original/corrected MvG dispatch against accepted RIA12 inputs. It
compares the derivative with independent finite differences of the actual
unchanged conductivity and checks O0/O2, branch interiors, constant regions and
one-sided boundary queries. No model period is selected for this component.
No copied constitutive oracle or replacement module is permitted.

Before runtime admission, the new selection must bind the actual implicit flag
and mean into a distinct native domain before deserialization. Existing thermal,
Snow, water/CDE stores and their literal inactive branches remain owned by their
current providers. Original accepted RIA12 inputs may change only SWKIMPL0 to1.
Relevant coupled physical periods, native refusals, rollback, cold restart and
source preservation remain required. Component PASS alone cannot admit them.

The implemented runtime now passes the complete four accepted original
applications under O0/O2 on Windows and Ubuntu. All input bytes remain exact
except the single SWKIMPL0 to1 byte. The original period is 1 January through
4 February 2002 inclusive. The bounded qualified domain is all layers model12,
SWKMEAN1, SWBOTB6, SWDRA1, SWHEA1/SWCALT2, optional Snow, water or CDE, inactive
HeatOn and VaporCond, original daily output and the original adaptive policy.
The experimental helper's wider mean1..6 envelope is not general admission.

Sixteen original periods of 35 days contexts provide 560 primary days and 48 exact cold windows.
Sixteen genuine own native positives and 320 compiled zero-day refusals bind the
actual implicit flag, mean, layer models and bit-exact DP parameter bytes.
Sixteen public transaction contexts pass discard, exact replay, accept and
recovered following-day execution. Original daily water/CDE and every cumulative
CDE prefix keep their 1e-10 limits. No accumulated-water limit is invented.
All physical rows, complete native endpoints and original continuation outputs
match exactly between O0/O2 within each platform. The four real RIA components
retain exact original parameter, retention, capacity and conductivity outputs;
the maximum relative derivative discrepancy is about 1.89e-14 against the
separate 2e-9 component criterion.

The actual Windows model/compiler source is 9ae37bed0a; the actual Ubuntu source
is be314a2e7ec0aca5bdb33d00d9e554d93b45df30, run 46428502348. Both original artifact
ZIPs and original official metadata/log bytes are retained unchanged. The
earlier Snow prototype used the parent thermal codec without the new input
witness; that missing composition and the unsuccessful observer attempts retain
their original roles. The corrected source has distinct Snow codecs and captures
immutable inputs before native deserialization, rechecking after the parent read.

Twelve actual source-only closures at genuine canonical M19 and current source
preserve the full generated Fortran, flags, donor objects, module interfaces and
TTUTIL library for the affected prior explicit RIA12 and implicit table routes.
One working checkout was used at its real two HEADs; no namespace or identity was
projected. Existing scientific periods were inherited through that unchanged
dependency surface instead of repeated.

The original-source inventory retains all 63 accepted GNU-prepared compiler trees,
including function expressions and complete executable statements. Original raw
source and prepared postimages have separate hashes. This remains an inventory
for reachability review; statement counts establish neither valid configuration
counts nor migration completion. Implicit NoHeat RIA12, mixed layer models,
other numerical surfaces, active RIA vapor/temperature-dependent constitutive
compositions and original coefficient-table inputs remain open.

The original Linux component runner overwrote its own `.f90` working copy with
an ELF executable. Its original source remained in the independently captured
controller tar, but its `driver_raw_sha256` field therefore described executable
bytes. That original artifact and the honest failed reader result remain intact.
The observer now uses distinct executable names and verifies that every source
copy survives linking. Only the O0/O2 component gates were rerun, on actual source
`dc9e9e5bea1c371383fc219114d8f942c1b3677e`, run 46435127359; no physical periods
were repeated. Their exact original artifacts have separate source/executable
hashes and supply the current Linux component custody. The full physical
producer remains the earlier `be314a2e7ec0aca5bdb33d00d9e554d93b45df30`.

Source custody reads fresh actual Git text/eol attributes in one stdin request.
For ordinary text it proves that the complete permitted LF spelling hashes to
the actual indexed Git blob ID, while retaining the distinct raw working hash.
Opaque/-text and NUL-bearing payloads are refused. Unusual text uses the earlier
real Git EOL validator. No metadata, HEAD, source namespace or scientific bytes
are synthesized. The direct Git attributes match the earlier Git EOL results;
the original full candidate also passed the earlier 53-query custody check.
A broad all-object EOL experiment was retained as a costly alternative and is
not used. Complete transactional native endpoints additionally match the
original uninterrupted endpoints directly in the immutable archive reader.
