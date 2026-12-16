"""Optional original E112 native-pair ownership and durable publication.

No heat or water equations live here. The original worker owns opaque native
sections; this adapter validates the declared E112 envelope/projection, freezes
both bodies, and distinguishes kernel acceptance from durable publication.
One runtime caller owns this object. It is not a concurrent or crash journal.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import struct
import zipfile

SCHEMA = 'swap5-hybrid-water-checkpoint-3'
OWNER = 'original-E112-native-publication122-v1'
FILES = ('result.end', 'macro.bin')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def _records(body):
    """Original GNU little-endian sequential records, including opaque suffix."""
    offset = 0
    rows = []
    while offset < len(body):
        if len(body) - offset < 8:
            raise ValueError('Truncated original native record')
        n = struct.unpack_from('<i', body, offset)[0]
        if n < 0 or n > len(body) - offset - 8:
            raise ValueError('Invalid original native record length')
        if struct.unpack_from('<i', body, offset + 4 + n)[0] != n:
            raise ValueError('Unequal original native record markers')
        rows.append(body[offset + 4:offset + 4 + n])
        offset += n + 8
    return rows


def _unpack(fmt, body):
    if len(body) != struct.calcsize(fmt):
        raise ValueError('Incorrect original native field size')
    return struct.unpack(fmt, body)


@dataclass(frozen=True)
class NativePair122:
    column: int
    day: int
    parent_revision: int
    clock: float
    stocks: tuple
    pressure: tuple
    solute: float
    result_end: bytes
    macro: bytes
    binding_json: bytes

    @property
    def identity(self):
        return sha256(canonical(dict(owner=OWNER, column=self.column, day=self.day,
            parent_revision=self.parent_revision, clock=self.clock,
            files=self.file_hashes, binding_sha256=sha256(self.binding_json).hexdigest()))).hexdigest()

    @property
    def file_hashes(self):
        return {name: sha256(body).hexdigest() for name, body in zip(FILES, self.bodies)}

    @property
    def bodies(self):
        return self.result_end, self.macro


def prepare_native122(directory, *, column, day, parent_revision, clock,
                      stocks, pressure, solute, binding):
    """Read both complete worker files exactly once, before water submission.

    Domain: the declared E112 warm CDE profile, GNU x86-64 ABI, no snow,
    hysteresis or special drainage. Opaque native sections stay complete; this
    function does not claim independent validation of their entire semantics.
    """
    if (type(column) is not int or column < 1 or type(day) is not int or day < 1
            or type(parent_revision) is not int or parent_revision < 0):
        raise ValueError('Invalid native transaction owner')
    stocks, pressure = tuple(stocks), tuple(pressure)
    if (len(stocks) != 6 or not pressure or
            not all(math.isfinite(v) for v in (clock, solute, *stocks, *pressure))):
        raise ValueError('Invalid native physical projection')
    if any(v < 0 for v in stocks) or stocks[2] != 0 or stocks[4:] != (0, 0):
        raise ValueError('Unsupported native stock profile')
    result_end, macro = ((Path(directory) / n).read_bytes() for n in FILES)
    rows = _records(result_end)
    # Literal original SoilWaterOutput order, through active CDE concentration.
    if len(rows) < 16:
        raise ValueError('Incomplete original native physical prefix')
    integer = lambda i: _unpack('<i', rows[i])[0]
    scalar = lambda i: _unpack('<d', rows[i])[0]
    if [integer(i) for i in [0, 1, 2, 5, 6, 8, 9, 11, 13]] != [1, 0, len(pressure), 0, 1, 0, 1, 1, 1]:
        raise ValueError('Unsupported original native physical layout')
    if _unpack('<' + 'd' * len(pressure), rows[3]) != pressure or scalar(4) != stocks[1]:
        raise ValueError('Native pressure/pond differs from water proposal')
    temperatures = _unpack('<' + 'd' * len(pressure), rows[10])
    concentrations = _unpack('<' + 'd' * len(pressure), rows[12])
    if not all(math.isfinite(v) for v in (*temperatures, *concentrations, scalar(7), scalar(14))):
        raise ValueError('Nonfinite original native physical prefix')
    if min(temperatures) < 0 or scalar(14) <= 0:
        raise ValueError('Native state outside warm E112 domain')
    if len(macro) < 56 or macro[:8] != b'S5FW2401':
        raise ValueError('Incorrect E112 auxiliary native schema')
    nodes, native_clock, old_step, canopy = struct.unpack_from('<iddd', macro, 8)
    accepted_temperature = struct.unpack_from('<d', macro, len(macro) - 8)[0]
    if (nodes != len(pressure) or native_clock != clock or canopy != stocks[3]
            or not all(math.isfinite(v) for v in (old_step, canopy, accepted_temperature))
            or old_step <= 0 or accepted_temperature < 0):
        raise ValueError('Auxiliary native envelope differs from owned proposal')
    return NativePair122(column, day, parent_revision, clock, stocks, pressure, solute,
                         result_end, macro, canonical(binding))


class PublicationBarrier122:
    """Accepted immutable native bytes survive publication failure in memory.

    Prepare/accept are runtime operations; the caller must use an actual owned
    kernel disposition. A failed/uncertain kernel exchange never calls accept.
    """
    def __init__(self):
        self.phase = 'IDLE'
        self.prepared = None
        self.accepted = None
        self.receipt_json = None
        self.last_durable = None
        self._replacement_may_exist = False

    def prepare(self, pair):
        if self.phase != 'IDLE' or not isinstance(pair, NativePair122):
            raise ValueError('A pending publication blocks another physical proposal')
        self.prepared = pair
        self._replacement_may_exist = False
        self.phase = 'PREPARED'

    def abort(self):
        if self.phase != 'PREPARED':
            raise ValueError('Only an unaccepted preparation can be aborted')
        self.prepared = None
        self.phase = 'IDLE'

    def accept(self, receipt):
        if self.phase != 'PREPARED':
            raise ValueError('No prepared native pair for actual acceptance')
        p = self.prepared
        if (receipt.get('committed') is not True or
                (receipt.get('column'), receipt.get('day'), receipt.get('revision')) !=
                (p.column, p.day, p.parent_revision + 1) or
                tuple(receipt.get('stock_end_cm', [])) != p.stocks or
                tuple(receipt.get('pressure_head_cm', [])) != p.pressure or
                receipt.get('solute_end_mg_cm2') != p.solute):
            raise ValueError('Kernel acceptance differs from prepared native owner/projection')
        owned = dict(receipt, native_publication122=dict(owner=OWNER, pair_sha256=p.identity,
            clock=p.clock, parent_revision=p.parent_revision, complete_native_bytes=sum(map(len, p.bodies))))
        # Serialize before changing the accepted association. No I/O follows until
        # the complete immutable pair+receipt are owned by this object.
        receipt_json = canonical(owned)
        self.accepted = p
        self.receipt_json = receipt_json
        self.prepared = None
        self.phase = 'PENDING_PUBLICATION'
        return json.loads(receipt_json)

    def publish(self, output, publisher):
        if self.phase != 'PENDING_PUBLICATION':
            raise ValueError('No accepted native publication to retry')
        p = self.accepted
        receipt = json.loads(self.receipt_json)
        target = Path(output) / f'accepted-column-{p.column}-day-{p.day}.zip'
        manifest = dict(schema=SCHEMA, binding=json.loads(p.binding_json), receipt=receipt, files=p.file_hashes)
        def verify_target():
            with zipfile.ZipFile(target) as package:
                if sorted(package.namelist()) != sorted((*FILES, 'checkpoint.json')):
                    raise OSError('Published package has unexpected members')
                if any(package.read(n) != b for n, b in zip(FILES, p.bodies)) or json.loads(package.read('checkpoint.json')) != manifest:
                    raise OSError('Published package differs from accepted immutable pair')
        if target.exists():
            if not self._replacement_may_exist:
                raise FileExistsError(target)
            # POSIX directory-sync failure is after replacement. Exact bytes
            # alone do not prove durability: verify them, then republish the
            # SAME accepted image through the real durable publisher again.
            verify_target()
        pending = target.with_suffix('.pending')
        created = False
        try:
            # Never remove a foreign/pre-existing pending file, including on an
            # exclusive-create failure. Its ownership is not established by age.
            with pending.open('xb') as stream:
                created = True
                with zipfile.ZipFile(stream, 'w') as package:
                    for name, body in zip(FILES, p.bodies):
                        package.writestr(name, body)
                    package.writestr('checkpoint.json', canonical(manifest))
            encode = (lambda path: str(path).encode('utf-8')) if os.name == 'nt' else os.fsencode
            stage = publisher(encode(pending), encode(target))
            if stage == 0 or stage == 6:
                self._replacement_may_exist = True
            if stage:
                raise OSError(f'Accepted native publication failed at stage {stage}: {target}')
            # Read actual durable bytes, not just the publisher's return code.
            verify_target()
        finally:
            if created:
                pending.unlink(missing_ok=True)
        self.last_durable = target
        self.phase = 'IDLE'
        return target
