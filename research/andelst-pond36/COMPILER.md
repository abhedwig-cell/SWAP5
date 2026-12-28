# Independent replay correction

The [six-file test change](https://github.com/abhedwig-cell/SWAP5/commit/497d9fdaf68574db63e97709f33524b5d8917f09) is a direct successor of #2150 at 0def5658384568c726461437953e056cdc7bc1c9. It has no production delta or dependency on this research branch. Full tree 3519f00c8d48418141d65eedfe7bd6ab8549961c was tested locally and verified against the GitHub tree. The remote commit was then checked with verify_scope.py and all 30 test_scope cases. No canonical admission follows.

## Reproduced discrepancy

The [hosted job on #2150](https://github.com/abhedwig-cell/SWAP5/actions/runs/52329384646/job/161844181298) failed exact replay of dry and wet covering transfer, surface input, rapid drainage and perched continuity. In the first comparison the dry accepted H2 was -66.629577345080222 at O0 and -66.629577345080236 at O2. Byte 276 of line 6 differed. The wet case also had different low bits of H2. The A9 and A10 logs show a changed matrix residual with unchanged printed exchange. Three of these checks also failed on [the parent run](https://github.com/abhedwig-cell/SWAP5/actions/runs/52317872877).

GNU Fortran 14.2 with the unchanged dry test and local defaults passes. With -mfma -ffp-contract=fast it reproduces both dry H2 values, the failure position and both wet H2 values. With -mfma -ffp-contract=off the dry and wet logs agree exactly. This is a sufficient reproduction of the discrepancy. The hosted job did not log its effective compiler target flags, so a unique attribution to a specific hosted CPU is unwarranted.

The change uses the same -ffp-contract=off option as app/hybrid_water/fortran_build.py and preserves the exact cmp calls, compiler checks and model thresholds. The four scripts passed at O0 and O2 with this option, both in the test tree and in the local FMA stress build. An initial concurrent compiler process for the first script was killed. Its isolated rerun passed. The source guard authenticates the new literal test files before running the previous validation against its original parent. Negative tests reject altered flags or reader bytes.

## Repeat from the test commit

```sh
export PYTHONDONTWRITEBYTECODE=1
d=integration/architecture-modularity01
python "$d/verify_scope.py" --output "$external/scope.json"
(cd "$d" && python -m unittest test_scope)
for t in _migmac01_active_e2e a9_top_input a10_rapid_drain _perch20_transaction_continuation; do
  bash "tests/fpm/run_ppa_wu05${t}.sh"
done
```

The CI status on #2148 and #2150 belongs to those existing commits. No hosted pass or merge is claimed for this isolated follow-up. The coordinated #2154 branch excludes this stack.
