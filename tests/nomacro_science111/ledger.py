"""Reversible all-prefix extension of the accepted E26 endpoint book."""
import json
from decimal import Decimal as D,localcontext
from functools import lru_cache
from app.soil_energy08.protocol import frames
from app.soil_energy24.render_original import transform,H
from tests.nomacro_energy26.reference import period_reader,read_events,native_state
CONTROLS=['initial-stock','omit-export','reverse-export','prefix-drift']

@lru_cache(maxsize=1)
def render():
 _,original,parent=period_reader()
 pairs=[
 ('def observe(directory,initial_native=None,final_native=None):','def observe(directory,initial_native=None,final_native=None,control=None):',1),
 (' with localcontext() as ctx:', ' assert control is None or control in CONTROLS\n with localcontext() as ctx:',1),
 ('  def apply_events(until):', '''  prefix_rows=[];maximum_prefix=D(0);maximum_local=D(0)
  def check_prefix(kind,time,stock):
   nonlocal maximum_prefix
   origin=initial+(D('1e-3') if control=='initial-stock' else D(0))
   value=stock-origin-net;maximum_prefix=max(maximum_prefix,abs(value))
   assert abs(value)<=D('1e-9'),('prefix111',control,kind,len(prefix_rows)+1,time,str(value),'maximum_local',str(maximum_local))
   prefix_rows.append(dict(kind=kind,time=time,complete_stock_J_cm2=str(stock),actual_external_sum_J_cm2=str(net),residual_J_cm2=str(value)))
  def apply_events(until):''',1),
 ('nonlocal event_index,previous_canopy,previous,final,storage_sum,net,event_heat','nonlocal event_index,previous_canopy,previous,final,storage_sum,net,event_heat,maximum_local',1),
 ("    independent=cl*ex(e['loss'])*t;net-=independent;event_heat+=independent;event_index+=1", """    independent=cl*ex(e['loss'])*t
    observed_external=-independent
    if control=='omit-export':observed_external=D(0)
    elif control=='reverse-export':observed_external=independent
    event_local=change-observed_external;maximum_local=max(maximum_local,abs(event_local))
    assert abs(event_local)<=D('1e-9'),('local-event111',control,event_index,str(event_local))
    net+=observed_external;event_heat+=independent;event_index+=1
    check_prefix('completed-liquid-export',e['time'],previous)""",1),
 ('   net+=external;count+=1', '''   if control=='prefix-drift':external+=D('5e-10')
   local=total1-total0-external;maximum_local=max(maximum_local,abs(local))
   assert abs(local)<=D('1e-9'),('local-step111',control,count,time,str(local))
   net+=external;count+=1
   check_prefix('thermal',time,total1)''',1),
 ('  return dict(completed_liquid_export_events=', "  return dict(prefix111=dict(status='ORIGINAL_E26_COMPLETE_DECLARED_ENERGY_EVERY_THERMAL_AND_EXPORT_PREFIX_PASS',prefix_count=len(prefix_rows),thermal_prefixes=count,completed_event_prefixes=event_index,maximum_absolute_prefix_residual_J_cm2=str(maximum_prefix),maximum_absolute_local_residual_J_cm2=str(maximum_local),fixed_prefix_and_local_gate_J_cm2='1e-9',precision_digits=100,reported_residual_used_as_closing_term=False,prefixes=prefix_rows),completed_liquid_export_events=",1)]
 body,inverse=transform(original,pairs,'Read-only fixed-origin energy after every actual E26 thermal and completed liquid-export event; original equations, endpoint/local/native guards and 100-digit constants remain literal. Controls alter interpretation only, never raw or models.')
 inverse['accepted_E26_endpoint_observer_inverse']=parent
 return body,inverse,original

def audit(directory,initial_native=None,final_native=None,control=None):
 body,_,_=render();namespace=dict(D=D,localcontext=localcontext,frames=frames,read_events=read_events,native_state=native_state,CONTROLS=CONTROLS)
 exec(compile(body,'science111-original-export-prefix-observer','exec'),namespace)
 return namespace['observe'](directory,initial_native=initial_native,final_native=final_native,control=control)
