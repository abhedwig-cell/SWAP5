# Andelst surface inflow and saturation on 28 October 1998

This isolated study compares the public v5 water application on the #2148 source with the original 4.3.1 Andelst calculation. The parent of this evidence branch is #2150, which changes tests and scope controls only. No production code, admission rule or tolerance changes here. Never import the experimental snapshots into a public run. The original material ID does not encode the experiment.

## Findings

* The plain GNU 14 O2 calculation and both observed 4.3.1 calculations (original and water projection) completed with exit 100 and swap.ok. They reproduce the 482 archived dates and all printed RAIN, DRN and GWL values including the initial row. Each reports the Ksatexm warning. The two instrumented daily water logs are byte identical. All 112 initial heads and water contents agree with v5. This only tests the effect of heat on the logged water variables for these inputs.
* For 481 daily endpoints, registered v5 minus 4.3.1 gives a mean signed difference of -0.2083 cm, MAE 2.6022 cm and RMSE 6.8740 cm. On day 410 the difference is +64.0702 cm. Both profiles have one pressure sign change, at different depths. Switching the donor on that day alone leaves the registered result byte identical. Its cause is still open.
* The original boundtop.f90 uses PNDMXMP. The lateral entry totals 40.7894 cm across both macropore domains. The v5 application supplies direct atmospheric input but inherits disabled surface pond inflow. In the exposed top cell VLMPSTSS 0.04 and polygon diameter 10 cm already reach the original conductivity cap of 1000 cm/day, even without shrinkage. The experiment binds the existing donor with PNDMXMP 0. The independent source-derived binding in refine.py verifies the input hash and geometry and reproduces all nine failure states of the initial donor probe.
* On day 2 the reference lateral inflow is 3.734 mm. Groundwater is -65.774 cm in 4.3.1 and -74.333 cm in registered v5. Enabling the donor gives -65.313 cm. Raising PNDMXMP to 10 cm in a three-day 4.3.1 control gives -74.425 cm. The shortened unmodified-threshold run exactly matches the first four full observer rows. The high threshold in v5 restores the baseline groundwater to within 1e-12 cm. The donor therefore explains most of this early difference.
* The day trials deliberately oversample wet days and large deviations. Each starts from the registered state. Selection includes any positive registered pond at start or end, absolute GWL difference above 10 cm against the archived printed values, plus days 1 and 438. Of 76 trials, 68 complete, 46 improve, 13 worsen and 9 tie. Eight refuse. The donor run from day 1 completes six days and refuses on day 7. A smaller host interval recovers eight of nine refusals at one quarter of DTMAX.
* The local subdivision driver halves only an uncommitted interval with temporal rejections and no solver or mass rejection. It compares native states before and after the rejection, keeps the nominal endpoint, limits reductions to 32 per day and checks the requested interval floor. Internal transaction attempts can be shorter. The day and child budget tests stay active. Seven of the eight independent refusals now complete. Separate runs starting at days 1, 62, 255, 297, 305, 115 and 236 complete 33 of 34 attempted days. Day 302 was not attempted after 301 refused. On the 33 completed days MAE goes from 6.054 to 1.301 cm. On five it gets worse. Day 300 alone worsens to 18.43 cm. This selected comparison cannot estimate a full-period gain.
* Day 301 fails during rainfall of 22.3636 cm/day. The final experimental driver also tries dividing uncommitted solver failures. All 112 retained heads are positive on both paths. All 117 registered-seed and 56 carried-seed inner refusals report one matrix nonlinear iteration, retry advised and zero outer iterations. Huge residual sentinels are unevaluated fields. No accepted day endpoint exists. The exact cause inside the matrix solve remains open. Next isolate the first retry return in the saturated matrix and surface boundary evaluation using these seeds. Do not relax acceptance.
* O0 and O2 give identical donor snapshots on days 1 to 3, identical local subdivision endpoints on days 7, 66 and 306, and identical retained states on day 301 from the carried seed, including after the extra solver splits. The latter replays start from identical O2 predecessors.

## Reproduction

Use an isolated GNU Fortran 14.2 environment with Python and NumPy. Keep the four study files together with this note. With an existing O2 Andelst public build, run the following from the SWAP5 root.

```sh
python research/andelst-pond34/replay301.py /path/to/macro-release06-O2/build006
```

This command reuses verified build objects, relinks only the study driver and expects two explicit refusals. It checks every rollback digest, full standard output, retained state and absence of an endpoint. This fast reproduction was tested on the original local build.

For full regeneration use a fresh checkout of 1e40ebcc9a82ce2364351cd2830078125df77afd with the reference data and archives present. Put MOD34_NATIVE.tar.xz in a new sibling directory named b34. Leave sibling b33 absent. From the checkout root run the following.

```sh
tar -xJf ../b34/MOD34_NATIVE.tar.xz -C ../b34 --wildcards '*.py' reproduce.sh
bash ../b34/reproduce.sh
```

The original comparison reused the verified MOD33 builds and 481 replay files. The regeneration wrapper reconstructs them sequentially and checks each native digest against the archived register. That fresh rebuild sequence has not been run end to end. Execution requires the existing 20-second budget per v5 day. Early exploratory 180-second 4.3.1 runs timed out and were excluded. The initial observer wrapper expected an empty swap.err even though normal termination removes it. Independent checks of successful exits, markers, input hashes, totals and archived output were applied to both completed logs. The archived wrapper accepts an absent or empty error file.

## Data

daily.csv includes initial day 0. The date uses the absolute 4.3.1 clock. Flux counters reset after day 365. The reported reference drainage was checked as conventional plus rapid drainage. GWL is signed in cm relative to the surface. The single columns are independent donor trials. The local columns carry the new states within each selected window only. Blanks are unattempted or unavailable values. MOD34_RESULT.json contains the exact metrics, source identities and archive digest. The archive includes a member manifest, scripts, reference receipts, selected diagnostics, registered hashes, the driver variants and the two day 301 reproductions. Full profiles can be regenerated with the observer. No field validation or general migration acceptance follows from this comparison.
