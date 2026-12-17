# Bounded CURRENT point / NEXT numerical work policy

`partitioned_actual_point_patch` adds `patch_shared`, `patch_ground` and
`patch_boundary` on owned frozen copies after `initial_actual_port_probe` and
before geometry memo/profile. The existing Boundary signature and automatic
memo target are preserved. Rebuild all request/result dependent objects.

Request `operational_partitioned_actual_point` defaults FALSE. Enabling this
mode changes numerical search order, not the constitutive equations or native
admission limits. The caller must attest it as an experimental work policy.
Only CURRENT actual-water corrections with a distinct produced predictor from
THIS interval, ready/observed/native-admitted ports and exactly matching seconds
can inspect. Initial predictors, proposal contexts and global accepted hints
are excluded. A produced NEXT result may supply the next correction's numerical
seed; its physical outputs never supply admission.

Pre-increment corrector counts 0..5 are the first six attempts. Counts6 and7
reserve two original FULL attempts. On the first six, the existing inspector packs CURRENT
material coordinates and makes one fresh FULL point attempt. Only an actually
evaluated point (`produced` or `solver_iterations>0`) which is not locally FULL
admissible can return unavailable early. A finite but out-of-range seed or other
preloop rejection retains the old search. A locally admissible point also
retains the old search; the inspection's physical result is discarded.

The diagnostic result flag `operational_partitioned_point_declined` has no
physical authority. Boundary snapshots it before its existing once-only NEXT
call can overwrite the result. If NEXT fails, Boundary makes one original
CURRENT full/scalar-search recovery with BOTH shortcut flags disabled and
internal `operational_force_current_search=TRUE`. That child cannot re-enter
NEXT. Its timing remains included once in the outer call. On BOTH final counts6/7 the two
shortcuts are disabled before the original CURRENT search. The penultimate
FULL solution can therefore publish a corrected phase/view RHS through one
additional native-water update before the eighth-attempt admission check.

NEXT remains unadmitted and cannot accept water or commit material. Immutable
S0, actual qtop, original eight-corrector limit and all current FULL/sign/native
PW31/E13/owner/port/root/water/heat admission checks retain their original limits.
Private-point refusal does not establish that another CURRENT root is absent.
Component work reductions do not establish full-column runtime or field GO.
