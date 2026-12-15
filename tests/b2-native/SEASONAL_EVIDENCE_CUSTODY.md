# Executable byte identity in focused seasonal evidence

The focused seasonal runner previously relinked an unchanged source image on
every invocation. On Windows the PE linker timestamp/checksum changes the
executable SHA even when all instructions, source and physical output match.
It now reuses an existing executable only if an actual build/run receipt
matches its complete source image, source hashes, compiler, frozen-source
archive hash and executable SHA. An unknown existing executable is refused
before overwrite. A fresh successful link gets an immutable image receipt
before native execution, so rejected/timed-out native runs retain build custody.
Repeated execution verifies the executable SHA again after the native trial.

A read-only audit of75 seasonal receipts in the winter evidence archives found
two missing original executable SHAs, both supply-control members of
`winter-V4-native-local-derivative-supply-proof.zip`. The stored files were later
same-image relinks. Every other expected executable SHA was already retained.
The two original byte strings were recovered by restoring ONLY PE COFF linker
timestamp/checksum header bytes. Their complete SHA256 equals the ORIGINAL run
receipt, not a new identity. No instructions, sources, receipts, physical output
or immutable archive were altered. A separate corrective custody payload retains
the mismatches, exact recovered original binaries and original-byte SHA checks.

The subsequent surface-initial-guess comparison uses actual identical executable
bytes for both numerical modes at each optimization level. The runner's actual
Full Richards/phase material fixture repeated with zero compile/link commands,
the same executable SHA and exactly equal full native stdout. A stale image
binding is separately refused. These are custody/execution checks; they do not
change or qualify physical equations or regional coverage.
