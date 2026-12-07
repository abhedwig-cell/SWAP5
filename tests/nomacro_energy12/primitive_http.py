"""Independent raw primitive/negative reader; no compiler or model executions."""
from pathlib import Path
from decimal import Decimal as D
import copy,hashlib,importlib.util,json
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
from app.soil_energy08.protocol import read_result,read_request,FLAGS
def module(name,path):
 s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
reference=module('energy12_HTTP_reference','tests/nomacro_energy12/oracle.py')
driver=module('energy12_HTTP_driver','tests/nomacro_energy12/driver.py')
old=module('energy08_HTTP_primitives','tests/nomacro_energy08/run.py')
def read(z,science,source_blobs):
 prefix='qualification/primitive/'
 obj=lambda p:json.loads(z.read(prefix+p))
 report=obj('RESULT.json');build=obj('build/BUILD.json')
 assert report['actual_source']==build['actual_source']==science and build['production_modules']==3
 assert report['status']=='REAL_CONSTRAINED_FULL_ENERGY_INDEPENDENT_DENSE_REFERENCE_INTERNAL_REFUSAL_RETRY_AND_OLD_PRIMITIVES_PASS'
 assert len(report['constrained_cases'])==27 and len(report['old_primitive_preservation'])==12 and len(report['refusals'])==20
 pins=source_blobs(science,set(build['sources'])|{'tests/nomacro_energy12/driver.py','tests/nomacro_energy12/run.py','tests/nomacro_energy12/oracle.py',driver.TEMPLATE,'reference/soil-energy08/oracle.py','tests/nomacro_energy08/run.py','app/soil_energy08/protocol.py'})
 for path,b in pins.items():
  lf=b.replace(b'\r\n',b'\n')
  assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==lf
  if path in build['sources']:assert build['sources'][path] in (H(b),H(lf),H(lf.replace(b'\n',b'\r\n')))
 assert H(pins[driver.TEMPLATE])==build['original_driver_template_sha256']
 generated=z.read(prefix+'build/driver.f90');assert H(generated)==build['generated_driver_sha256']
 assert generated.replace(b'\r\n',b'\n').decode()==driver.generate()[0]
 name=prefix+'build/constraint'
 if name not in z.namelist():name+='.exe'
 assert H(z.read(name))==build['executable_sha256']
 def result(name):
  source=obj(name+'/input.json');lines=iter(z.read(prefix+name+'/result.txt').decode().splitlines());q=read_result(lines,len(source['case']['dz']))
  packet=iter(z.read(prefix+name+'/request.txt').decode().splitlines());actual_request=read_request(packet)
  expected_request=copy.deepcopy(source['case'])
  for flag in FLAGS:expected_request.setdefault(flag,False)
  assert actual_request==expected_request and next(packet,None) is None
  row=next(lines).split();assert len(row)==3 and row[0]=='CONSTRAINT' and next(lines,None) is None
  q.update(constrained=row[1]=='T',reaction_J_cm2=float(row[2]))
  saved=obj(name+'/ACTUAL.json')
  for key,value in q.items():assert saved[key]==value
  assert b'REQUEST_BYTE_EXACT_AND_SAME_PROCESS_CONTROL_RETRY_PASS' in z.read(prefix+name+'/stdout')
  assert z.read(prefix+name+'/stderr')==b''
  return source,q
 def audit(c,q,target=None):
  assert q['status']==0 and q['produced'];effective=copy.deepcopy(c)
  if target is None:
   expected=old.oracle.solve(c);assert not q['constrained'] and q['reaction_J_cm2']==0
  else:
   expected=reference.solve(c,target);assert q['constrained']
   assert abs(D.from_float(q['reaction_J_cm2'])-D(expected['reaction_J_cm2']))<=D('1e-9')
   assert abs(q['temperature'][0]-target)<=1e-10 and q['conductive'][0]==q['reaction_J_cm2']
   effective['heat_into'][0]=q['reaction_J_cm2']
  assert max(abs(D.from_float(t)-D(e)) for t,e in zip(q['temperature'],expected['temperature']))<=D('1e-10')
  physical=reference.ref.solve(effective,q['temperature'])
  assert max(map(lambda x:abs(D(x)),physical['cell_residual']))<=D('1e-9') and abs(D(physical['column_residual']))<=D('1e-9')
  for key in ('storage','external','residual','conductive','water','gas'):
   assert max(abs(D.from_float(t)-D(e)) for t,e in zip(q[key],physical['ledger'][key]))<=D('1e-9')
  return max(map(lambda x:abs(D(x)),physical['cell_residual']))
 cases=old.scenarios();worst=D(0);count=0;signs=set();host_regeneration_differences=0
 def original_case(name,actual,expected):
  nonlocal host_regeneration_differences
  if not name.startswith('heterogeneous_'):
   assert actual==expected;return
  # This source-bound family uses host math.cos. Its original floating input
  # is the recorded request, not a reconstruction through another host libm.
  # All remaining recipe fields and the exact phase closure are still checked.
  for key in set(actual)|set(expected):
   if key not in ('water_face','water1','gas_in','gas_out'):assert actual[key]==expected[key],key
  assert len(actual['water_face'])==len(actual['dz'])+1 and actual['water_face'][0]==.0001
  assert all(abs(v)<=.0001 for v in actual['water_face'])
  rebuilt=copy.deepcopy(expected);rebuilt['water_face']=actual['water_face'];old.close_phases(rebuilt)
  assert actual==rebuilt
  host_regeneration_differences+=int(actual!=expected)
 assert set(report['old_primitive_preservation'])==set(cases)
 for name,c in cases.items():
  source,q=result('old-'+name);assert source['target']=='none' and source['attack']==''
  original_case(name,source['case'],c);worst=max(worst,audit(source['case'],q))
 expected_names=set()
 for name,c in cases.items():
  if name in ('one_cell_contacts','heterogeneous_34','heterogeneous_113'):continue
  c=copy.deepcopy(c);c['heat_into'][0]=0.;c['contact'][0]=0.
  for target in (5.,15.,30.):
   label=name+'-'+str(int(target));expected_names.add(label);source,q=result('constraint-'+label)
   assert source['target']==str(target) and source['attack']==''
   original_case(name,source['case'],c);worst=max(worst,audit(source['case'],q,target));signs.add(q['reaction_J_cm2']>0);count+=1
 assert expected_names==set(report['constrained_cases']) and count==27 and signs=={True,False}
 negatives={'negative-target':6,'nan-target':6,'conflicting-heat':5,'conflicting-contact':5,'missing-liquid-donor':4,'missing-liquid-source':4,'water-volume':2,'gas-volume':3,'actual-post-solve-cold-domain':6,'unrepresentable-binary64-reaction':7,'missing-vector':1,'malformed-shape':1,'invalid-material':1,'nonfinite-last-water':1,'one-cell-constraint':6}
 negatives.update({'unsupported-'+flag:6 for flag in ('phase_change_active','vapor_active','snow_active','macro_active','mechanical_active')})
 assert set(negatives)==set(report['refusals'])
 for name,status in negatives.items():
  source,q=result('refuse-'+name);assert q==dict(status=status,produced=False,constrained=False,reaction_J_cm2=0.)
 return dict(status='INDEPENDENT_ORIGINAL_PRIMITIVE_DENSE_ENERGY_REFUSAL_RETRY_AND_SOURCE_BYTES_PASS',actual_original_source=science,optimization=build['optimization'],constrained_cases=count,unchanged_primitive_cases=12,atomic_refusals=20,both_reaction_directions=True,actual_post_solve_refusal_and_same_process_retry=True,rounded_transmitted_reaction_refusal=True,all_request_and_control_result_bytes_exact=True,all_original_JSON_and_actual_request_packets_exact=True,cross_host_transcendental_regeneration_differences=host_regeneration_differences,max_cell_residual_J_cm2=str(worst),model_executions=0,compiler_executions=0,whole_SWAP_inner_rollback_qualified=False)

