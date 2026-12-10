"""Independent physical E51 words, including real128 conserved origins."""
import math,struct
from tests.nomacro_energy49.native_words import Words
from tests.nomacro_energy48.generate_phase_codec import declared
FIELDS=['ready','identity','steps','clock','liquid','phase_mass','energy_origin','energy_exterior','mass_origin','mass_exterior','water','temperature']
def coverage():
    actual=declared('app/soil_energy51/owner.f90','partial51_state_t');assert set(actual)==set(FIELDS)and len(actual)==len(FIELDS)
    return dict(type='partial51_state_t',all_components=FIELDS,accepted_diagnostic_caches_exist=False)
def owner(body,identity):
    r=Words(body);assert r.raw(1)==b'S5PD5101'and r.i()==1;n=r.i();assert 1<=n<=1000 and len(body)==8*(29+2*n)
    s=dict(ready=r.l(),identity=r.raw(8).decode('ascii'),steps=r.i(),clock=r.d(),liquid=r.d())
    for k in ['phase_mass','energy_origin','energy_exterior','mass_origin','mass_exterior']:s[k]=r.q()
    s['water']=r.array('d',1,[n]);s['temperature']=r.array('d',1,[n]);r.done()
    assert s['ready']and s['identity']==identity and 0<=s['steps']<=1000000
    assert all(map(math.isfinite,[s['clock'],s['liquid'],*s['water'],*s['temperature']]))
    assert s['clock']>=0 and s['liquid']>0 and s['phase_mass']>s['liquid']
    assert all(0<=v<=50 for v in s['temperature'])and all(0<=v<=1 for v in s['water'])
    return s
def native(body,identity):
    assert body.count(b'S5EW5101')==body.count(b'S5PD5101')==1
    outer=body.index(b'S5EW5101');n,clock=struct.unpack_from('<id',body,outer+8)
    at=body.index(b'S5PD5101');days,origin,count=struct.unpack_from('<idi',body,at-16);payload=body[at:]
    assert len(payload)==8*count and count==29+2*n and origin+days==clock
    s=owner(payload,identity);assert s['clock']==clock and len(s['water'])==n
    return dict(state=s,payload=payload,days=days,origin_clock=origin)
