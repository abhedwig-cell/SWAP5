"""Independent native word reader. No Fortran, models, file writers or fake actors."""
import struct
from tests.nomacro_energy49.generate_codecs import schema49
from tests.nomacro_energy49.read_owned import quad
TYPES=schema49()
class Words:
 def __init__(self,body):assert len(body)%8==0;self.body=body;self.at=0
 def raw(self,n):
  b=self.body[self.at:self.at+8*n];assert len(b)==8*n;self.at+=8*n;return b
 def i(self):return struct.unpack('<q',self.raw(1))[0]
 def d(self):return struct.unpack('<d',self.raw(1))[0]
 def q(self):return quad(self.raw(2))
 def l(self):
  value=self.i();assert value in [0,1];return bool(value)
 def array(self,kind,rank,expected):
  if not self.l():return None
  shape=[self.i()for _ in range(rank)];assert shape==expected;flat=[getattr(self,kind)()for _ in range(__import__('math').prod(shape))]
  def nested(prefix,dim):
   if dim==rank:
    index=0;stride=1
    for i,size in zip(prefix,shape):index+=i*stride;stride*=size
    return flat[index]
   return[nested([*prefix,i],dim+1)for i in range(shape[dim])]
  return nested([],0)
 def blob(self):
  n=self.i();assert 0<=n<=100000;return self.raw(n)
 def done(self):assert self.at==len(self.body)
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
 r=Words(body);assert r.raw(1)==b'S5PC4901'and r.i()==1 and r.i()==n;c=typed(r,'cache',n);r.done();return c
def bare_cache(body,n):
 r=Words(body);assert r.raw(1)==b'S5TW4701'and[r.i(),r.i(),r.i()]==[1,n,1];steps=r.i();clock=r.d();identity=r.raw(8).decode('ascii');ledger=[r.q()for _ in range(5)];w=r.array('d',1,[n]);t=r.array('d',1,[n]);outer=[r.i()for _ in range(6)];bh=[r.i()for _ in range(4)];sh=[r.i()for _ in range(5)];reaction,b0,b1,b2=[r.d()for _ in range(4)];assert reaction==0
 soil=dict(status=sh[0],produced=bool(sh[1]),temperature=r.array('d',1,[n]),conductive=r.array('d',1,[n+1]),water=r.array('d',1,[n+1]),gas=r.array('d',1,[n+1]),storage=r.array('d',1,[n]),external=r.array('d',1,[n]),residual=r.array('d',1,[n]),balance=[b0,b1,b2]);bare=[r.d()for _ in range(8)];atmos=[r.d()for _ in range(12)];r.done()
 if steps:
  assert outer[0]==0 and outer[2]==0 and outer[4:]==[1,0] and bh==[0,1,1,0]and sh==[0,1,1,0,0]and soil['temperature']==t
 else:
  assert outer==[4501,0,-1,0,0,0]and bh==[101,0,0,0]and sh==[1,0,0,0,0]
  assert all(soil[k]is None for k in ['temperature','conductive','water','gas','storage','external','residual'])and[b0,b1,b2,*bare,*atmos]==[0]*23
 return dict(steps=steps,clock=clock,identity=identity,energy_origin=ledger[0],energy_exterior=ledger[1],water_origin=ledger[2],water_exterior=ledger[3],vapor=ledger[4],water=w,temperature=t,cache_header=outer,soil=soil,bare=bare,atmos=atmos)
def owner(body):
 r=Words(body);assert r.raw(1)==b'S5PB4901'and r.i()==1;n=r.i();assert 1<=n<=1000
 ready,bare=r.l(),r.l();identity=r.raw(8).decode('ascii');steps,phase_steps,bare_steps,kind=[r.i()for _ in range(4)];clock=r.d();water=r.array('d',1,[n]);temperature=r.array('d',1,[n]);lastwater=r.array('d',1,[n]);phase=[r.d()for _ in range(3)];available=r.l();origin,ext,wm,we=[r.q()for _ in range(4)];pc,bc=r.blob(),r.blob();r.done()
 return dict(n=n,ready=ready,bare=bare,identity=identity,steps=steps,phase_steps=phase_steps,bare_steps=bare_steps,kind=kind,clock=clock,water=water,temperature=temperature,lastwater=lastwater,phase=phase,available=available,origin=origin,exterior=ext,water_origin=wm,water_exterior=we,phase_words=pc,bare_words=bc,phase_cache=phase_cache(pc,n),bare_cache=bare_cache(bc,n)if bc else None)
def native_body(body):
 assert body[:8]==b'S5EW4901'and body.count(b'S5PB4901')==1
 offset=body.index(b'S5PB4901');days,origin,count=struct.unpack_from('<idi',body,offset-16);payload=body[offset:];assert len(payload)==8*count;state=owner(payload);assert origin+days==state['clock'];return dict(state,days=days,origin_clock=origin,payload=payload)
