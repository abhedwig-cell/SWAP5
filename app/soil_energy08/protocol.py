"""Strict adapter framing; no physics or reference-solver implementation."""
import math
FLAGS=['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active']
def read_request(lines):
 header=next(lines).split();assert len(header)==4;n=int(header[0]);assert n>0
 c=dict(reference=float(header[1]),water_cp=float(header[2]),gas_cp=float(header[3]))
 def values(size):
  row=list(map(float,next(lines).split()));assert len(row)==size and all(map(math.isfinite,row));return row
 for key in ['dz','porosity','solid','water0','water1','temperature0']:c[key]=values(n)
 c['conductance']=values(n-1) if n>1 else []
 for key in ['water_face','gas_face']:c[key]=values(n+1)
 for key in ['water_in','water_out','gas_in','gas_out','water_source_t','gas_source_t']:c[key]=values(n)
 c['water_source_available']=[];c['gas_source_available']=[]
 for i in range(n):
  flags=next(lines).split();assert len(flags)==2 and all(v in ['0','1'] for v in flags)
  c['water_source_available'].append(flags[0]=='1');c['gas_source_available'].append(flags[1]=='1')
 for key in ['water_boundary_t','gas_boundary_t']:c[key]=values(2)
 def flags():
  row=next(lines).split();assert len(row)==2 and all(v in ['0','1'] for v in row);return [v=='1' for v in row]
 for key in ['water_boundary_available','gas_boundary_available']:c[key]=flags()
 for key in ['heat_into','contact','contact_t']:c[key]=values(2)
 for key in ['heat_available','contact_available']:c[key]=flags()
 row=next(lines).split();assert len(row)==5 and all(v in ['0','1'] for v in row)
 c.update(dict(zip(FLAGS,[v=='1' for v in row])));return c

def read_result(lines,n):
 header=next(lines).split();assert len(header)==5 and header[0]=='STATUS';status=int(header[1]);assert 0<=status<=7 and header[4]=='F'
 if status:
  assert header[2:4]==['F','F'];return dict(status=status,produced=False)
 assert header[2:4]==['T','T'];r=dict(status=0,produced=True,temperature=[],storage=[],external=[],residual=[],conductive=[],water=[],gas=[])
 balance=next(lines).split();assert len(balance)==4 and balance[0]=='BALANCE';r['balance']=list(map(float,balance[1:]))
 for i in range(1,n+1):
  row=next(lines).split();assert len(row)==6 and row[:2]==['NODE',str(i)]
  for key,value in zip(['temperature','storage','external','residual'],row[2:]):r[key].append(float(value))
 for i in range(1,n+2):
  row=next(lines).split();assert len(row)==5 and row[:2]==['FACE',str(i)]
  for key,value in zip(['conductive','water','gas'],row[2:]):r[key].append(float(value))
 assert all(math.isfinite(v) for key,value in r.items() if isinstance(value,list) for v in value)
 return r

def frames(path):
 lines=iter(path.read_text().splitlines())
 for line in lines:
  header=line.split();assert len(header)==3 and header[0]=='ENERGY08_STEP';t0,dt=map(float,header[1:]);assert math.isfinite(t0) and dt>0
  c=read_request(lines);r=read_result(lines,len(c['dz']));yield t0,dt,c,r
