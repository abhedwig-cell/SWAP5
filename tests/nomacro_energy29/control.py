"""Prospective independent manufactured initial state, before production runs."""
import argparse,copy,hashlib,importlib.util,io,json,pathlib,subprocess,sys,zipfile
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import frames
spec=importlib.util.spec_from_file_location('literal_energy08_reference',ROOT/'reference/soil-energy08/oracle.py')
reference=importlib.util.module_from_spec(spec);spec.loader.exec_module(reference)
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='2424c5549db618f978b095538d37c5c85784a3c1'
HISTORY='d3c1c43047c183e416446b18960eacfc5ec88fc36e4f0fc975cfcae10e28ec90'
CURRENT='23b0c08e6087d200cd55a13f07db78d9af54d92bec788fd77023717de07ff111'

def archive(kind,pin):
 def get(p):return subprocess.check_output(['git','cat-file','blob',DATA+':'+p],cwd=ROOT)
 path='integration/nomacro-energy28/RAW/ENERGY28_'+kind+'_RAW_V1.zip.parts.json'
 m=json.loads(get(path));assert m['sha256']==pin;parts=[]
 for q in m['parts']:
  b=get(q['path']);assert len(b)==q['bytes'] and H(b)==q['sha256'];parts.append(b)
 b=b''.join(parts);assert len(b)==m['bytes'] and H(b)==pin
 return zipfile.ZipFile(io.BytesIO(b))

PINS={
 ('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','O0'):'16220235660',
 ('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','O2'):'16219425785',
 ('3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e','O0'):'16219960959',
 ('3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e','O2'):'16219125816'}

def retained(pin=None,opt=None):
 current=archive('CURRENT',CURRENT);mf=json.loads(current.read('MANIFEST.json'))
 name='native/'+(PINS[(pin,opt)] if pin is not None else '16220235660')+'.zip'
 body=current.read(name);assert H(body)==mf['files'][name]['sha256'] and len(body)==mf['files'][name]['bytes']
 z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 build=json.loads(z.read('build/BUILD.json'))
 if pin is not None:assert (build['compiler_sha256'],build['optimization'])==(pin,opt)
 assert build['actual_source']=='771dc381e723cc31e624d9874d841bfbadefff68'
 return z,dict(original_data=DATA,original_HTTP_member=name,original_HTTP_sha256=H(body),original_compiled_application_source=build['actual_source'],compiler_sha256=build['compiler_sha256'],optimization=build['optimization'])

def prepare(output,pin=None,opt=None):
 output.mkdir(exist_ok=False)
 inner,provenance=retained(pin,opt)
 path='suite/full/original/energy08-trace.txt';body=inner.read(path)
 trace=output/'ORIGINAL_E28_WATER_PACKETS.txt';trace.write_bytes(body)
 data=list(frames(trace));start=data[0][0];day=[x for x in data if x[0]<start+1]
 assert day and sum(D.from_float(x[1]) for x in day)>D('.999999999999')
 # Fix independent external heat and conductance before selecting initial state.
 # The affine soil response (fixed donor temperatures may be nonzero) chooses an input, never a production
 # caloric source. Production remains free to refuse an inconsistent request.
 k=20.
 with localcontext() as ctx:
  ctx.prec=100;target=D(333580)*D(10)*D.from_float(.3)*D(2)/D(10000)
 def response(t0):
  temperature=[t0]*len(day[0][2]['dz']);contact=D(0)
  for _,dt,old,_ in day:
   c=copy.deepcopy(old);c['temperature0']=temperature;c['contact']=[k*dt,0.];c['contact_t']=[0.,0.]
   c['contact_available']=[True,True]
   solved=reference.solve(c);temperature=list(map(float,solved['temperature']))
   contact+=D.from_float(k*dt)*D.from_float(temperature[0])
  return contact,temperature
 with localcontext() as ctx:
  ctx.prec=100;zero,_=response(0.);unit,_=response(1.);initial=float((target-zero)/(unit-zero));assert 0<initial<=50
  observed,end=response(initial);error=observed-target
  assert abs(error)<D('1e-10'),str(error)
 result=dict(status='PROSPECTIVE_INDEPENDENT_INITIAL_STATE_FIXED_BEFORE_PRODUCTION',
  actual_reference_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_reference_method_sha256=H(pathlib.Path(__file__).read_bytes()),reference_operator_solves=3*len(day),reference_precision_digits=100,
  original_data=DATA,original_trace_path=path,original_trace_sha256=H(body),original_HTTP_container_sha256=provenance['original_HTTP_sha256'],original_provenance=provenance,
  original_packets_reused_for_reference_only=True,actual_production_water_packets_must_match=True,
  first_day_steps=len(day),atmospheric_heat_day1_J_m2=0,contact_rate_day1_J_cm2_K_day=k,
  prescribed_latent_demand_J_cm2=str(target),uniform_initial_temperature_C=initial,
  independent_contact_J_cm2=str(observed),independent_rounding_error_J_cm2=str(error),
  atmospheric_heat_following_days_J_m2=2001480,contact_rate_following_days_J_cm2_K_day=0,
  not_measured_input=True,not_production_residual_derived_heat=True,
  model_executions=0,compiler_executions=0,qualified=False,whole_SWAP_energy_qualified=False,
  historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'CONTROL.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();prepare(a.output)
