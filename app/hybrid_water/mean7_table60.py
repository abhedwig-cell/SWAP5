"""Bounded original explicit mean7 input decoding; not yet dispatched.

This module describes immutable parameters. It does not evaluate conductivity,
replace the original bilinear implementation, or authorize a physical run.
"""
from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
import re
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


def grid(text):
    """Describe the unchanged original unregridded per-compartment geometry."""
    pattern = (r'(?mi)^[ \t]*ISUBLAY[ \t]+ISOILLAY[ \t]+HSUBLAY[ \t]+NCOMP'
               r'[^\n]*\n((?:[ \t]*\d+[^\n]*\n)+)')
    matches = re.findall(pattern, text)
    if len(matches) != 1:
        raise ValueError('Missing/ambiguous original mean7 grid')
    layers, thickness = [], []
    last_layer = 0
    for ordinal, line in enumerate(matches[0].splitlines(), 1):
        fields = line.split('!', 1)[0].split()
        if (len(fields) != 4 or any(re.fullmatch(r'\+?\d+', fields[i]) is None
                                    for i in (0, 1, 3))):
            raise ValueError('Invalid original mean7 grid row')
        sublayer, layer, count = (int(fields[i]) for i in (0, 1, 3))
        if (sublayer != ordinal or layer not in (last_layer, last_layer + 1)
                or ordinal == 1 and layer != 1 or not 1 <= layer <= 25
                or count < 1 or re.fullmatch(r'[+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[dDeE][+-]?\d+)?', fields[2]) is None):
            raise ValueError('Outside original mean7 grid sequence/domain')
        height = float(fields[2].replace('D', 'e').replace('d', 'e'))
        if (not math.isfinite(height) or not 0 < height <= 1e4
                or height / count > 1000 or len(layers) + count > MAX_NODES):
            raise ValueError('Outside original mean7 compartment domain')
        layers.extend([layer] * count)
        thickness.extend([height / count] * count)
        last_layer = layer
    return tuple(layers), tuple(thickness)


def describe(directory, selectors=None, original_output=True):
    """Bound the first parameter interface; this does not dispatch a project."""
    from experimental_project import switches
    directory = Path(directory)
    text = (directory / 'swap.swp').read_text(encoding='cp1252')
    selected = switches(text) if selectors is None else selectors
    if selected.get('SWKMEAN') != 7:
        return None
    if original_output is False:
        raise ValueError('Mean7 first domain requires explicit original output')
    domain = dict(SWMACRO={0}, SWKIMPL={0}, SWTILL={0}, SWSOPHY={0},
                  SWSOLU={0}, SWHYST={0}, SWSNOW={0}, SWFROST={0},
                  SWHEA={0, 1}, SWCALT={1, 2}, SWCROP={0}, SWDRA={1},
                  SWBBCFILE={0}, SWBOTB={6}, SWMETDETAIL={0},
                  SWDISCRVERT={0}, SWBR={0}, SWIRFIX={0})
    from mean7_irrigation70 import selection as irrigation_selection
    if irrigation_selection(directory,selected,original_output) is not None:domain['SWIRFIX']={1}
    from mean7_crop63 import selection as crop_selection
    crop63=crop_selection(directory,selected,original_output)
    if crop63 is not None:domain['SWCROP']={1}
    from mean7_boundary64 import selection as boundary64_selection
    from mean7_thermal_boundary65 import selection as thermal65_selection
    thermal65=thermal65_selection(directory,selected,original_output)
    boundary64=thermal65 if thermal65 is not None else boundary64_selection(directory,selected,original_output)
    if boundary64 is not None:domain.update(SWBOTB={boundary64['bottom']},SWDRA={boundary64['drainage']})
    if thermal65 is not None and thermal65['policy'] in ('original-explicit-mean7-snow-groundwater-composition67-v1','original-explicit-mean7-snow-crop-groundwater-composition68-v1','original-explicit-mean7-snow-crop-lower-boundary-composition69-v1'):domain['SWSNOW']={1}
    for key, values in domain.items():
        default = 0 if key in ('SWTILL', 'SWBR') else None
        if selected.get(key, default) not in values:
            raise ValueError('Outside first explicit mean7 composition: ' + key)
    layers, dz = grid(text)
    filename = 'Kavg_Szymkiewicz_0001_' + str(len(layers)).zfill(4) + '.unf'
    matches = [p for p in directory.iterdir() if p.name.casefold() == filename.casefold()]
    if (len(matches) != 1 or matches[0].name != filename
            or matches[0].is_symlink() or not matches[0].is_file()):
        raise ValueError('Missing/ambiguous portable original mean7 filename')
    raw = matches[0].read_bytes()
    table = decode(raw, expected_layer=layers, expected_dz=dz)
    return dict(policy=POLICY, filename=filename, table=table, layer=layers, dz=dz,
                native_magic='S5WMT060', input_tag='S5KAV060',
                parameter_owner='original-static-MOD_Kavg_Szym',
                dynamic_state_owner='existing-water-owner',
                immutable_table_sha256=table.sha256, experimental_dispatch_requires_native_binding=True)
