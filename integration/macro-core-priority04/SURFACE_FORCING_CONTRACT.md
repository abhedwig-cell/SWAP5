# Original first surface forcing mapping

Status: selected first-request mapping, not a coupled period qualification.

The source-only oracle preserves the first ETpot inputs/outputs before the soil
step: ETref0.36800000000000005mm/day, soil factor1.2, pond factor1.25, cover
0.04943620309959662, crop factor1.2, LAI.13 and empty canopy capacity.0026cm.
It also captures the initial Boesten coefficient.79 and zero SPEV/SAEV plus the
first prepared (not accepted) Rutter/Boesten result. This is not a later native
checkpoint or a substituted crop history. Original macro/root/request/rain
packets remain byte identical when these read-only observations are added.

Map those values through existing daily atmospheric demand, wet-canopy demand,
Rutter and Boesten components. Use detailed rainfall to resolve the actual first
dry interval. Compare each rate and proposed memory against its original value
within8machine epsilons times max(1e-6,abs(expected)); zero values remain exact
in the observed case. This bounds input/operation rounding only, never changes
the coupled solver's mass, residual, temporal or iteration gates. Component
formulations remain unchanged and their broader qualification is inherited only
within its existing scope.

The first actual weather-file route found a concrete reader defect: an empty
CRLF line has a terminal CR, which the existing parsing copy attempted to read
as a data record. Strip a single terminal CR from each parsing copy while keeping
the immutable original source bytes exact. Apply the same rule to the new rain
adapter. No source file, numeric field or scientific equation is normalized.

Validate O0/O2 using source-prepared and actual-file ETref, LF/CRLF semantic
identity, and the original canonical reader as the unchanged LF reference. Keep
the original reader's CRLF refusal as a negative control. Its public module bytes
must be exact when compiled with the same source basename (the compiler embeds
that basename in the module header). Requalify all selected detailed-rain routes
after the parsing-copy change, including blank CRLF lines. Maximum20s per native
route; no soil-water model period is launched.

The remaining integration must carry actual canopy storage and Boesten memories
through the current FMR transaction and compound native restart. Do not retain
the first-window prescribed surface rate for a historical day. Daily static crop
development and ordinary drainage also remain necessary original application
owners; no WOFOST or artificial heat process is required by these inputs.
