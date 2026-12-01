# Prospective conservative initial-cell subdivision

The first finer-grid SaltFarm runs are retained as zero-day original-reader
refusals: NUMNOD195 in the genuine initial state differs from the refined grid.
They cannot supply a spatial convergence result. No historical input is replaced.

A separate explicitly derived audit input now subdivides each original cell
uniformly by2 or4 and copies its original H, TSOIL and CML values into its child
cells, retaining every other initial scalar and original layer/property/forcing
card. This is a declared piecewise-constant interpretation of the original
discrete initial condition, not a recovered measurement or smooth interpolation.
With unchanged material parameters in each sublayer, identical child head gives
identical constitutive water content and child concentration; subdivision should
preserve the total initial water and chemical inventories. Verify those totals
independently from first-day actual start stocks to1e-10cm and mg/cm2, before
using the derived runs in the ladder. Do not waive a failure of this check.

Use fresh input/build/output names and the original source-bound public route,
DTMAX0.01,400days and the previously declared screens. The original-grid member
remains the previously executed0.01/grid1. Report the two original refusals and
the distinct mapped ladder together. The result is conditional on this discrete
initial-field interpretation and does not qualify arbitrary remapping/restarts.
