"""Reversible all-prefix extension of the accepted ENERGY24 endpoint observer."""
import ast,difflib,io,json,zipfile
from decimal import Decimal as D,localcontext
from functools import lru_cache
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from app.soil_energy08.protocol import frames
R=Path(__file__).resolve().parents[2]
CONTROLS=['initial-stock','omit-canopy-storage','reverse-canopy-storage','omit-vapor','reverse-vapor','rain-units','root-double','gas-omit','prefix-drift']

@lru_cache(maxsize=1)
def accepted():
 prospect=json.loads((R/'tests/nomacro_science106/PROSPECTIVE_PREFIX106_V1.json').read_bytes());p=prospect['accepted_period_endpoint']
 raw=git('cat-file','blob',p['data']+':'+p['path']);assert H(raw)==p['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;m=json.loads(z.read('MANIFEST.json'))
 bodies={}
 for name,key in [(p['observer'],'observer_sha256'),(p['report'],'report_sha256')]:
  b=z.read(name);assert len(b)==m['files'][name]['bytes'] and H(b)==m['files'][name]['sha256']==p[key];bodies[name]=b
 text=bodies[p['observer']].decode();node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name=='observe');body=('\n'.join(text.splitlines()[node.lineno-1:node.end_lineno])+'\n').encode()
 return body,json.loads(bodies[p['report']]),p

@lru_cache(maxsize=1)
def render():
 original,report,pin=accepted();s=original.decode()
 def replace(old,new):
  nonlocal s
  assert s.count(old)==1,old;s=s.replace(old,new,1)
 replace('def observe(directory):','def observe(directory,control=None,keep=False):')
 replace(' with localcontext() as ctx:'," assert control is None or control in CONTROLS\n with localcontext() as ctx:")
 replace("  original=iter((directory/'energy24-original-input.txt')", "  prefixes=[];maximum_prefix=D(0);maximum_local=D(0);initial_canopy=None;initial_liquid=None;liquid_net=D(0);maximum_liquid_prefix=D(0);liquid_violations=0;first_liquid_violation=None;worst_liquid=None\n  original=iter((directory/'energy24-original-input.txt')")
 needle='   net+=external;count+=1\n'
 extension='''   # Synthetic interpretation controls never change a model or its raw trace.
   vapor=Es*(latent+cv*Ts)+(E+Iv)*(latent+cv*Tl)
   rain=cl*R*Tr+cl*I*Train
   root_heat=cl*sum((x[i]*temp[i] for i in range(n)),D(0))
   gas_external=sum((cg*ex(c['gas_in'][i])*ex(c['gas_source_t'][i])-cg*ex(c['gas_out'][i])*temp[i] for i in range(n)),D(0))
   gas_bottom=ex(c['gas_face'][-1]);gas_external-=cg*gas_bottom*(temp[-1] if gas_bottom>=0 else ex(c['gas_boundary_t'][1]))
   if control=='omit-vapor':external+=vapor
   elif control=='reverse-vapor':external+=2*vapor
   elif control=='rain-units':external+=rain*(ex(step)-1)
   elif control=='root-double':external-=root_heat
   elif control=='gas-omit':external-=gas_external
   elif control=='prefix-drift':external+=D('5e-10')
   net+=external;count+=1
   local=total1-total0-external;maximum_local=max(maximum_local,abs(local))
   assert abs(local)<=D('1e-9'),('local106',control,count,time,str(local))
   if initial_canopy is None:initial_canopy=cl*S0*T0
   selected_stock=total1;selected_origin=initial
   if control=='initial-stock':selected_origin+=D('1e-3')
   elif control=='omit-canopy-storage':selected_stock=soil1;selected_origin-=initial_canopy
   elif control=='reverse-canopy-storage':selected_stock=soil1-cl*S1*actual_water_temperature;selected_origin-=2*initial_canopy
   prefix=selected_stock-selected_origin-net;maximum_prefix=max(maximum_prefix,abs(prefix))
   assert abs(prefix)<=D('1e-9'),('prefix106',control,count,time,str(prefix),'local',str(local),'maximum_local',str(maximum_local))
   # A separate liquid diagnostic uses gross surface phases and the real bottom
   # port, never the top face reconstructed backwards from a cell inventory.
   liquid0=sum((dz[i]*w0[i] for i in range(n)),D(0))+S0
   liquid1=sum((dz[i]*w1[i] for i in range(n)),D(0))+S1
   if initial_liquid is None:initial_liquid=liquid0
   liquid_external=sum((ex(c['water_in'][i])-(ex(c['water_out'][i])-x[i]) for i in range(n)),D(0))
   liquid_external+=R+I-Es-Iv-E-O-ex(c['water_face'][-1]);liquid_net+=liquid_external
   liquid_prefix=10*(liquid1-initial_liquid-liquid_net)
   if abs(liquid_prefix)>maximum_liquid_prefix:
    maximum_liquid_prefix=abs(liquid_prefix);worst_liquid=dict(frame=count,time=time,residual_kg_m2=str(liquid_prefix))
   if abs(liquid_prefix)>D('1e-12'):
    liquid_violations+=1
    if first_liquid_violation is None:first_liquid_violation=dict(frame=count,time=time,residual_kg_m2=str(liquid_prefix))
   if keep:prefixes.append(dict(frame=count,time=time,dt=step,actual_complete_stock_J_cm2=str(total1),original_complete_stock_J_cm2=str(initial),accumulated_external_heat_J_cm2=str(net),energy_prefix_residual_J_cm2=str(prefix),local_energy_residual_J_cm2=str(local),liquid_prefix_residual_kg_m2=str(liquid_prefix)))
'''
 replace(needle,extension)
 replace('  return dict(frames=count,',"  extra=dict(status='ALL_FIXED_ORIGIN_ENERGY_PREFIXES_PASS',fixed_energy_limit_J_cm2='1e-9',limit_scaled_by_frame_count=False,maximum_absolute_prefix_residual_J_cm2=str(maximum_prefix),maximum_absolute_local_residual_J_cm2=str(maximum_local),prefix_count=count,global_liquid_diagnostic=dict(fixed_limit_kg_m2='1e-12',maximum_absolute_prefix_residual_kg_m2=str(maximum_liquid_prefix),qualified=liquid_violations==0,violating_prefixes=liquid_violations,first_violation=first_liquid_violation,worst=worst_liquid,role='SEPARATE_ORIGINAL_SOURCE_DIAGNOSTIC_NOT_A_NEW_WATER_PRODUCTION_QUALIFICATION'),prefixes=prefixes if keep else None)\n  return dict(frames=count,")
 replace('reported_residual_used_as_closing_term=False)','reported_residual_used_as_closing_term=False,prefix106=extra)')
 a=original.decode().splitlines(keepends=True);b=s.splitlines(keepends=True);edits=[]
 for tag,i,j,k,l in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_opcodes():
  if tag!='equal':edits.append(dict(old_start=i,old_end=j,new_start=k,new_end=l,old=''.join(a[i:j]),new=''.join(b[k:l])))
 restored=list(b)
 for e in reversed(edits):assert ''.join(restored[e['new_start']:e['new_end']])==e['new'];restored[e['new_start']:e['new_end']]=e['old'].splitlines(keepends=True)
 assert ''.join(restored).encode()==original;generated=s.encode();compile(generated,'finite-canopy-prefix106','exec')
 return generated,dict(accepted_endpoint_observer=pin,accepted_observe_function_sha256=H(original),generated_observe_function_sha256=H(generated),complete_source_inverse=edits,old_physical_port_stock_material_and_continuity_definitions_literal=True,old_endpoint_result_unchanged_when_control_is_None=True,energy_limit_J_cm2='1e-9',liquid_prefix_diagnostic_limit_kg_m2='1e-12',precision_digits=100,model_executions=0,compiler_executions=0)

@lru_cache(maxsize=1)
def observer():
 body,_=render();namespace=dict(D=D,localcontext=localcontext,frames=frames,CONTROLS=CONTROLS);exec(body,namespace);return namespace['observe']

def audit(directory,control=None,keep=False):return observer()(directory,control,keep)
