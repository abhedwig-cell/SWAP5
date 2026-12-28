# MOD37. Groundwater ceiling versus driving potential

Follow-up to [MOD36](../andelst-pond36/README.md), for #1386, #1458 and #2105. Canonical observed at 8a453b14502a3396fb547859575c59403d31118f. No production code, guard, historical archive or canonical ref is changed by this experiment.

## Conclusion

Do not transplant the historical main-domain ceiling at the zero-pressure crossing. It is not equivalent to a ceiling at the highest hydraulic potential of the donor water. In a static connected saturated column the levels coincide; in a nonhydrostatic column the pressure head plus elevation varies. In the existing exchange model ordinary saturated incoming flow requires a positive local driving difference. For a hydrostatic macropore reservoir, the highest total head of contributing matrix cells is a physically motivated candidate upper level for water admitted solely from the matrix. It is not a new calibrated coefficient or proof of the complete physical model. See the [wall potential contract](../../integration/macro-core-priority04/HYDRAULIC_WALL_CONTRACT.md).

## Pressure, not the derived groundwater coordinate

Reproduce the failed MOD36 reverse intervention using O0. Instrument the physical temporal error just after computing the physical norm, without changing its value. Record topology mismatches separately. The last refusal in each case is dominated by the maximum nodal pressure difference between the full and two-half-step endpoints. It is not caused by the groundwater projection or mismatched domain-bottom topology in these three trials.

| Day | Final temporal error (cm) | Node (one-based) | Groundwater difference (cm) | Max layer/domain storage difference (cm) |
| --- | ---: | ---: | ---: | ---: |
| 104 | 4.5310 | 89 | 0.06711 | 1.1804e-7 |
| 410 | 3.7061 | 88 | 0.01897 | 7.2867e-8 |
| 438 | 5.1355 | 88 | 0.02149 | 1.3681e-7 |

The existing 1 cm criterion stays in force. In every case the stdout, committed trace, flux trace, initial and retained native states reproduce MOD36 byte for byte. All 7, 21 and 7 rejected subdivision checkpoints roll back byte for byte, including the last retained checkpoint. The prior MOD36 receipt verifies zero solver and mass rejection counts on the final attempts. None publishes a completed daily state. This is different from the previously documented groundwater-topology failure, where a near-zero head changes the connected-component label. The pressure discrepancy here is real in the discrete solution; its full nonlinear causal chain within the coupled saturated pressure solve is not isolated by this observer.

## Replace only the level in the private intervention

Under the existing MOD36 selection (ordinary saturated matrix inflow above 1e-7 cm/day, summed other potential inflow below 1e-7 cm/day), calculate Hmax = max(h_i + z_i) over cells contributing strictly positive ordinary saturated inflow to the main domain. Integrate the main-domain geometric capacity below Hmax using the same MOD36 cell fractions. Clip it at the full physical capacity. Apply it only when the projected stock would exceed it. This private variant recomputes Hmax on the trial; a binding implementation would require a separately qualified moving-limit Jacobian. The experiment intentionally does not qualify that branch.

On days 104, 300, 301, 410 and 438, O0 and O2 reproduce every initial and final native byte, state and flux trace, and stdout of the corresponding unmodified MOD35 one-day run. The O2 variant removing the 1e-7 cm excess threshold also reproduces these bytes. An additional O2 shadow observer gives the following margins, computed as cap minus accepted storage minus potential inflows plus potential outflow. These are counts of solver evaluations, not distinct accepted steps.

| Day | Eligible evaluations | Minimum margin (cm) | Evaluations with Hmax above GWL | Maximum Hmax minus GWL (cm) |
| --- | ---: | ---: | ---: | ---: |
| 104 | 19980 | 0.02879655 | 19980 | 2.53936 |
| 300 | 6583 | 0.03840706 | 6583 | 45.03164 |
| 301 | 7821 | 0.00030419 | 2147 | 17.55205 |
| 410 | 18171 | 0.03098591 | 18171 | 1.96880 |
| 438 | 18483 | 0.04142117 | 18483 | 2.95690 |

No potential-cap intervention binds. All 20 completed daily windows have a water-balance residual at most 1e-9 cm and execution time at most 20 seconds. They start from the MOD35 predecessors, not from the original 4.3.1 trajectories. The selected days are not an independent sample. This rules out the need for this extra potential cap on the selected trajectory; it does not prove that the full capacity is sufficient for every forcing, domain or timestep. Nor does it prove equivalence of 4.3.1 and SWAP5.

## Migration decision

Retain the conservative geometric storage bounds and gradient-driven wall exchange as the research candidate for the existing 481-day water route. Do not copy the disconnected zero-pressure ceiling just to match historical endpoints. Do not introduce the redundant potential-cap variant in production. Carry the original and revised numerical trajectories separately, require the existing complete water budget and full/half temporal checks, and keep the differences in the 4.3.1 reference visible. The next decision is independent scientific qualification of the revised saturation exchange on another original macro project and a controlled hydrostatic/nonhydrostatic example in which a donor-potential cap can actually bind. Avoid further one-day retrospective threshold fitting. Public admission and integration remain separate.

## Replay

From the same source root and build identity used by MOD36, after running MOD36's replay with its --bounds option, export absolute paths to the MOD36 research scripts, output directory and two build006 application bundles. Use a new external MOD37 scratch directory. The MOD36 vO0-1, vO2-1, limitO0 and limitO2 subdirectories and compiled objects must still exist. Python assertions must be enabled.

    export MOD36_STUDY=/absolute/path/research/andelst-pond36
    export MOD36_SCRATCH=/absolute/path/mod36-scratch
    export MOD37_SCRATCH=/absolute/path/new-mod37-scratch
    export BUNDLE_O0=/absolute/path/build-O0/build006
    export BUNDLE_O2=/absolute/path/build-O2/build006
    mkdir "$MOD37_SCRATCH"
    study=research/andelst-pond37
    python "$study/trial37.py" O0 historical 104 410 438
    python "$study/trial37.py" O0 potential 104 300 301 410 438
    python "$study/trial37.py" O2 potential 104 300 301 410 438
    python "$study/trial37.py" O2 potential-strict 104 300 301 410 438
    python "$study/trial37.py" O2 potential-shadow 104 300 301 410 438
    python "$study/verify37.py" "$MOD37_SCRATCH/results.json"

The diagnostic intentionally recompiles the large backend only for O0. An attempted O2 backend diagnostic build was killed by the environment during concurrent compilation. O2 potential variants instead reuse the unchanged verified backend object. The source of the historical MOD36 cap is SHA256 checked by the script; the public backend source is checked against the application build receipt. Run builds sequentially on memory-limited hosts. [Results JSON](results.json) records timings, hashes and measurements; timings are host dependent. The replay verifies exact identities within the same compiler and baseline, not cross-compiler bitwise equivalence of the failed intervention.
