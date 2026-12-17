# Experimental seasonal runtime recovery, 2026-12-16

This is navigation to exact native evidence, not production admission. The
latest physical/numerical candidate is8860c229346. The compiled132-file O2
image7b06718d1e091bf897f93520a1bc638628f3e376e633a8ed00034afcd146e711
has executable SHAe37d5d580217f21a1d2a65985841952cf3ff41e679b177160e1026cae8621276.
Its source verification compares committed content, normalizing only CRLF and
the generated image stamp; receipts retain every actual compiled byte hash.

Key persisted changes and contracts:

- 18586e008af: discard/re-evaluate actual current ground supply deficits;
  [supply contract](WINTER_SUPPLY_RECOVERY.md).
- b7eac53c6e9: preserve real subnormal phase stocks; native PW31/E13 unchanged;
  [IEEE stock contract](WINTER_SUBNORMAL_STOCK.md).
- ee06d094721: resolve native phase storage at local Newton scales, including
  the actual near-half-linear April material; [FD contract](WINTER_LOCAL_FD.md).
- a649eedbd26 + owner081067367ea: optional local surface numerical hints;
  [surface contract](WINTER_SURFACE_SEED.md).
- 8860c229346 + owner9cffd1cffdf: optional local heat numerical hints;
  [heat contract](WINTER_HEAT_SEED.md).
- d329883b385: reuse verified executable bytes without PE relinking;
  [custody contract and correction](SEASONAL_EVIDENCE_CUSTODY.md).

All native hints/cache handles reset at interval entry/retry, and never modify
physicalT0/SF0/original inventories or become restart payloads. Both hint flags
default false. No water/Cp/heat floor, old PG62 solver change, acceptance-budget
relaxation or production dispatch change is part of these updates.

The genuine original Helsinki forest January1 through April5 prefix now passes
2304 accepted3600s intervals from its original cold seed. Both April4 native
heat failures are crossed. The independent all-step stock/exterior audit gives
maximum water2.561e-9mm, maximum enthalpy0.346198J/m2 and cumulative enthalpy
-0.617768J/m2. Native execution took325.392s. Its status remains correctly
CHECKPOINTED_PREFIX_EXPERIMENTAL_NOT_QUALIFIED; the full1035day input is not
claimed complete. Four genuine native owner checkpoints are retained.

Central SYMPHONICA custody is
`docs/swap-wofost/b2-native-evidence/winter-thermal-r5/`:

- 6cb7ab4: seeded96day positive prefix, ZIP11061763bytes,
  SHA3a4b9acab5c72fc9605413d66c0938521e5776bb2844b6ef777946fdc4f44689.
- 0538f6f: preceding actual94day thaw negative plus exact native underflow/FD
  controls, ZIP17503164bytes, SHA790fc92c9f37c61b69bef38ab68cc53c2b92320f0b3de20d80f9b6ae54620c1b.
- de2e3e0: same-executable paired hints and exact original executable custody
  correction, ZIP10261320bytes, SHAd838c0f18428240db24d481e4b8b351c4ecbfff7406d15ec459410b0912f1de5.
- 4f9ee10: historical642 January--March plus JanuaryO0/O2/cold exact proof.
  That numerical evidence is not silently inherited by8860.

Next gates: same-image genuine April6--May31 native continuation; latest-image
O0/O2 and cold continuation; current Kalm bare-ground outer two-cycle diagnosis;
then chronological completion and independent audit of the full requested
representatives. The short4cell paired heat test reduced Newton work21→13 but
does not establish a regional speed gain. No cross-host native-byte claim.
