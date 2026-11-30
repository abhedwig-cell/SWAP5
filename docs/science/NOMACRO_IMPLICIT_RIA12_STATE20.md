# Original implicit RIA12 liquid conductivity

Development status: **implemented component; qualification pending**. This is a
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
