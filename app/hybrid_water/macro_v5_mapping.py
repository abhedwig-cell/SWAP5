"""One byte-identified original-input to typed v5 mapping, not a simulator/CLI.

No reference/oracle packet is read. The separate explicit water projection and
v5 coefficient declaration are mandatory; the generic macro1 gate is unchanged.
"""
from dataclasses import dataclass
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import zlib

ENVELOPE = Path(__file__).with_name('macro_v5_envelope07.json')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def number(word):
    """Bounded TTUTIL RDDECD decimal-place interpretation, not a new physics law."""
    if not re.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eEdD][+-]?\d{1,2})?', word):
        raise ValueError('Invalid original numeric word')
    parts = re.split('[eEdD]', word)
    mantissa = parts[0].lstrip('+-')
    dot = mantissa.find('.')
    if dot < 0:
        dot = len(mantissa)
    value = 0.0
    for i, digit in enumerate(mantissa):
        if digit == '.':
            continue
        distance = dot - i
        value += float('1e' + str(distance - 1 if distance > 0 else distance)) * int(digit)
    if word.startswith('-'):
        value = -value
    if len(parts) == 2:
        value *= 10.0 ** int(parts[1])
    if not math.isfinite(value):
        raise ValueError('Nonfinite original value')
    return value


def scalar(text, name):
    values = re.findall(r'(?mi)^\s*' + name + r'\s*=\s*([^\s!]+)\s*(?:!.*)?$', text)
    if len(values) != 1:
        raise ValueError('Missing/ambiguous scalar: ' + name)
    return number(values[0])


def table(text, names):
    lines = text.splitlines()
    starts = [i for i, s in enumerate(lines) if s.strip().upper().split() == names.split()]
    if len(starts) != 1:
        raise ValueError('Missing/ambiguous table: ' + names)
    rows = []
    for line in lines[starts[0] + 1:]:
        line = line.split('!', 1)[0].strip()
        if line.startswith('*'):
            break
        if line:
            values = [number(x) for x in line.split()]
            if len(values) != len(names.split()):
                raise ValueError('Wrong table width')
            rows.append(values)
    if not rows:
        raise ValueError('Empty table')
    return rows


def crop_table(text, name):
    match = re.search(r'(?mi)^\s*' + name + r'\s*=([^*]+)', text)
    if not match:
        raise ValueError('Missing crop table')
    return [number(x) for line in match[1].splitlines() for x in line.split('!', 1)[0].split()]


def date_pairs(text):
    rows=re.findall(r'(?m)^\s*(\d{4}-\d{2}-\d{2})\s+([-+0-9.eEdD]+)\s*(?:!.*)?$',text)
    if not rows:
        raise ValueError('Missing source boundary history')
    return [float((date.fromisoformat(d)-date(1899,12,31)).days) for d,_ in rows], [number(v) for _,v in rows]


@dataclass(frozen=True)
class SourceBoundV5Input:
    material_id: int
    inventory: tuple
    material_packet: bytes
    crop_packet: bytes
    receipt: dict
    source_bytes: tuple

    def materialize_sources(self, destination):
        """Publish the already validated immutable snapshot to a new private directory."""
        destination=Path(destination);destination.mkdir(parents=True,exist_ok=False)
        for name,body in self.source_bytes:
            path=destination/name;path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as stream:
                stream.write(body)


def prepare_source_bound_v5(directory, declaration):
    """Pure preflight/translation. Publish nothing on refusal; no native execution."""
    directory = Path(directory).resolve()
    envelope = json.loads(ENVELOPE.read_text(encoding='utf-8'))
    if declaration != dict(physical_operator=envelope['physical_operator'],
                           active_v5_sorptivity=envelope['active_v5_sorptivity'],
                           projection=envelope['projection']):
        raise ValueError('Explicit v5 identity/parameter meaning/projection required')
    files = list(directory.rglob('*'))
    if not files or any(p.is_symlink() or p.is_junction() for p in [directory, *files]):
        raise ValueError('Only regular source inputs allowed')
    source_bytes = {p.relative_to(directory).as_posix(): p.read_bytes() for p in files if p.is_file()}
    actual = {name:sha(body) for name,body in source_bytes.items()}
    expected = dict(envelope['original_inputs'], **{'swap.swp': envelope['projected_swp_sha256']})
    if actual != expected:
        raise ValueError('Input outside exact source-bound water envelope')
    swp = source_bytes['swap.swp'].decode('cp1252')
    selected = dict(SWMACRO=1, SWHEA=0, SWSOLU=0, SWSNOW=0, SWFROST=0, SWKIMPL=0,
                    SWMBF=1, SWABS=1, SWSEP=1, SWDARCY=1, SWSOPHY=0, SWINCO=2)
    if any(scalar(swp, k) != v for k, v in selected.items()):
        raise ValueError('Unsupported physical/state selector')
    grid = table(swp, 'ISUBLAY ISOILLAY HSUBLAY NCOMP')
    soil = table(swp, 'ORES OSAT ALFA NPAR LEXP KSATFIT KSATEXM H_ENPR BDENS')
    shrink = table(swp, 'SWSOILSHR SWSHRINP THETCRMP GEOMFAC SHRPARA SHRPARB SHRPARC SHRPARD SHRPARE')
    dz, layers = [], []
    for _, layer, height, count in grid:
        if count != int(count) or count < 1:
            raise ValueError('Invalid original grid')
        dz.extend([height / count] * int(count)); layers.extend([int(layer)] * int(count))
    n, nl, nd = len(dz), len(soil), int(scalar(swp, 'NUMSBDM')) + 1
    if (n, nl, nd) != (112, 8, 5) or any(row[:2] != [1, 2] for row in shrink):
        raise ValueError('Outside bounded topology/Kim input2')
    # Exact aligned MacroGeom branch. New raw geometries need their own envelope.
    ah, ic, st = [scalar(swp, k) for k in ('Z_AH', 'Z_IC', 'Z_ST')]
    top, static, fraction, diameter = 0.0, [], [], []
    surface = scalar(swp, 'VLMPSTSS'); pp = scalar(swp, 'PPICSS')
    if [scalar(swp, k) for k in ('Z_TP','RZAH','POWM','SPOINT','SWPOWM')] != [0,0,1,1,0]:
        raise ValueError('Unmapped geometry branch')
    if scalar(swp,'Z_MB50') != (ic + st) / 2:
        raise ValueError('Unmapped nonlinear main-bypass decline')
    for width in dz:
        bottom = top - width; mid = (top + bottom) / 2
        if any(bottom < level < top for level in (ah, ic, st)):
            raise ValueError('Unmapped split geometry cell')
        if mid > ic:
            alpha = width
        elif mid > st:
            xt = max(0.0,ic-top)/(ic-st); xb = (ic-bottom)/(ic-st)
            alpha = (ic-st)/2 * ((1-xt)**2-(1-xb)**2)
        else:
            alpha = 0.0
        if mid > ah:
            beta = width
        elif mid > ic:
            xt = max(0.0, ah-top)/(ah-ic); xb = (ah-bottom)/(ah-ic)
            beta = width + (ah-ic)/2 * (xt**2-xb**2)
        else:
            beta = 0.0
        mb, catch = alpha*(1-pp), beta*pp
        pic = catch/(mb+catch) if catch > 0 else 0.0
        volume = surface*(mb+catch)
        static.append(volume)
        row = [1.0] + [0.0]*(nd-1)
        if pic > .001:
            row[0] = 1-pic; unit = pp/(nd-1); count = min(nd-1, int(catch/(unit*width)))
            for d in range(1, count+1):
                row[d] = pic*unit*width/catch
            remainder = pic*(1-count*unit*width/catch)
            if count+1 < nd:
                row[count+1] = remainder
            elif abs(remainder) > 1e-14:
                raise ValueError('Extra domain required')
        fraction.extend(row)
        diameter.append(scalar(swp,'DIPOMI')+(scalar(swp,'DIPOMA')-scalar(swp,'DIPOMI'))*(1-volume/width/surface))
        top = bottom
    potential = [n] + [sum(fraction[i*nd+d] > 0 for i in range(n)) for d in range(1,nd)]
    if any(a == b for a,b in zip(potential[1:],potential[2:])):
        raise ValueError('Unmapped lumped domains')
    identity = sha(json.dumps(dict(inputs=actual,declaration=declaration),sort_keys=True).encode())
    material_id = int(identity[:16],16) & ((1<<63)-1)
    start = date.fromisoformat(re.search(r'(?mi)^\s*TSTART\s*=\s*(\d{4}-\d{2}-\d{2})', swp)[1])
    origin = (start-date(1899,12,31)).days
    drain = source_bytes['swap.dra'].decode('cp1252')
    values = [origin, scalar(swp,'GWLI'), scalar(swp,'DTMAX'), scalar(swp,'ZNCRAR'),
              scalar(swp,'SHAPEFACMP'),scalar(swp,'CRITUNDSATVOL'),scalar(swp,'RAPDRARESREF'),
              scalar(swp,'RAPDRAREAEXP'),scalar(drain,'ZBOTDR1'),scalar(swp,'CFBS'),
              scalar(swp,'CFEVAPPOND'),scalar(swp,'COFREDBO'),start.year,start.month,start.day,st]
    def pack_f(x): return struct.pack('<' + str(len(x)) + 'd', *x)
    packet = struct.pack('<6q',50701,n,nl,nd,material_id,5) + pack_f(values)
    packet += struct.pack('<'+str(n)+'q',*layers)+pack_f(dz)
    packet += pack_f([x for row in soil for x in row])+pack_f([x for row in shrink for x in row])
    coeff = declaration['active_v5_sorptivity']
    for key in ('maximum_cm_per_sqrt_day','alpha','parallel'):
        packet += pack_f(coeff[key])
    packet += pack_f(static)+pack_f(fraction)+pack_f(diameter)+struct.pack('<'+str(nd)+'q',*potential)
    crop = source_bytes['wintcer1.crp'].decode('cp1252')
    tables = [crop_table(crop, k) for k in ('CFTB','LAITB','RDTB','RDCTB')]
    crop_values = [scalar(swp,'RDS'),scalar(crop,'KDIR'),scalar(crop,'KDIF'),scalar(crop,'SICCAPLAI'),scalar(crop,'SICACT')]
    crop_values += [scalar(crop,k) for k in ('HLIM3H','HLIM3L','HLIM4','ADCRH','ADCRL')]
    bbc=source_bytes['swap.bbc'].decode('cp1252')
    if [scalar(bbc,k) for k in ('SWBOTB','SWBOTB3RESVERT','SWBOTB3IMPL','SW3')] != [3,0,1,2]:
        raise ValueError('Unmapped boundary control')
    boundary_times,boundary_heads=date_pairs(bbc);drain_times,drain_heads=date_pairs(drain)
    crop_values += [scalar(bbc,'RIMLAY'),scalar(bbc,'HDRAIN'),scalar(drain,'DRARES1'),scalar(drain,'INFRES1'),
                    100*scalar(drain,'L1'),scalar(drain,'ZBOTDR1')]
    crop_packet = struct.pack('<8q',int(scalar(crop,'LCC')),*[len(x)//2 for x in tables],len(boundary_times),len(drain_times),material_id) + pack_f(crop_values)
    crop_packet += b''.join(pack_f(x) for x in tables)
    crop_packet += pack_f(boundary_times)+pack_f(boundary_heads)+pack_f(drain_times)+pack_f(drain_heads)
    packet += struct.pack('<I',zlib.crc32(packet));crop_packet += struct.pack('<I',zlib.crc32(crop_packet))
    return SourceBoundV5Input(material_id,tuple(sorted(actual.items())),packet,crop_packet,
        dict(scope=envelope['scope'],source_commit=envelope['source_commit'],input_identity=identity,
             projection=envelope['projection'],active_v5_sorptivity=coeff,material_id=material_id,
             physical_operator=envelope['physical_operator'],packet_sha256=sha(packet),
             crop_packet_sha256=sha(crop_packet),source_inventory=actual,origin_t1900=origin,
             first_mapping_window_days=values[2],dynamic_steps_executed=0,public_command_ready=False),
        tuple(sorted(source_bytes.items())))
