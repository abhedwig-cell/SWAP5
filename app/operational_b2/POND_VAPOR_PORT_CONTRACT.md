# Canonical surface/soil vapor source ports

This ON-only correction distinguishes signed soil vapor Es, surface-liquid vapor Ep,
and ice vapor Ei. Native REVA receives only Es and retains its original Emax envelope.
Native EPD receives Ep independently of the old Pond0 classification. Native isubl
receives Ei. Original OFF evaporation routing and PONDMX/RSRO remain unchanged.
The Es envelope is the original native Emax alone; Pond/rain are not added to it.

The full canonical ground PW31/E13 vapor port is Es+Ep+Ei. Its only actual soil-liquid
source is qtop(up); REVA is never added as another source. Negative vapor has Es=0;
Ep/Ei follow actual native V-to-L/I transfer channels. Positive liquid vapor contains
explicit soil-origin Es when the continuous warm interface supplies it; Ep is the
remaining native liquid-vapor channel. Phase alone cannot identify soil origin.

A requested predictor soil-liquid port is unadmitted SAME-origin solver input only.
Actual trials use frozen actual qtop/infiltration/exfiltration. Each declared Es/REVA
and Ep/EPD must independently match the existing 1e-12 mm source budget before commit;
the older coupled 1e-8 mm water feedback criterion does not replace that strict gate.
Canonical-Q receipts already include vapor latent and liquid donor energy; legacy
bare vapor/sensible corrections apply only to receipts without canonical_vapor_heat.

Routing/component proof does not qualify a connected field trajectory. Fresh complete
native actual-port PW31/E13, root, water and energy receipts remain mandatory.
