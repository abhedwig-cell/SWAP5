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

Sixteen original35day contexts provide560primary days and48exact cold windows.
Sixteen genuine own native positives and320compiled zero-day refusals bind the
actual implicit flag, mean, layer models and bit-exact DP parameter bytes.
Sixteen public transaction contexts pass discard, exact replay, accept and
recovered following-day execution. Original daily water/CDE and every cumulative
CDE prefix keep their1e-10limits. No accumulated-water limit is invented.
All physical rows, complete native endpoints and original continuation outputs
match exactly between O0/O2 within each platform. The four real RIA components
retain exact original parameter, retention, capacity and conductivity outputs;
the maximum relative derivative discrepancy is about1.89e-14 against the
separate2e-9component criterion.

The actual Windows model/compiler source is9ae37bed0a; the actual Ubuntu source
isbe314a2e7ec0aca5bdb33d00d9e554d93b45df30, run46428502348. Both original artifact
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

The original-source inventory retains all63accepted GNU-prepared compiler trees,
including function expressions and complete executable statements. Original raw
source and prepared postimages have separate hashes. This remains an inventory
for reachability review; statement counts establish neither valid configuration
counts nor migration completion. Implicit NoHeat RIA12, mixed layer models,
other numerical surfaces, active RIA vapor/temperature-dependent constitutive
compositions and original coefficient-table inputs remain open.
