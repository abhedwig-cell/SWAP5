# Final clear-regime numerical retry

This changes only root-search routing for the existing experimental stationary
clear/fog graph. It changes no saturation, resistance, phase, caloric, water or
admission equation. A raw-converged active-fog trial with condensate `C <= 0`
remains refused, with reason 9. It does not prove that the clear graph has no
admissible root.

The public `trial_b2_shared_surface` has a trailing optional numerical control
`clear_regime_retry` (default true). False retains the former direct reason-9
refusal after the ordinary clear and fog searches. After both ordinary searches
fail, a final reason-9 result can now invoke the existing native reduced **clear**
search, separately on each permitted dry-leaf branch. This is limited to the
existing phase-prescribed surfaces with reduced safeguards enabled. Explicit
reference-Newton or frozen-Jacobian callers retain their prior routing.

The original complete native trial must certify a reduced candidate. All raw
residual, humidity, dry-condensation sign, phase/domain and material certificate
gates remain unchanged. No condensate is clipped to zero. A successful final
retry has output diagnostic `solver_attempt = 5`; the result is the actual clear
graph's solution, where fog is inactive, rather than a modified fog candidate.
Unsuccessful final searches retain the original failure result.

## Selected actual proof

A genuine source-bound Bratmaize request refused on 2024-06-16 at 19:00. Its
read-only diagnostic search already found an admissible clear root, but that
search was not reached by the production reason-9 return. Proof builds use the
immutable 8860 donor and only the shared-surface change plus an output-only
runtime comparator. On an actual attempt-5 result, the comparator reruns the
former numerical routing on the **same request object**, without replacing any
physical result or accepted state. No private-root serialization or accepted
checkpoint rebinding is used.

Fresh O0 and O2 trajectories both start at original 2024-01-01 and stop at
2024-06-17 00:00 (14515200 s, 168 spinup days). This deliberately selected proof
can exceed five minutes because the native crop/source restart guard must be
preserved. Both runs admit 4036 steps and produce word-identical physical CSVs,
four final native state files, and same-request comparator records. Their first
4031 ledger rows also match the original monthly reference word for word.

At the first actual request, clock 14497200 s and duration 3600 s:

| Native routing | Produced | Fog export (mm) | Maximum raw residual (W/m²) |
| --- | --- | --- | --- |
| Former routing (`false`) | No, reason 9 | -6.639747732946164e-9 | 8.385614096345293e-7 |
| Final clear retry (`true`) | Yes, clear branch | 0 | 2.750530839035898e-10 |

The same native comparison also succeeds at the next outer trial and at 21:00.
The independent whole-profile/material auditor passes all admitted steps:
maximum water error 9.82882e-9 mm, root error 1.66533e-16 mm and whole enthalpy
error 0.594688 J/m² under the existing duration-dependent budget. Neither a
physical gate nor a residual tolerance was relaxed. Existing focused warm/cold/
mixed dry-dew and fog tests pass O0/O2 with stdout word-identical to the former
shared provider. This is bounded numerical proof for one actual case, not a
completed 1035-day or 8479-cell campaign and not observational validation.
