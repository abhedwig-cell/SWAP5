# SWAP-020 candidate (not admitted)

Issue: https://github.com/abhedwig-cell/SWAP5/issues/2137

Target: SWAP/RWU_micro.f90, get_MFLP_K. B1.11 archived target blob 7837818b1e556463bda81dcf0600c8069e74c32d; B1.12 SWAP-019 changes only WOFOST files. SHA256 preimage cac3d723cc11fb001878d53f2747bbff9fd53fb22949b682906df4361cb90477; corrected 4bda65181fad4feed01e709334af42cc64ebe48d45191693191240d8964ece64; patch b6134efaf43a849f65f3c104af255bcf5f7a632aba8ba2c43d0206b9252bcf5f.

## Mechanism and correction
The last logarithmic grid cell is shorter than one full index interval: 100 log10(20000) = 430.1029995664. The old implementation initializes M through 430 and K through 429 but can read index 431. Use ceiling and anchor index 431 at the exact cutoff; initialize K there from the soil hydraulic function and integrate the shortened first interval. Normalize interpolation by the true log-grid interval length. M is zero at the exact cutoff and continuous from the wet side. Hydraulic conductivity at the exact cutoff is physical K; the existing zero response below the cutoff is retained, hence K may have a jump across the cutoff. The ordinary grid K values are unchanged; M above the last interval gains the integral over the formerly omitted partial interval. Relative effect on actual RWU is not assumed to be negligible.

## Evidence, 2026-12-24
- Binary-safe patch application with zero fuzz reproduced the candidate postimage byte for byte.
- Python oracle passed 20,002 sample lookups over two synthetic layers, endpoint identities and monotonicity. Legacy invalid reads shown by index coverage. This is not compiled Fortran evidence.
- Run `python reference/swap-4.3.1/patches/SWAP-020/test_cutoff.py` with gfortran to compile the actual extracted routine with independent synthetic soil stubs, checks/traps, 60,006 sample lookups and repeated allocations. Not run locally (compiler absent).
- Pending: compiled isolated regression, full SWAP B1.12 build with actual soil hydraulic functions, SYMPHONICA A/B with identical inputs, water balance, transpiration and RWU, repeatability and impact analysis. Do not update B1 manifest or production before qualification.
