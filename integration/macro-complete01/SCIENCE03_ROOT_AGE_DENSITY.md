# Root-age weighted flux contract

For one proved growing nonlocal front F(s) with F'(s)>=0, newborn material at candidate time q is parameterized by s=q-r^2, r>=0. Spatial coordinate is x=F(s). The positive spatial measure is dx=2r F'(s) dr (reversing limits). Sorption density is wall*Smax*(gap/R)^alpha/(2r), Darcy density is D(x). Thus the weighted integrand is

    max(wall*Smax*(gap/R)^alpha*F'(s), 2r*F'(s)*D(x)).

Here wall=4P/diameter*sqrt(1-sum(C)/H), R=theta_s-theta_r and gap=theta_s-theta(q)+T(q)-T(s). D retains the original Darcy wall population and has no extra geometry multiplier. For r>0 this follows from multiplication of the existing max by the nonnegative Jacobian, not an altered constitutive rule. At r=0, T(q)-T(q)=0 and x=F(q), so sorption has the finite continuous weighted limit wall*Smax*((theta_s-theta(q))/R)^alpha*F'(q); weighted Darcy is zero. This also covers zero deficit by its continuous zero power. No density at zero age is manufactured, and no small positive age is substituted.

This component's caller must prove the same-owner front, true birth relation, positive spatial orientation, actual reference increment and same-state hydraulic view. Arbitrary caller parameters cannot authorize a source. Old material has a different coordinate chart and retains its actual birth. The component alone does not establish a complete spatial quadrature allowance or water amount/row.

Implement a small independent native arithmetic interface with explicit root-age and positive front derivative, bounded inputs and a charged point visit. Check nonzero equivalence to the sealed original density, the exact newborn limit, coordinate/front uncertainty boxes, sorption/Darcy dominance, uncertain max, zero budget and invalid orientation. Existing source/codec/owner signatures and production dispatch remain unchanged.

The native arithmetic component is implemented as mod_macropore_root_age_density with a two-module compile closure (disc arithmetic plus weighted leaf). It does not import the host or consume a history object. Its input has an explicit nonnegative real128 root-age and front derivative; no redundant absolute clock or zero-age density is present. Every evaluation costs one visit, and zero remaining budget refuses at one without partial output.

O0/O2 give identical output for original sorption/Darcy points, the actual end-front derivative at the newborn tip, a positive root1e-200 (whose square cannot be stored in binary64), zero deficit/gap at the tip, invalid root/orientation, and invalid uncertainty. The finite tip has exactly zero weighted Darcy. The nonzero-age expression agrees with the existing source law times its positive Jacobian. Every one of128 input-uncertainty corners is checked independently for sorption, Darcy and an uncertain max switch. Parameter/input/executable/compiler identities and all raw controls are preserved. Conditional real128 numerical discs are not formal IEEE interval proof.

The native current198 source/object closure is unchanged. No source owner automatically uses this arithmetic component yet. A token certified by the same physical owner, positive Jacobian, chronological reference gap and complete outer spatial-error proof remain necessary before flux-integral admission. Whole goal remains false; no original model period launched.
