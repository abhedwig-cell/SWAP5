"""Independent E50 semantic words, preserving complete phase and soil caches."""
import copy
from tests.nomacro_energy49.native_words import Words
from tests.nomacro_energy49.generate_codecs import schema49
from tests.nomacro_energy48.generate_phase_codec import declared
TYPES=copy.deepcopy(schema49())
kind,path,fields=TYPES['cache']
TYPES['cache']=('persistent_phase_soil50_result_t','src/process/mod_persistent_phase_soil50.f90',[(('no_liquid_export_validated'if n=='internal_receiver_validated'else n),k)for n,k in fields])
def coverage():
 rows={}
 for name,(typ,path,fields)in TYPES.items():
  actual=declared(path,typ);expected=[n for n,_ in fields]
  assert set(actual)==set(expected)and len(expected)==len(set(expected))
  rows[name]=dict(type=typ,path=path,all_components_serialized=sorted(expected))
 return rows
def typed(r,name,n):
 result={}
 for key,kind in TYPES[name][2]:
  if isinstance(kind,tuple):
   dtype,rank,shape=kind;expected=[n if s=='n'else n+1 if s=='n+1'else int(s)for s in shape];v=r.array(dtype,rank,expected)
  elif kind=='s':v=r.raw(16).decode('ascii').rstrip(' ')
  elif kind in ['i','d','q','l']:v=getattr(r,kind)()
  else:v=typed(r,kind,n)
  result[key]=v
 return result
def phase_cache(body,n):
 r=Words(body);assert r.raw(1)==b'S5PC5001'and r.i()==1 and r.i()==n;c=typed(r,'cache',n);r.done();return c
def owner(body):
 r=Words(body);assert r.raw(1)==b'S5PS5002'and r.i()==2;n=r.i();assert 1<=n<=1000
 ready,bare=r.l(),r.l();identity=r.raw(8).decode('ascii');steps,phase_steps,bare_steps,kind=[r.i()for _ in range(4)];clock=r.d()
 water=r.array('d',1,[n]);temperature=r.array('d',1,[n]);lastwater=r.array('d',1,[n]);phase=[r.d()for _ in range(3)];available=r.l();origin,ext,wm,we,mass=[r.q()for _ in range(5)];pc,bc=r.blob(),r.blob();r.done()
 assert ready and not bare and bare_steps==0 and steps==phase_steps and phase[1]>0 and available and not bc
 return dict(n=n,ready=ready,bare=bare,identity=identity,steps=steps,phase_steps=phase_steps,bare_steps=bare_steps,kind=kind,clock=clock,water=water,temperature=temperature,lastwater=lastwater,phase=phase,available=available,origin=origin,exterior=ext,water_origin=wm,water_exterior=we,phase_mass=mass,phase_words=pc,bare_words=bc,phase_cache=phase_cache(pc,n))

def primary_inventory(s):
 from decimal import Decimal as D
 ex=lambda v:D.from_float(float(v))
 liquid,t=ex(s['phase'][0]),ex(s['phase'][2])
 return liquid*4180*t+(s['phase_mass']-liquid)*(-333580+2100*t)

def state_coverage():
 fields=['ready','bare_ready','context_identity','steps','phase_steps','bare_steps','last_kind','clock','water','temperature','last_phase_water','phase','energy_origin','energy_exterior','water_origin','water_exterior','phase_mass_kg_m2','last_phase','bare']
 actual=declared('app/soil_energy50/owner_v2.f90','phase_storage50_v2_state_t')
 assert set(actual)==set(fields)and len(fields)==len(set(fields))
 return dict(type='phase_storage50_v2_state_t',all_components=sorted(fields),primary_mass_real128_included=True,bare_is_canonical_reserved_default_not_an_active_mode=True)
