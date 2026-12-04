"""Bounded original explicit mean7 input decoding; not yet dispatched.

This module describes immutable parameters. It does not evaluate conductivity,
replace the original bilinear implementation, or authorize a physical run.
"""
from dataclasses import dataclass
import hashlib
import math
import struct

POLICY = 'original-explicit-mean7-little-endian-record32-input60-v1'
MAX_BYTES = 64 * 1024 * 1024
MAX_NODES = 1000
MAX_HEADS = 256


@dataclass(frozen=True)
class Table:
    profile: int
    layers: int
    nodes: int
    numh: int
    log81: int
    layer: tuple
    dz: tuple
    heads: tuple
    values: tuple
    sha256: str
    bytes: int

    def value(self, boundary_slice, top_index, bottom_index):
        """Return a stored parameter, not an interpolated physical result.

        Indices are zero based. The original file loops boundary, top, bottom;
        the bottom index changes fastest, unlike a raw Fortran array dump.
        """
        if not (0 <= boundary_slice <= self.nodes
                and 0 <= top_index < self.numh
                and 0 <= bottom_index < self.numh):
            raise ValueError('Outside original mean7 matrix parameter domain')
        return self.values[(boundary_slice * self.numh + top_index) * self.numh + bottom_index]


def records(raw):
    """Decode only the selected little-endian 32-bit sequential record ABI."""
    if not isinstance(raw, bytes) or not raw or len(raw) > MAX_BYTES:
        raise ValueError('Outside bounded mean7 input byte domain')
    result = []
    offset = 0
    while offset < len(raw):
        if len(result) == 5 or offset + 8 > len(raw):
            raise ValueError('Extra or truncated original mean7 record')
        length = struct.unpack_from('<i', raw, offset)[0]
        end = offset + 4 + length
        if length <= 0 or end + 4 > len(raw):
            raise ValueError('Invalid original mean7 record length')
        if struct.unpack_from('<i', raw, end)[0] != length:
            raise ValueError('Mismatched original mean7 record markers')
        result.append(raw[offset + 4:end])
        offset = end + 4
    if len(result) != 5:
        raise ValueError('Original mean7 input requires exactly five records')
    return tuple(result)


def decode(raw, *, expected_layer, expected_dz):
    """Validate immutable table parameters against the actual selected grid.

    The original reader's dz tolerance remains 1e-6 cm. Full input identity is
    separately bound by the exact file SHA256; this tolerance is not identity.
    The first bounded domain uses an increasing ordinary head axis or the
    decreasing 81-point specialized axis, with explicit nonnegative table data.
    """
    layer = tuple(expected_layer)
    dz = tuple(expected_dz)
    if (not layer or len(layer) != len(dz) or len(layer) > MAX_NODES
            or any(type(v) is not int or v < 1 for v in layer)
            or any(not math.isfinite(v) or v <= 0 for v in dz)):
        raise ValueError('Invalid selected mean7 grid context')
    parts = records(raw)
    if len(parts[0]) != 20:
        raise ValueError('Original mean7 header must contain five integers')
    profile, layers, nodes, numh, log81 = struct.unpack('<5i', parts[0])
    if profile != 1 or nodes != len(layer) or layers != layer[-1]:
        raise ValueError('Foreign original mean7 profile/node/layer header')
    if not 2 <= numh <= MAX_HEADS or log81 not in (0, 1):
        raise ValueError('Outside qualified mean7 lookup dimensions/index policy')
    if log81 == 1 and numh != 81:
        raise ValueError('Specialized mean7 first domain requires 81 heads')
    sizes = (4 * nodes, 8 * nodes, 8 * numh, 8 * (nodes + 1) * numh * numh)
    if tuple(map(len, parts[1:])) != sizes:
        raise ValueError('Foreign original mean7 record shape')
    actual_layer = struct.unpack('<' + str(nodes) + 'i', parts[1])
    actual_dz = struct.unpack('<' + str(nodes) + 'd', parts[2])
    heads = struct.unpack('<' + str(numh) + 'd', parts[3])
    values = struct.unpack('<' + str((nodes + 1) * numh * numh) + 'd', parts[4])
    if actual_layer != layer:
        raise ValueError('Foreign original mean7 layer assignment')
    if any(not math.isfinite(x) or abs(x - y) > 1e-6
           for x, y in zip(actual_dz, dz)):
        raise ValueError('Foreign original mean7 compartment thickness')
    if any(not math.isfinite(v) for v in heads):
        raise ValueError('Nonfinite original mean7 head axis')
    ordered = all(x < y for x, y in zip(heads, heads[1:])) if log81 == 0 else all(x > y for x, y in zip(heads, heads[1:]))
    if not ordered:
        raise ValueError('Outside bounded original mean7 head-axis ordering')
    if any(not math.isfinite(v) or v < 0 for v in values):
        raise ValueError('Nonfinite/negative original mean7 conductivity parameter')
    return Table(profile, layers, nodes, numh, log81, actual_layer, actual_dz,
                 heads, values, hashlib.sha256(raw).hexdigest(), len(raw))
