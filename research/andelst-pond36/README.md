# Andelst MOD36. Separating storage limits from endpoint sensitivity

Research follow-up to [MOD35](../andelst-pond35/README.md) at ef81f45c1be15ee049bf5bf53888c2092899f583 for #1386, #1458 and #2105. The public application, historical archive and canonical branch are unchanged. The application build is based on 1e40ebcc9a82ce2364351cd2830078125df77afd with the two private MOD35 patches. Canonical observed at 8a453b14502a3396fb547859575c59403d31118f.

## Main finding

One conditional storage rule materially changes the 4.3.1 end-of-day groundwater levels. When ordinary saturated matrix flow is the only appreciable input, macrorate.f90 in SWAP.ZIP computes WaSrMpDmMax from the domain volume below GWlFlCpZo. The two rate tests use 1e-7 cm/day. The historical inflow adjustment then uses a 1e-7 cm excess threshold. In SWAP5, prepare_standard_macropore_rate_request in mod_macropore_standard_rate_adapter.f90 sets the maximum from the entire domain volume. The rate bundle passes it to evaluate_standard_inflow_limit. MOD35 uses the conservative option.

For each selected day, change only that upper bound to total volume in the main domain of 4.3.1. Start from exactly the same history as the original through the preceding day. Let the model adapt its own time steps. Compare against the original MOD35 trajectory, which has its own previous-day state. All levels below are signed cm relative to the surface.

| Day | Original 4.3.1 | One-day intervention | MOD35 | Original absolute gap | Remaining absolute gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| 104 | -158.9305 | -97.4662 | -96.5351 | 62.3954 | 0.9311 |
| 301 | -46.0905 | -26.1461 | -25.9536 | 20.1369 | 0.1925 |
| 410 | -138.9815 | -74.9130 | -74.9113 | 64.0702 | 0.0017 |
| 438 | -80.3242 | -77.5538 | -77.0458 | 3.2784 | 0.5080 |

The intervention isolates the effect of this switch inside 4.3.1, including its effect on subsequent adaptive steps. It cannot determine which formulation is physically correct. The days were selected for diagnosis. Do not substitute these modified levels in the 481-day statistics.

On day 410 the largest absolute jump between adjacent accepted levels drops from 63.04 to 0.0030 cm. On day 301 it reaches 33.56 cm in the modified run even though the endpoint approaches MOD35. The absolute differences summed over layer-hour exchange amounts drop from 0.08617 to 0.00312 cm on day 410 but only from 0.09494 to 0.09271 cm on day 301.

### Water transfers

On day 410 the signed daily exchange towards the matrix changes from -0.157500 to -0.183517 cm. MOD35 gives -0.183555 cm. Bottom flux changes from 0.164412 to 0.197037 cm, close to the MOD35 value of 0.197110 cm. On day 104 the modified exchange is -0.125301 cm against -0.081800 cm in MOD35. The groundwater endpoints alone would conceal that remaining discrepancy.

On day 301 the unmodified exchange totals are 0.110201 cm in 4.3.1 and 0.109148 cm in MOD35. Absolute differences summed across aligned hourly volumes give 0.02437 cm. Summing separately over all 112 layers and all hours gives 0.09494 cm. The largest layer-hour difference occurs at node 26 in the second hour. The maximum absolute pressure difference at hourly endpoints is 18.63 cm at node 52 at the end of the day. On day 300 the largest layer-hour exchange difference occurs at node 35 in hour 14.

Reducing only the original step ceiling on day 301 from 0.002 to 0.001 and 0.0005 day gives levels of -46.0905, -26.1067 and -33.9146 cm. The corresponding MOD35 outer-window experiment gives -25.9536, -25.9597 and -25.9639 cm. Internal stepping differs. The close result at the middle setting does not establish convergence.

## Reverse experiment and decision

Applying the historical upper bound to the unchanged SWAP5 inputs at each accepted step would bind in 892 of 1,028 steps on day 104, 731 of 1,006 on day 410 and all 1,006 on day 438. It would never bind on days 300 and 301. These counts describe the unmodified trajectory. On day 301 this asymmetry matters. A perturbation to 4.3.1 changes its own trajectory, while the reverse intervention on MOD35 leaves its endpoint unchanged.

Actually applying the bound in the private SWAP5 rate bundle preserves the complete native endpoints, accepted fluxes and pressure traces on days 300 and 301. Days 104, 410 and 438 fail temporal acceptance at model times 103.544, 409.344 and 437.086. Removing only the 1e-7 cm excess threshold also fails. The final attempts show temporal rejections with zero solver or mass rejections. All retained states match their own pre-retry snapshots. No failed day exports a completed endpoint. O0 and O2 identify the same stopping times. On day 410 the retained states differ across optimization levels, with maximum pressure differences below 2.3e-11 cm over the accepted prefix. Exact cross-compiler equality is not claimed for these rejected experiments.

Keep the reverse intervention out of production. The next decision is whether the physical specification requires the moving bound. If so, test how the accepted groundwater level and the within-step saturated volume should be coupled at the first rejection, with independent balance and refinement checks. Neither lowering accuracy nor shifting the original comparison baseline is justified.

See [reproduction and measurement definitions](REPLAY.md), [independent compiler correction](COMPILER.md), [hourly records](hourly.csv), [metrics](metrics.json), [intervention results](ceiling.json) and [reverse tests](bounds.json).
