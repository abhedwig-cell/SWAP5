The native contact-path primitive now qualifies exact pooled contacts across
cell seams for a declared affine path of already-supported actual capacities
and actual endpoint cell stocks. It supplies the missing geometric birth/death
maps. It does not yet add an absorption-history owner, codec or runtime option.

Original MPVOLUME(2) restores lost capacity at domain scale, with a top-down
prefix and proportional restoration. A local C=max(Cpred,Wcell) is only a
one-cell limit. The earlier native original/component comparison and its actual
two-domain geometry checkpoint/followup bytes were read from their preserved
archive and SHA256-checked for these controls. Current callers retain those
actual capacities; they do not replace them with equilibrium partition ratios.

For one surviving pooled domain on a declared path fraction f, put

    C_i(f) = C_i0 + f*DeltaC_i
    W_D(f) = (1-f)*sum(actual_W_i0) + f*sum(actual_W_i1)
    B_i(f) = sum(C_k(f), k below i)
    W_i(f) = min(C_i(f), max(0, W_D(f)-B_i(f)))
    z_i(f) = H_i*W_i(f)/C_i(f), for C_i>0.

The min/max expresses the pooled storage law; it does not clip a nonlinear
residual or modify accepted water. Each crossing of W_D with a cumulative cell
capacity is an explicit seam. Between seams, a cell is dry, full or has a
rational partial front. Its inverse material crossing is

    f(z) = [z*C_i0-H_i*(W_D0-B_i0)] /
           [H_i*(DeltaW_D-DeltaB_i)-z*DeltaC_i].

Its direction follows the constant numerator of the rational derivative.
Stored seam identities preserve exact full/dry interfaces instead of creating
rounded wet slivers. The helper uses real128 scratch arithmetic, charges build,
queries, inverse crossings and seam searches, and refuses more than256 seam
intervals or exhausted20000 work. Zero-volume opening/closure needs an explicit
topology event. A real128-unresolvable endpoint pocket is refused, not erased;
the actual binary endpoint water arrays must be reproduced exactly.

Eleven selected paths pass O0/O2 and an exact Fraction oracle: original accepted
geometry/followup, source-derived closing/reopening for both domains, rigid
rise/recession, an always-absent middle cell, a positive pocket smaller than the
binary64 domain-sum spacing, and112 cells with one crossed seam. Repeated
source-derived segments locate death and a later new birth at the same material
coordinate. This is a prescribed contact cycle, not a coupled absorption cycle.
Native work is at most3721 per selected path; the actual current198 candidate
witness uses5836. Every route finishes within20seconds. Genuine build refusal,
direct retry, unchanged existing scratch queries, nested query budget status,
topology, interval-cap and sub-real128 roundoff refusals pass. This does not
replace full host rollback/native qualification.

The current native candidate builder also supplies a decisive negative witness.
Using the original two-domain/two-cell closure context and a declared constant
matrix alpha1 source limit, it accepts its existing raw frame construction. At
the midpoint, domain2's top cell is physically dry under the common pooled
ledger; the raw affine-height frame assigns about0.25cm wet height. Multiplying
its independently interpolated heights and capacities implies about0.0075cm
extra domain water. Exact rational arithmetic agrees with O0/O2 native output.
This is a mismatch of within-frame physical paths, not a claimed accepted full
runtime water-balance failure. Current GROW refuses nonconstant geometry; that
guard remains. Removing it would not repair the contact history.

The next native-history contract therefore requires actual endpoint cell water
stocks alongside supported capacities, a distinct contact-path/source identity,
and common column/frame time/topology ownership. Existing rounded wet heights
do not reconstruct arbitrary lost stock bytes. Old affine-height histories must
retain their original identity; no automatic reinterpretation is admitted.
Reconstruct births/deaths from the common pooled path, keep surviving cohorts'
original birth maps, stop production at first actual drying, and give rewetted
material a fresh wet event. Retain the already accumulated theoretical counter;
wet contact death remains distinct from saturation/absorption-epoch closure.

An affine path of supported endpoints is an explicit temporal approximation.
Original nonlinear shrinkage and nonlocal capacity restoration along an evolving
matrix path are not proved affine by this component. Their seams, actual common
state and wall-factor history still require qualification before runtime source
composition. No scalar history metric, history compression, dynamic-runtime
admission, field period or budget/tolerance change follows. Original day66 is
UNKNOWN and the full scientific migration remains open.
