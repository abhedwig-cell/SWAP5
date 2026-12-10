# Prospective E52 terminal transition component

Status: declared before compilation/execution; no qualification or admission yet.
Baseline is actual E51 code M e0536290049a9f48ed593585dab9820666b4675c.
E51 formal metadata is pending its final canonical runner. This work does not
promote that pending state or execute its closed source owner at a new HEAD.

This separate new component retains E51's physical control volume, warm soil
and initial positive liquid/ice coexistence at 0 C, its explicitly declared
previous-soil-temperature contact and atmosphere evaluated at that initial 0 C.
It replaces the final positive-ice domain by a completely empty surface after
all actual heated liquid is exported into the soil. The empty surface has no
temperature. The actual exported liquid has its own known caloric temperature,
between 0 and 50 C, and is the sole donor for the actual soil top water face.
Every other original E51 component operation stays literal after renaming.

There is no second top heat/contact owner or independent liquid donor owner.
Soil/surface contact and actual liquid sensible enthalpy are internal transfers,
cancelled once in the combined control volume. Actual atmosphere, rain/snow,
vapor, bottom/distributed liquid and displaced gas are exterior ports. Each
actual caloric parent, every local cell, the complete interval energy/mass and
the internal receiver mass/enthalpy must be independently reconstructed.
Unknown active exterior donors are refused; missing terms are not set to zero.

Manufactured positive controls start with liquid 0.7 and ice 9.3 kg/m2 at 0 C,
ice capacity 2100 J/kg/K and range [-50,50] C. The two soil cells have depths
5 and 10 cm, water content [0.20,0.25], initial temperature 15 C, saturation
0.45, solid capacity 1.4 J/cm3/K, water capacity 4.18 and gas capacity 0.001212.
The first receives the actual full exported liquid; displaced gas leaves at
its actual donor temperature. Interior conductance is 0.01 J/cm2/K.
Absorbed shortwave is prospectively 4e6 J/m2 (second positive 4.2e6); albedo,
emissivity and air contact are zero in these controls. Initial contact is
0.001 J/cm2/K (second positive 0.005). Other positives add known rain and
sublimation or a declared bottom-water/gas transfer. These are isolated test
parameters, not historical measurements, field calibration or a B1 repair.

Fifteen prospective negative controls include nonterminal positive-ice output,
wrong/unavailable caloric domain, wrong actual receiver face or prior soil
temperature, duplicate transfer owners, cold soil and unavailable active donors.
Input/proposal/observer identity and valid direct retry after every refusal must
be exact. Negative local errors that cancel in the column and double-counted
internal contact must be detected. Fixed gates remain 1e-9 J/cm2 for local and
whole energy, 1e-12 kg/m2 mass and 100-digit independent arithmetic.

This component has no accepted transition state. Its proof cannot establish a
persistent owner, fixed origins across a domain switch, native cold continuation,
an original-water regime transition or four-context qualification. Those require
separate later proofs, including treatment of binary64 full export versus
primary real128 mass without stock repair, origin reset or changed demand.
The original B1/default remains literal; no original numerical defect is known.
Whole-SWAP/historical scientific equivalence remains NOT_QUALIFIED.
SWTILL=1 with SWBOTB=9 remains excluded, including negative model selections.
