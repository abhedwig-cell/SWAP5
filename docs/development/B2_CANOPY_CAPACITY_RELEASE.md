# Native initial canopy-capacity release

`mod_b2_canopy_capacity_release` is an additive experimental component, not a
regional or observational qualification. It addresses a structural event that
the interval interception allocator intentionally refuses: the accepted initial
water-equivalent canopy stock exceeds a newly prescribed capacity after a crop
or LAI update. The original interval allocator and PW31/E13 laws are unchanged.

## Owner contract

`trial_b2_canopy_capacity_release(parameters, base, new_capacity_mm, out)` is a
pure trial with respect to the supplied states: it commits nothing and changes
neither input. The output type is `b2_canopy_capacity_release_t`.

The explicitly chosen structural model sheds a homogeneous portion of the
existing bulk reservoir. It retains the current liquid/ice proportions and the
snow-origin proportion within ice, subject to representable inventory bounds.
It does not infer a phase preference for leaf abscission or validate that
assumption against observations. All released phases carry the **initial**
canopy temperature; no instantaneous heat or phase conversion is introduced.

Nonempty prior phase equilibrium is validated by an actual zero-heat PW31
trial. Its rounded candidate is not substituted for the original inventory or
temperature. For empty states PW31 still validates the declared properties;
the native E13 empty-volume certificate validates the actual temperature and
caloric domain without introducing fictitious material.

Outputs are:

| Field | Meaning/unit |
| --- | --- |
| `candidate` | Retained canopy phase state, original temperature |
| `liquid_mm`, `ice_mm` | Released liquid/ice water-equivalent mass, kg/m² = mm |
| `snow_ice_mm` | Released snow-origin tracer within `ice_mm` |
| `temperature_c` | Actual initial donor temperature, °C |
| `enthalpy_out_j_m2` | Signed native material enthalpy exported, J/m² |
| `caloric`, `ledger` | Native E13 event request and certificate |
| `produced`, `released`, `status`, `native_status` | Trial/certificate status |

E13 computes the enthalpy; no local caloric formula is copied. Cold-ice export
has negative material enthalpy under the native 0°C reference. A zero capacity
releases every existing phase. An unchanged or larger represented capacity
returns the original stock words and zero release. Small positive stocks are
not canonicalized to zero. At a reduced mixed capacity the minor represented
phase is preserved first; any last-bit correction to enforce the exact capacity
upper bound changes the explicitly recorded release, not total material.

## Joint runtime obligations

The caller must receive the released streams into a local ground trial at the
same initial instant, using their actual phase, snow identity and temperature.
Snow-origin ice is a snow stream; the remaining ice is generic condensed ice.
The structural transfer is internal and must not be added to exterior rainfall
or snowfall. Ground event runoff, if present, is recorded once at its actual
native donor enthalpy. The later interval's canopy overflow has its own donor
temperature and cannot be blindly merged with this initial event stream.

Keep the original canopy and ground bases for the independent whole-interval
stock balance. Preserve both event certificates and subsequent interval
certificates. Accept the event and interval together or retain the original
accepted states unchanged. A new physical-route identity must distinguish this
structural model from the historical over-capacity refusal control.

## Bounded executable verification

Run the real native dependency closure with:

```text
python -B tests/b2-native/canopy_capacity_run.py REGISTERED_O0_OUTPUT --opt O0
python -B tests/b2-native/canopy_capacity_run.py REGISTERED_O2_OUTPUT --opt O2
```

Both checked builds pass warm/cold/mixed release, zero capacity, no release,
empty stock, repeated/failed trials, phase/tracer refusal, nonfinite input,
subnormal inventories including 2^-1074 and same-time native ground receipt.
The Helsinki stock magnitude 0.45043435249771158 mm is included with a
controlled warm temperature; this isolated fixture is not a replay of the
September trajectory. Joint donor/receiver enthalpy cancellation is checked
independently of component residuals, including explicit runoff. In the retained
focused run its maximum is 4.39283e-15 J/m² and mass closure is 4.44089e-16 mm.
Actual seasonal integration and trajectory continuation remain separate proofs.
