# Selected original canopy and thermal-water contract

This assessment changes no production equation, numerical ceiling or budget.
It concerns the original Andelst branch, not every available SWAP process.

## Loss of canopy capacity

Original MOD_cropdevelopment computes SICCAP=SICCAPLAI*LAI and moves positive
SICACT-SICCAP into SICCAPLOSS. Original integral task4 adds SICCAPLOSS to IINTC
and CAINTC, subtracts it from ISINTC, and clears the pending loss. The source
therefore declares interception export, rather than silently losing water.
Harvest task3 also proposes loss of the remaining reservoir; exact calendar
ordering and rotation remain a separate application contract to implement.

The existing atomic macro path already applies capacity_candidate to its
actual owned stock before Rutter integration. It includes capacity export in
the canopy residual, total mass out and the existing interception-output
trace. Its Rutter evaporation trace here includes this source interception
export. The generic Rutter event helper alone routes excess to surface; this
is not evidence that the composed atomic macro path does so.

The targeted original112cell verification starts with .0013cm canopy and
proposes .00065cm capacity, retaining soil/root/input numerical policy. Both
O0/O2 pass all25routes: accepted inventory, genuine refusal and rollback,
ordinary smaller retry, own cold/native continuity and malformed-input guards.
Capacity excess is exported once; the second half records ordinary evaporation.
No production patch is justified by this hypothesis. This is a declared process
perturbation, not an actual historical harvest or forcing equivalence claim.

## Selected heat-to-water dependency

Original input selects numerical heat SWHEA1/SWCALT2, but frost/snow are off,
SWSOPHY0 uses default iHWCKmodel1, supplied reference ET is selected, and both
fixed crops use IDEV1, SWGERM0, prescribed sowing/end dates, static root density,
Feddes drought and oxygen0/compensation0. These restrictions matter.

Original headcalc and macropore contain no soil-temperature dependency. MvG
conductivity temperature arguments occur in alternative hydraulic models4-12
and the frost multiplier; default model1 does not consume them. Root extraction
uses soil temperature for oxygen2 and frost, both excluded. Fixed IDEV1 advances
2/LCC per completed day; its diagnostic temperature sum does not drive DVS.
Meteo uses weather air temperatures and supplied ET, not the computed soil heat.
Numerical temperature consumes current/previous water content and advances the
thermal fields; no assignment to time-step selection or water state was found
in that routine. The original main calls water before heat, with frost/snow
feedback guarded by their disabled switches.

An isolated original component probe at the same first prepared112heads sets
soil temperature to0,10,30C. Actual model switches are checked before evaluation.
All node values of watcon, moiscap, hconduc and RootExtraction(2) are bit exact
across temperatures. Original initial/request/root observations remain exact;
no Newton direction, accepted hydrological day or heat PDE is executed.

Together this supports the selected water projection: water equations have no
heat-state input under these options, while heat consumes water. It does not
qualify original thermal output, thermal native restart, coupled-energy balance,
other hydraulic models, frost, snow, oxygen2 or temperature-driven emergence.
The full literal SWHEA1 application remains open. Passive heat output may be
completed separately without using unqualified heat feedback in the water core.

The protected SWAP4 manual (Report2780, soil-temperature overview) describes
moisture-dependent heat properties and frost feedback. It does not establish
the later Rutter capacity-loss bookkeeping; that contract comes from source.

## Source identity

The receipt identifies SWAP.ZIP and selected executable source separately.
Seven inspected files are exact ZIP members. MOD_cropdevelopment and swap main
remove only disabled Intel DEC blocks: Linux standalone, multiswap and ANIMO
undefined. A byte-exact filter reproduces those selected files. Both versions
and their diff are preserved; no claim that all selected files are unchanged
ZIP bytes is made. Component results retain their actual compiler/options and
do not stand in for an O0/O2 heat-period qualification.
