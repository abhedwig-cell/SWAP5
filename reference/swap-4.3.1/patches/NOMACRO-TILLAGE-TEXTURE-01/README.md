# Explicit model2 texture dependency and active-layer domain

The original private texture reader is conditional on heat1/calc2, although
default tillage model2 consumes silt/clay. This separate reference reads those
authentic fields for model2 in the existing Read_Tillage parser context.
Models1/3 gain no requirement. Its ratio domain requires finite positive clay
only on affected horizons; original fraction bounds remain[0,1]. No epsilon,
extrapolated ratio or artificial management data is supplied.

The preceding hydraulic reference and all original process equations, including
iRedist2, remain unchanged. The generator provides exact structural inverses and
distinct initial/post/coupled source identities. See the manifest and
`docs/science/NOMACRO_TILLAGE_COMPOSITION38.md`. Active management, complete event
history and whole-host/output qualification remain open.
