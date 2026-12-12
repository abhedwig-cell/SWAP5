"""Pure warm original hydraulic/thermal boundary; no pressure or ice inference.

Native I/O and its original writer/source verification belong to the caller.
This boundary preserves the supplied actual H, including positive pressure.
It cannot produce an active-freezing receipt or replace H by a zero reference.
"""
from dataclasses import dataclass
import math
import re


class BoundaryRefused64(ValueError):
    """No admissible boundary receipt was produced."""


@dataclass(frozen=True)
class BoundaryProvenance64:
    scientific_source: str
    original_end_sha256: str
    thermal_native_sha256: str
    context: str
    original_record: str


@dataclass(frozen=True)
class WarmHydraulicThermalReceipt64:
    provenance: BoundaryProvenance64
    time: float
    pressure_head_cm: tuple[float, ...]
    pressure_head_m: tuple[float, ...]
    theta: tuple[float, ...]
    temperature_C: tuple[float, ...]
    dz_cm: tuple[float, ...]
    theta_sat: tuple[float, ...]
    liquid_mass_kg_m2: tuple[float, ...]
    positive_pressure_nodes: tuple[int, ...]
    model_reference_psi_m: None = None
    active_freezing_qualified: bool = False
    whole_SWAP_energy_qualified: bool = False


def bind_warm_boundary64(*, pressure_head_cm, pressure_known, theta,
                         original_temperature_C, thermal_temperature_C,
                         dz_cm, theta_sat, time, thermal_time,
                         provenance, expected_context, freezing_active=False):
    """Validate complete input before publishing one immutable warm receipt.

    Water is the accepted thermal native liquid inventory. Original result.end
    and thermal native temperatures/time/context must describe the same boundary.
    No retention inverse or hydraulic pressure/phase model is evaluated here.
    """
    def refuse(reason):
        raise BoundaryRefused64(reason)

    if type(freezing_active) is not bool or freezing_active:
        refuse('ACTIVE_FREEZING_REQUIRES_A_SEPARATE_PRESSURE_PHASE_CONTRACT')
    if not isinstance(provenance, BoundaryProvenance64):
        refuse('UNKNOWN_PROVENANCE')
    for value, size in ((provenance.scientific_source, 40),
                        (provenance.original_end_sha256, 64),
                        (provenance.thermal_native_sha256, 64),
                        (provenance.context, 64), (expected_context, 64)):
        if not isinstance(value, str) or re.fullmatch('[0-9a-f]{'+str(size)+'}', value) is None:
            refuse('INVALID_SOURCE_OR_NATIVE_IDENTITY')
    if provenance.context != expected_context:
        refuse('FOREIGN_NATIVE_CONTEXT')
    if not isinstance(provenance.original_record, str) or not provenance.original_record.strip():
        refuse('MISSING_ORIGINAL_RECORD_LOCATOR')
    try:
        clock, paired_clock = float(time), float(thermal_time)
        vectors = [tuple(float(v) for v in values) for values in
                   (pressure_head_cm, theta, original_temperature_C,
                    thermal_temperature_C, dz_cm, theta_sat)]
        known = tuple(pressure_known)
    except (TypeError, ValueError, OverflowError):
        refuse('INVALID_INPUT_VALUES')
    if not math.isfinite(clock) or not math.isfinite(paired_clock) or clock < 0 or clock != paired_clock:
        refuse('FOREIGN_OR_NONFINITE_NATIVE_TIME')
    head, water, original_t, thermal_t, depth, porosity = vectors
    n = len(head)
    if not 1 <= n <= 256 or any(len(v) != n for v in vectors) or len(known) != n:
        refuse('INCOMPLETE_WHOLE_VECTOR_SHAPE')
    if any(type(v) is not bool or not v for v in known):
        refuse('UNKNOWN_ACTIVE_ORIGINAL_PRESSURE')
    if any(not math.isfinite(v) for values in vectors for v in values):
        refuse('NONFINITE_BOUNDARY')
    if original_t != thermal_t:
        refuse('ORIGINAL_AND_THERMAL_NATIVE_TEMPERATURES_DISAGREE')
    if any(t < 0 for t in original_t):
        refuse('SOIL_ICE_INVENTORY_NOT_OWNED_BY_WARM_BOUNDARY')
    if any(d <= 0 or p <= 0 or p > 1 or w < 0 or w > p
           for d, p, w in zip(depth, porosity, water)):
        refuse('INVALID_GEOMETRY_OR_LIQUID_INVENTORY')
    mass = tuple(10.0*d*w for d, w in zip(depth, water))
    if any(not math.isfinite(v) for v in mass):
        refuse('NONFINITE_LIQUID_MASS')
    return WarmHydraulicThermalReceipt64(
        provenance, clock, head, tuple(h/100.0 for h in head), water,
        original_t, depth, porosity, mass,
        tuple(i+1 for i, h in enumerate(head) if h > 0))
