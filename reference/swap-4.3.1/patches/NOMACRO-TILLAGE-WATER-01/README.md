# Explicit simple redistribution reference

This proposal retains the complete original and matching35 reference in the
adjacent NOMACRO-TILLAGE-MATCHING-READS-01 directory. Only Adapt_WC_H case1 is
replaced. The original source remains an independently executable negative
reference; its errors are not relabelled as successful physical simulations.

The original module loses an existing1cm technical pond sentinel with unchanged
water contents after authentic Grassgrowth initialization, on O0 and O2 at actual
source808288315b172d7895be21ed21c24a6eb017835d. Its surplus term is nonpositive
for oversaturated nodes and pond=summ overwrites pre-existing water. Its later
refill compares a volumetric difference to a water depth and does not recompute
heads after refill. These are separate conservation and consistency defects.

The explicit reference clips excess above updated saturation into a water-depth
pool, fills available soil capacity from the bottom upward using node thickness,
and adds any remainder to the existing pond. It computes all final water
contents before recomputing heads. Thus the intended invariant is
pond + sum(theta*dz), including existing pond water. No mass tolerance, carrier,
whole-step budget, kernel or global B1 manifest is changed.

Native envelopes use distinct SW5TWI01/SW5TWP01 magic and the new physical source
hash. Earlier original/matching35 native bytes retain their original identities.
Source/native structural inverses are implemented; actual native qualification
is pending. This does not admit active SWTILL or qualify management/field data.

The case2 branch, derived hydraulic caches, event calendar, joint host/private
rollback and output ownership remain explicit work in the coupled36 batch.
