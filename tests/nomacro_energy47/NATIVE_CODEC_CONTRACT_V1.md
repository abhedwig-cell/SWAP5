# Prospective typed-owner native codec

Status: codec design before implementation/execution. No public/native application
qualification follows from this contract or an encode/decode unit test.

The codec has no files, original-water globals, callbacks or numerical solver
calls. It encodes only the explicit accepted thermal47 state. The outer adapter
owns file I/O and binds the actual model/source/compiler/forcing/context. The
immutable material/layout context is supplied explicitly and shared, not copied
into every column's dynamic checkpoint.

Native words are int64: eight-byte magic S5TW4701, version1, node count, ready,
step count, real64 clock bits,64-byte context identity, five real128 origin/export
values, allocated/size/data for water and temperature, then the complete existing
E45/E15/E08 result-bit encoding. Real128 values use two int64 words and retain all
bits. Array counts and allocation flags are canonical and bounded by the actual
context before allocation. No pointer, heap address or padding is persisted.

Decode builds a private candidate. Shape, context, expected clock, finite/domain
values, full-origin energy/water and the complete accepted-cache/temperature join
must pass before publication. Re-encoding must match every original word, with
no trailing data. Encode validates the same state before returning any payload.
Wrong context/clock, malformed shape, extra/missing words and an inconsistent
cache are negative controls. Original source identities and failure roles remain
unchanged. No clipping, budget change or balancing correction is permitted.

Tests reuse the already captured real populated owner states from the local
two-interval probe. Independent byte conversion of that documented debug snapshot
provides a codec fixture; no E45 model interval is repeated just to exercise the
codec. A fresh Fortran worker must reconstruct every captured state/cache byte,
and the native words must roundtrip exactly. Own public result.end/macro.bin cold
continuation and real pending-writer refusal still require the actual-water
adapter qualification.

SWTILL=1 with SWBOTB=9 remains excluded, including negative tests.
