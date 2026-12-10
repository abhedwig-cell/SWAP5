# E51: remaining energy boundary and partial liquid drainage

This is a prospective, separately selected B2 extension under ADR0005. The
original B1 conduction formulation and default release stay literal. E07 already
qualifies its conduction accounting in eight original host/optimization/case
contexts. Its nonzero composition counterfactual is not a measured full physical
energy error. No original B1 numerical defect is established. Unknown historical
donor temperatures must not be assigned zero. Read those original source and raw
bytes before inheriting the accepted arithmetic; do not replay old periods.

E49 covers complete phase drainage into warm soil; E50 covers persistent ice
without liquid export. Neither establishes partial drainage while ice persists.
E51 first addresses that missing interface, without claiming actual hydraulic
coupling, a complete transition owner, native restart or four native contexts
until those additional tests have actually passed.

The combined volume contains every E08 soil cell and a surface pure-water
liquid/ice volume. The common reference is liquid water at 0 C. Soil inventories
use actual initial/final liquid and displaced gas volumes and temperatures;
surface enthalpy is L*4180*T + I*(-333580 + cp_ice*T), in J/m2. Interior soil
faces, surface contact and exported liquid entering soil cancel once. Atmospheric
radiation is applied at the surface, never again as a soil exterior source.
Gas displaced to/from a separately declared reservoir remains an exterior port.
All active boundary/source donors must be known, including bottom/distributed
liquid and gas. No residual source, stock repair, origin reset or changed gate.

The new bounded quadrature is explicit in the *previous accepted* top-soil
temperature: Q_contact=10000*K_step*(Tsoil_previous-0), in J/m2. The surface must
start and finish in positive liquid/ice coexistence at 0 C, with positive liquid
export. Atmosphere is evaluated at that same 0 C surface temperature. K_step is
the actual time-integrated contact, in J/cm2/K; it must be recomputed if a later
hydraulic caller reduces dt. This is a declared new model choice, not equivalence
to the E49/E50 implicit end-temperature Robin law and not a B1 defect correction.

A read-only phase proposal supplies the liquid amount and donor to the water
caller before its attempt. Completion requires that caller's actual water face,
initial soil temperature and resulting inventories. It refuses a mismatch and
never substitutes predicted water for actual water. Proposal internals are
private, completion is read-only, and failed completion publishes no candidate.
There is no global saved state. Proposed mass and energy are never committed by
the numerical component. A future transition owner must qualify accepted/pending
rollback and cold origins separately, including E50 primary-mass conservation.

Fixed limits inherited unchanged: each soil cell and combined interval energy
1e-9 J/cm2 (1e-5 J/m2), combined mass and internal liquid transfer 1e-12 kg/m2;
independent arithmetic uses 100 decimal digits. Validate actual caloric parents,
actual liquid/ice stocks, each cell, all exterior ports, transfer signs and units.
Equal/opposite local errors and double-counted internal contact must be refused.

Prospective manufactured component controls: initial liquid 0.7, ice 9.3 kg/m2,
temperature 0 C, cp_ice=2100 J/kg/K, retention=7/93; two soil cells of 5 and
10 cm, water content 0.25, temperature 15 C, saturation 0.45, solid capacity
1.4 J/cm3/K, gas capacity 0.001212, water capacity 4.18, interior conductance
0.01 J/cm2/K. Positive cases vary absorbed radiation/contact, known rain and
sublimation, and an explicit bottom-water/gas energy transfer. These are labelled
test parameters, not reconstructed historical or field measurements. Refusals
cover unavailable inputs, wrong phase domain, actual receiver mismatch, a second
heat/donor owner, unavailable active donors, cold soil and unavailable phase
enthalpy. Exact matrices are committed before execution.

Three judgments remain separate: practical nonmacro release preservation;
bounded new-model scientific qualification; general historical/whole-SWAP
equivalence (NOT_QUALIFIED). Frozen-soil/cryosuction, crop-tissue energy, general
pond domains and universal private water/crop rollback remain outside this proof.
SWTILL=1 with SWBOTB=9 stays excluded: zero model and negative selections.
