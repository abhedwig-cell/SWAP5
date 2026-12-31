# SWAP 4.3.1 reference workspace

This subtree contains the legacy reference material used to verify SWAP 5. It is deliberately isolated from SWAP 5 production code.

## Reference levels

- **B0** is the immutable SWAP 4.3.1 audit baseline.
- **B1** is B0 plus an ordered set of admitted, qualified legacy bug fixes.
- **B2** is SWAP 5 in full-accuracy `reference` mode.

## Layout

```text
b0/
    SOURCE_IDENTITY.md
    file-manifest.sha256
    verify_source_archive.py
    ENCODING_NOTES.md
patches/
    <audit-id>/
snapshots/
    B1.0-bootstrap.yml
    ...
    B1.12.yml
    B1.13.yml
b1-manifest.yml
```

`b0/` is immutable. The canonical B0 source archive contains 63 Fortran members. Raw-byte identity is controlled by the source-archive hash and `b0/file-manifest.sha256`; newline or encoding normalization is not allowed for B0 identity. `SWAP/MOD_RIA.f90` contains non-UTF-8 bytes, so a text-only unpacked Git copy may not claim byte-exact B0 identity.

## B1 representation

B1 is an ordered derivation rather than a duplicated source tree:

```text
B1.x = B0 + patch A + patch B + ...
```

Every admitted patch must have a stable audit ID, reproduced B0 defect, intended rule, minimal correction, exact stored patch identity, canonical B0 preimage identity and qualification evidence. When patches share a source member, the later patch additionally pins the exact ordered predecessor preimage. Published snapshots are immutable audit records.

## Current state

```text
B1.0-bootstrap = B0
B1.1           = B0 + SWAP-001
B1.2           = B1.1 + SWAP-005
B1.3           = B1.2 + SWAP-006
B1.4           = B1.3 + SWAP-007
B1.5           = B1.4 + SWAP-008
B1.5p1         = same intended source as B1.5, provenance repaired
B1.6           = B1.5p1 + SWAP-009
B1.7           = B1.6 + SWAP-010
B1.8           = B1.7 + SWAP-013
B1.9           = B1.8 + SWAP-012
B1.10          = B1.9 + SWAP-002
B1.11          = B1.10 + SWAP-011
B1.12          = B1.11 + SWAP-019
B1.13          = B1.12 + SWAP-020
```

Historical B1.2-B1.5 contain provenance metadata defects discovered by VQ-1c and remain audit records rather than exact executable oracles. B1.5p1 repaired those identities. B1.6-B1.10 then admitted SWAP-009, SWAP-010, SWAP-013, SWAP-012 and SWAP-002 in order.

`B1.11` admits SWAP-011. B0 used the default Mualem-van Genuchten hydraulic-conductivity derivative in the implicit Richards Jacobian for hydraulic models whose implemented conductivity relation is different. The correction makes the Jacobian derivative consistent with the actual active `K(h)` relation for hydraulic models 3 and 5-12. Model 4 remains the standard-MvG control.

The historical E7 implementation was recovered and verified byte-for-byte. Because B1.10 already contains overlapping SWAP-009, SWAP-010 and SWAP-012 corrections, B1.11 uses a separately identified mechanical ordered-admission transform derived from exact byte authorities. The complete canonical B0 archive replay reproduces the frozen B1.11 identity exactly.

B1.12 corrects repeated soil return of daily dead-leaf DM in actual N-active
classical WOFOST (SW_WOFOST=1). Potential, N-OFF, soybean and grass retain
B1.11 behavior. See patches/SWAP-019/qualification.md for source/harvest/reset
scope and remaining SWAP5 production gates. Historical evidence keeps its
explicit reference pin.

B1.13 corrects unwritten microscopic root-water-uptake lookup entries at the exact -20000 cm cutoff. Macro uptake is unaffected. The qualified scope, negative control and full-model comparisons are in patches/SWAP-020/qualification.md. Reconstruct from the immutable qualified B1.11 authority using `python tools/vq/b1_13_reconstruct.py --qualified-b111-authority --output-dir <new-directory>`.

The current corrected-reference identity is:

```text
snapshot         B1.13
members          63
source bytes      1,887,091
manifest SHA-256  19b24da1f122e9f99bf825b3038c3f51a46cd28bf86dc770d30311536d3edd94
```

SWAP-003 and SWAP-004 remain outside the admitted B1 line.

## Boundary to SWAP 5

Production kernel/runtime code must not depend on implementation structures in this subtree. Reference-build and verification tooling may use it to reproduce B0 and construct qualified B1 snapshots.

Legacy B1 evidence does not replace the transaction-aware unrounded B2 mass-accounting gate. SWAP5 reference qualification remains fail-closed until the relevant integrated B2 reference contracts are satisfied.

## Source discovery for resumed work

Pin the exact Git ref. Check `b0/`, `b1_10_source/`, `b1_11_frost_source/SWAP/`, `recovered/`, `snapshots/`, `patches/` and `frost-corrections/` before reporting that historical source is absent. Use `b1-manifest.yml` for identity and the owning work-unit evidence for corrections. A local DNS failure does not prevent use of a connected GitHub file reader. Verify B0 archive byte identity separately from an unpacked source tree.
