"""Read all actual E52 owner words and both true exterior primaries."""
import math,struct
from decimal import Decimal as D
from tests.nomacro_energy49.native_words import Words
from tests.nomacro_energy49.read_owned import quad
from tests.nomacro_energy51.native_words import original_end
from tests.nomacro_energy48.generate_phase_codec import declared
FIELDS=['ready','identity','phase_empty','steps','clock','liquid','phase_mass_balance','energy_origin','energy_exterior','mass_origin','mass_exterior','water','temperature']
def coverage():
 assert set(declared('app/soil_energy52/owner.f90','transition52_state_t'))==set(FIELDS)
 return dict(owner_components=FIELDS,full_exterior_primaries=['energy_real128','mass_real128'],all_primary_components=15,accepted_diagnostic_caches=False)
def owner(body,identity):
 r=Words(body);assert r.raw(1)==b'S5TE5201' and r.i()==1;n=r.i();assert 1<=n<=1000 and len(body)==8*(30+2*n)
 s=dict(ready=r.l(),identity=r.raw(8).decode('ascii'),phase_empty=r.l(),steps=r.i(),clock=r.d(),liquid=r.d())
 for k in ['phase_mass_balance','energy_origin','energy_exterior','mass_origin','mass_exterior']:s[k]=r.q()
 s['water']=r.array('d',1,[n]);s['temperature']=r.array('d',1,[n]);r.done()
 assert s['ready']and s['identity']==identity and 0<=s['steps']<=1000000
 assert all(map(math.isfinite,[s['clock'],s['liquid'],*s['water'],*s['temperature']])) and s['clock']>=0
 assert all(v.is_finite()for v in s.values()if isinstance(v,D))
 if s['phase_empty']:assert s['liquid']==0 and abs(s['phase_mass_balance'])<=D('1e-12')
 else:assert s['liquid']>0 and s['phase_mass_balance']>D.from_float(s['liquid'])
 assert all(0<=v<=50 for v in s['temperature'])and all(0<=v<=1 for v in s['water']);return s
def native(body,identity):
 assert body.count(b'S5EW5201')==body.count(b'S5TE5201')==1
 outer=body.index(b'S5EW5201');n,clock=struct.unpack_from('<id',body,outer+8);at=body.index(b'S5TE5201')
 days,origin=struct.unpack_from('<id',body,at-48);energy=quad(body[at-36:at-20]);mass=quad(body[at-20:at-4]);count=struct.unpack_from('<i',body,at-4)[0];payload=body[at:]
 assert len(payload)==8*count and count==30+2*n and origin+days==clock and energy.is_finite()and mass.is_finite()
 s=owner(payload,identity);assert s['clock']==clock and len(s['water'])==n
 return dict(state=s,payload=payload,days=days,origin_clock=origin,full_energy=energy,full_mass=mass)
