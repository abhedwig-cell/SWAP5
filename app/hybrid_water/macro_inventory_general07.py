"""Read-only dimensioned water inventory, not a restart/state importer.

Native2 uses externally bound geometry; native4 also requires its internal
certificate. Neither CRC nor this observer establishes solver convergence.
The admitted Andelst reader and public project dispatch remain unchanged.
"""
from dataclasses import dataclass
import hashlib
import math
import struct
import zlib

NATIVE_MAGIC = 0x53354D4D30303031
STANDARD_MAGIC = 0x53354D5357303031
MAX_BYTES = 34603008
MAX_RECORDS = 20000


def sha(body):
    return hashlib.sha256(body).hexdigest()


@dataclass(frozen=True)
class InventoryMaterial:
    parameter_id: int
    domains: int
    z_cm: tuple
    dz_cm: tuple
    static_macropore_cm: tuple
    source_sha256: str

    def __post_init__(self):
        # Freeze caller-owned sequences too; frozen dataclass fields alone do
        # not prevent a caller from later changing a supplied list in place.
        for name in ('z_cm', 'dz_cm', 'static_macropore_cm'):
            object.__setattr__(self, name, tuple(getattr(self, name)))
        n = len(self.dz_cm)
        if (type(self.parameter_id) is not int or not 0 < self.parameter_id < 2**63
                or type(self.domains) is not int or min(n, self.domains) < 1
                or max(n, self.domains) > MAX_RECORDS or n*self.domains > MAX_RECORDS
                or len(self.z_cm) != n or len(self.static_macropore_cm) != n):
            raise ValueError('Invalid explicit material dimensions/identity')
        if (not isinstance(self.source_sha256, str) or len(self.source_sha256) != 64
                or any(c not in '0123456789abcdefABCDEF' for c in self.source_sha256)):
            raise ValueError('Original material source hash required')
        try:
            bytes.fromhex(self.source_sha256)
        except ValueError as error:
            raise ValueError('Invalid material source hash') from error
        top = 0.0
        for z, dz, static in zip(self.z_cm, self.dz_cm, self.static_macropore_cm):
            if not all(math.isfinite(x) for x in (z, dz, static)):
                raise ValueError('Nonfinite material geometry')
            if dz <= 0 or not 0 <= static <= dz or z != top-.5*dz:
                raise ValueError('Invalid material geometry or matrix area')
            top -= dz


def material_from_source_packet(body):
    """Observe50701or explicit50702material; this does not broaden runtime admission."""
    if len(body) < 52 or (len(body)-4) % 8:
        raise ValueError('Invalid material packet length')
    if zlib.crc32(body[:-4]) != struct.unpack('<I', body[-4:])[0]:
        raise ValueError('Material CRC mismatch')
    schema, n, nl, nd, identity, model = struct.unpack_from('<6q', body)
    if schema not in (50701, 50702) or model != 5 or min(n, nl, nd) < 1:
        raise ValueError('Unsupported material packet identity')
    if max(n, nl, nd) > MAX_RECORDS or n*nd > MAX_RECORDS:
        raise ValueError('Material exceeds existing codec bounds')
    if len(body) != 8*(22+4*n+21*nl+nd*n+nd)+4:
        raise ValueError('Incomplete material packet')
    layer = struct.unpack_from('<'+str(n)+'q', body, 8*22)
    if any(not 1 <= i <= nl for i in layer):
        raise ValueError('Invalid layer reference')
    dz = struct.unpack_from('<'+str(n)+'d', body, 8*(22+n))
    static = struct.unpack_from('<'+str(n)+'d', body, 8*(22+2*n+21*nl))
    z, top = [], 0.0
    for width in dz:
        z.append(top-.5*width)
        top -= width
    return InventoryMaterial(identity, nd, tuple(z), dz, static, sha(body))


def read_inventory(body, material):
    if not isinstance(material, InventoryMaterial):
        raise ValueError('Explicit source-bound inventory material required')
    if not 212 <= len(body) <= MAX_BYTES or (len(body)-4) % 8:
        raise ValueError('Invalid native envelope size')
    if zlib.crc32(body[:-4]) != struct.unpack('<I', body[-4:])[0]:
        raise ValueError('Native CRC mismatch')
    words = (len(body)-4)//8
    q = struct.unpack('<'+str(words)+'q', body[:-4])
    v = struct.unpack('<'+str(words)+'d', body[:-4])
    n, nd, version = len(material.dz_cm), material.domains, q[1]
    if q[0] != NATIVE_MAGIC or version not in (2, 4):
        raise ValueError('Unsupported native layout; no implicit layout conversion')
    if q[3] != material.parameter_id or q[12] != 1 or q[13] != n:
        raise ValueError('Native material/clock/raster identity mismatch')
    count = 7+nd+5*nd*n+n
    extra = 18+4+2*n if version == 4 else 0
    start = 26+2*n
    if q[14] != count+extra or words != start+count+extra:
        raise ValueError('Incomplete native payload')
    if q[start:start+7] != (STANDARD_MAGIC, 0, nd, n, 0, 0, 0):
        raise ValueError('Wrong standard macropore payload/layout')
    if any(not 0 <= x <= n for x in q[start+7:start+7+nd]):
        raise ValueError('Invalid macropore bottom index')
    arrays = start+7+nd
    if not all(math.isfinite(x) and x >= 0 for x in v[arrays:start+count]):
        raise ValueError('Invalid macropore memory or stock')
    if any(x > 1 for x in v[arrays+nd*n:arrays+2*nd*n]):
        raise ValueError('Invalid sorption-reference moisture')
    if not all(math.isfinite(x) for x in (v[11], *v[24:26+2*n])):
        raise ValueError('Nonfinite physical state/clock')
    theta, pond = v[26+n:26+2*n], v[24]
    if pond < 0 or any(not 0 <= x <= 1 for x in theta):
        raise ValueError('Invalid physical water stock')
    canopy = 0.0
    if version == 4:
        surface = start+count
        certificate = surface+18
        if q[certificate:certificate+4] != (1, material.parameter_id, n, 0):
            raise ValueError('Incomplete native material certificate')
        if (v[certificate+4:certificate+4+n] != material.z_cm
                or v[certificate+4+n:] != material.dz_cm):
            raise ValueError('Native certificate geometry mismatch')
        real_fields = [0, 1, 3, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16]
        if not all(math.isfinite(v[surface+i]) for i in real_fields):
            raise ValueError('Nonfinite surface continuation')
        if q[surface+2] not in (0, 2) or q[surface+10] not in (0, 1) or q[surface+17] not in (0, 1):
            raise ValueError('Unsupported surface schema/flags')
        canopy = v[surface+3]
        if canopy < 0:
            raise ValueError('Invalid canopy stock')
    water = v[arrays+4*nd*n:arrays+5*nd*n]
    matrix = math.fsum(t*d*(1-s/d) for t, d, s in
                       zip(theta, material.dz_cm, material.static_macropore_cm))
    stocks = [matrix, math.fsum(water), pond, canopy]
    return dict(sha256=sha(body), bytes=len(body), clock=v[11], revision=q[10],
                lineage=q[9], material_id=q[3], stocks_cm=stocks,
                stock_cm=sum(stocks), groundwater_cm=v[25], nodes=n, domains=nd,
                native_version=version, native_geometry_certified=version == 4,
                material_source_sha256=material.source_sha256,
                restart_imported=False, solver_convergence_verified=False)
