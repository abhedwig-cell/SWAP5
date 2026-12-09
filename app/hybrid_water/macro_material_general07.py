"""Explicit normalized material input for the opt-in50702normalization seam.

No meteorology, solver, default coefficients or implicit field qualification.
Field meanings/order are the existing source-bound50701contract. All values and
provenance must be supplied; identity binds the complete normalized document.
"""
import copy
import hashlib
import json
import math
import struct
import zlib
from macro_inventory_general07 import material_from_source_packet

SCHEMA = 'macro-v5-normalized-material/1'
VALUE_NAMES = ('origin_t1900', 'initial_groundwater_cm', 'initial_step_day',
               'surface_crack_area_depth_cm', 'wall_shape_factor',
               'critical_under_saturated_volume_cm', 'rapid_resistance_reference_day',
               'rapid_area_exponent', 'rapid_drain_level_cm', 'bare_soil_factor',
               'pond_evaporation_factor', 'boesten_coefficient',
               'start_year', 'start_month', 'start_day', 'static_macropore_bottom_cm')
SOIL_NAMES = ('theta_residual', 'theta_saturated', 'alpha_per_cm', 'n', 'l',
              'ksat_fit_cm_day', 'ksat_measured_cm_day', 'entry_head_cm', 'bulk_density')
SHRINK_NAMES = ('soil_kind', 'input_kind', 'theta_crack', 'geometry_factor',
                'alpha', 'transition', 'c', 'd', 'e')


def document_from_packet(body, source_reference):
    material = material_from_source_packet(body)
    _, n, nl, nd, _, _ = struct.unpack_from('<6q', body)
    at = 48
    def take(count, kind='d'):
        nonlocal at
        values = list(struct.unpack_from('<'+str(count)+kind, body, at)); at += 8*count
        return values
    def rows(count, width):
        values = take(count*width)
        return [values[i*width:(i+1)*width] for i in range(count)]
    document = dict(schema=SCHEMA, physical_operator='hydraulic-potential-wall-v5',
                    provenance=dict(role='source-transfer', reference=source_reference,
                                    source_sha256=material.source_sha256),
                    dimensions=dict(nodes=n, layers=nl, domains=nd))
    document['values'] = dict(zip(VALUE_NAMES, take(16)))
    document['layer'] = take(n, 'q'); document['dz_cm'] = take(n)
    document['soil_layers'] = [dict(zip(SOIL_NAMES, row)) for row in rows(nl, 9)]
    document['shrinkage_layers'] = [dict(zip(SHRINK_NAMES, row)) for row in rows(nl, 9)]
    document['v5_sorptivity'] = dict(maximum_cm_per_sqrt_day=take(nl), alpha=take(nl), parallel=take(nl))
    document['static_macropore_cm'] = take(n)
    document['domain_fractions'] = rows(n, nd)
    document['diameter_cm'] = take(n); document['potential_bottom_nodes'] = take(nd, 'q')
    assert at == len(body)-4
    return document


def prepare_material(document):
    d = copy.deepcopy(document)
    expected = {'schema', 'physical_operator', 'provenance', 'dimensions', 'values',
                'layer', 'dz_cm', 'soil_layers', 'shrinkage_layers', 'v5_sorptivity',
                'static_macropore_cm', 'domain_fractions', 'diameter_cm', 'potential_bottom_nodes'}
    if set(d) != expected or d['schema'] != SCHEMA or d['physical_operator'] != 'hydraulic-potential-wall-v5':
        raise ValueError('Explicit normalized v5 material schema required')
    p = d['provenance']
    if (set(p) != {'role', 'reference', 'source_sha256'}
            or p['role'] not in ('source-transfer', 'manufactured-verification')
            or not isinstance(p['reference'], str) or not p['reference'].strip()
            or not isinstance(p['source_sha256'], str) or len(p['source_sha256']) != 64
            or any(c not in '0123456789abcdefABCDEF' for c in p['source_sha256'])):
        raise ValueError('Complete explicit provenance required; no assumed field source')
    if set(d['dimensions']) != {'nodes', 'layers', 'domains'}:
        raise ValueError('Explicit dimensions required')
    n, nl, nd = (d['dimensions'][k] for k in ('nodes', 'layers', 'domains'))
    if any(type(x) is not int or not 1 <= x <= 20000 for x in (n, nl, nd)) or n*nd > 20000:
        raise ValueError('Material dimensions exceed existing codec bounds')
    if set(d['values']) != set(VALUE_NAMES):
        raise ValueError('All original material values must be explicit')
    def vector(name, count):
        value = d[name]
        if not isinstance(value, list) or len(value) != count:
            raise ValueError('Material array size: '+name)
        return value
    layer = vector('layer', n); dz = vector('dz_cm', n)
    static = vector('static_macropore_cm', n); diameter = vector('diameter_cm', n)
    potential = vector('potential_bottom_nodes', nd)
    if any(type(x) is not int or not 1 <= x <= nl for x in layer):
        raise ValueError('Invalid original soil-layer reference')
    if any(type(x) is not int or not 1 <= x <= n for x in potential):
        raise ValueError('Invalid original domain bottom reference')
    def flatten_rows(name, names):
        rows = vector(name, nl); result = []
        for row in rows:
            if not isinstance(row, dict) or set(row) != set(names):
                raise ValueError('Explicit layer parameter names required: '+name)
            result.extend(row[k] for k in names)
        return result
    soil = flatten_rows('soil_layers', SOIL_NAMES)
    shrink = flatten_rows('shrinkage_layers', SHRINK_NAMES)
    sorp = d['v5_sorptivity']; coefficients = []
    if set(sorp) != {'maximum_cm_per_sqrt_day', 'alpha', 'parallel'}:
        raise ValueError('Explicit initialized v5 coefficients required')
    for key in ('maximum_cm_per_sqrt_day', 'alpha', 'parallel'):
        if not isinstance(sorp[key], list) or len(sorp[key]) != nl:
            raise ValueError('Explicit per-layer v5 coefficients required')
        coefficients.extend(sorp[key])
    fractions = vector('domain_fractions', n)
    if any(not isinstance(row, list) or len(row) != nd for row in fractions):
        raise ValueError('Explicit node/domain fractions required')
    values = [d['values'][k] for k in VALUE_NAMES]
    real_groups = [values, dz, soil, shrink, coefficients, static, *fractions, diameter]
    if any(type(x) not in (int, float) or not math.isfinite(x) for group in real_groups for x in group):
        raise ValueError('Finite numeric material values required')
    if any(width <= 0 or not 0 <= vol <= width or dia <= 0 for width, vol, dia in zip(dz, static, diameter)):
        raise ValueError('Invalid normalized geometry')
    if any(any(x < 0 for x in row) or abs(math.fsum(row)-1) > 1e-12 for row in fractions):
        raise ValueError('Domain fractions must partition each cell')
    if any(any(row[j] > 0 and i+1 > potential[j] for j in range(nd)) for i, row in enumerate(fractions)):
        raise ValueError('Domain fractions exceed declared bottom nodes')
    canonical = json.dumps(d, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    identity = int(hashlib.sha256(canonical).hexdigest()[:16], 16) & (2**63-1)
    if identity == 0:
        raise ValueError('Invalid zero material identity')
    pack = lambda values: struct.pack('<'+str(len(values))+'d', *values)
    packet = struct.pack('<6q', 50702, n, nl, nd, identity, 5)+pack(values)
    packet += struct.pack('<'+str(n)+'q', *layer)+pack(dz)+pack(soil)+pack(shrink)+pack(coefficients)
    packet += pack(static)+pack([x for row in fractions for x in row])+pack(diameter)
    packet += struct.pack('<'+str(nd)+'q', *potential)
    packet += struct.pack('<I', zlib.crc32(packet))
    if len(packet) > 1048576:
        raise ValueError('Packet exceeds the existing material integrity bound')
    material_from_source_packet(packet)
    return packet, dict(schema=SCHEMA, material_id=identity, document_sha256=hashlib.sha256(canonical).hexdigest(),
                        packet_sha256=hashlib.sha256(packet).hexdigest(), dimensions=d['dimensions'],
                        provenance=p, public_project_ready=False, field_qualified=False)


def verify_prepared_material(packet, document, receipt):
    """Verify source-to-packet identity before handing bytes to Fortran.

    CRC is only transport integrity. Even a CRC-correct packet and a rewritten
    claimed digest cannot replace the exact explicit source document.
    """
    expected, identity = prepare_material(document)
    if receipt != identity or packet != expected:
        raise ValueError('Material packet/receipt differs from its explicit source document')
    return material_from_source_packet(packet)
