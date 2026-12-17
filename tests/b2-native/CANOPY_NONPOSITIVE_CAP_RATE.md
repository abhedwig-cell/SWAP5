# Native nonpositive capacity-rate numerical recovery

Experimental scalar process correction; no new physical law or tolerance.
Parent authenticated original135 Kalm maize SIGFPE at native offsetc7d89,
actual module base0x7ff65a810000, with unchanged executable/inputs:
s0=.007143377846930746, rain=demand=.31511501672873204,
capacity=.008663987529324969 mm. Original endpoint is1ULP above capacity;
netfill=rain-demand is exactly zero and the false crossing divides by zero.
Source/control evidence: parent registered b2-kalm-maize-original135-fpe-observer.

For0<=S0<=C, rain<=demand and constant rates, the bounded linear ODE cannot
cross capacity. ONLY if the original computed endpoint exceeds C despite
rain<=demand, evaluate the identical analytic solution translated about C:

```
x = demand/C
p = (1-exp(-x))/x              # existing native moments, including tiny-x law
q = (1-p)/x
S1 = C + (S0-C)*exp(-x) + (rain-demand)*p
meanS = C + (S0-C)*p + (rain-demand)*q
```

Both corrections to C are nonpositive. This is not endpoint clipping or a
mass/film/Cp floor. Reuse existing native moments; do not duplicate physics.
The recovery has exactly zero overflow by the same no-crossing invariant,
rather than exporting cancellation roundoff as material. All ordinary paths,
domain refusals, wetness/evaporation conventions and caller transaction
semantics remain unchanged. The signed helper must retain that exact-zero
overflow invariant too when it delegates to this recovered nonnegative-b law.

Tests must preserve the authentic old ffpe-trap refusal and corrected O0/O2
scalar outputs; independent high-precision ODE/mass checks; ordinary old/new
native word parity outside the recovery; rain>demand real fill/overflow;
repeated/invalid trials and subnormal/no-floor inputs. A scalar proof is not
a new-image chronological crossing or full-population qualification.
