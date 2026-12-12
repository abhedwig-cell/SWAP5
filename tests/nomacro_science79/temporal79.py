"""Read equal-clock endpoints, doses and conservative fieldwise resolution floors."""
import argparse,json,math,sys
from pathlib import Path
from fractions import Fraction as F
from tests.nomacro_science71.git_bytes import RetainedArchive,H,git
from tests.nomacro_science79.build79 import scope,LOCAL78,SELECTIONS
from tests.nomacro_science79.native_cache79 import OriginalNative78Cache
from tests.nomacro_science78.read78 import native,binary64,parse
EL=F(1,10**5);ML=F(1,10**12)
FIELDS=['soil_temperature_C','liquid_pressure_head_cm','reference_total_water_head_cm','total_theta','ice_theta','skin_temperature_C']

def capacity(head):
 assert head<0
 alpha=.02;n=1.5;m=1/3;x=abs(alpha*head)
 value=(.45-.05)*(n*m*alpha)*x**(n-1)/(1+x**n)**(m+1);assert value>0 and math.isfinite(value)
 return value

def main(directory,balance_file,output):
 actor=scope();report=json.loads(balance_file.read_bytes());b=json.loads((directory/'BUILD.json').read_bytes())
 assert report['actual_reader']==actor and report['actual_producer']==b['actual_source'] and report['counts']['committed_intervals']==104
 assert report['compiler_executions']==report['model_executions']==report['short_original_coarse_model_replays']==0
 opt=b['optimization']
 if b.get('native_actor',False):
  old=OriginalNative78Cache(opt,b['retained_native78_provider']['original_artifact']);coarse_pin=old.pin;root_prefix=''
 else:old=RetainedArchive(LOCAL78);coarse_pin=LOCAL78;root_prefix='local-'+opt+'/'
 endpoints={};doses=[];initials={}
 for exposure,r,case in [(a,b,c) for a,b in SELECTIONS for c in ['frozen','mixed']]:
  stem=exposure+'-r'+str(r)+'-'+case;hot=parse((directory/(stem+'_hot.stdout')).read_text())
  initial=(directory/(stem+'-hot')/'step1-before.bin').read_bytes();initials[(exposure,r,case)]=initial
  original_initial=old.read(root_prefix+case+'-hot/step1-before.bin');assert initial==original_initial,'Literal78 material, phase/head and native seed must be unchanged'
  rows=[v for v in report['rows'] if v['exposure']==exposure and v['refinement']==r and v['scenario']==case and v['mode']=='hot'];assert len(rows)==3*r
  for macro in [1,2,3]:
   selected=[v for v in rows if v['macro']==macro];assert len(selected)==r;last=selected[-1];assert last['substep']==r
   endpoints[(exposure,r,case,macro)]=last
   records=[hot[k] for k in range((macro-1)*r+1,macro*r+1)]
   heat=[sum(F(v['declared_heat_J_m2_per_cell'][j]) for v in selected) for j in range(2)]
   expected_heat=F([500,-200,300][macro-1])*(1 if exposure=='short' else 10);assert heat==[expected_heat]*2
   start=F(.125+(macro-1)*(.001 if exposure=='short' else .01));end=F(.125+macro*(.001 if exposure=='short' else .01));seconds=(end-start)*86400
   rad=[]
   for channel,rate in [('atmosphere_shortwave_J_m2',F([1.,2.,.5][macro-1])),('atmosphere_longwave_down_J_m2',F(310))]:
    actual=sum(F(v[channel]) for v in selected);rounding=sum(F(math.ulp(v[channel])) for v in selected)
    assert abs(actual-rate*seconds)<=rounding
    rad.append(dict(channel=channel,actual_J_m2=float(actual),ideal_J_m2=float(rate*seconds),roundoff_J_m2=float(actual-rate*seconds),binary64_roundoff_bound_J_m2=float(rounding)))
   evaporation=sum(F(v['actual_evaporated_mass_kg_m2']) for v in selected);ideal=10*F([.1,.2,.05][macro-1])*(end-start);assert abs(evaporation-ideal)<=ML
   doses.append(dict(exposure=exposure,refinement=r,scenario=case,macro=macro,heat_exact_J_m2_per_cell=list(map(float,heat)),radiation=rad,evaporation_kg_m2=float(evaporation),ideal_evaporation_kg_m2=float(ideal),evaporation_roundoff_kg_m2=float(evaporation-ideal),all_original_limits_unchanged=True))
 for case in ['frozen','mixed']:
  prefix=root_prefix+case;records=parse(old.read(prefix+'_hot.stdout').decode())
  for macro in [1,2,3]:
   row=records[macro];body=old.read(prefix+'-hot/step'+str(macro)+'-accepted.bin');*_,val=native(body);head=binary64(row['HEAD1']);ref=binary64(row['REFERENCE1'])
   endpoints[('short',1,case,macro)]=dict(actual_time=float(val(4)),soil_temperature_C=list(map(float,binary64(row['T1']))),liquid_pressure_head_cm=list(map(float,head)),reference_total_water_head_cm=list(map(float,ref)),total_theta=list(map(float,binary64(row['THETA1']))),ice_theta=list(map(float,binary64(row['ICE1']))),skin_temperature_C=float(binary64(row['SKIN_T'])[0]),liquid_capacity_per_cm=[capacity(float(x)) for x in head],reference_capacity_per_cm=[capacity(float(x)) for x in ref],accepted_sha256=H(body),original_coarse78_data=coarse_pin['data'],original_HTTP_member=coarse_pin.get('original_HTTP_member'),original_coarse78_member=prefix+'-hot/step'+str(macro)+'-accepted.bin')
 trends=[]
 for exposure in ['short','long']:
  for case in ['frozen','mixed']:
   for macro in [1,2,3]:
    rs=[endpoints[(exposure,r,case,macro)] for r in [1,2,4]];times=[r['actual_time'] for r in rs];assert times[0]==times[1]==times[2]
    for field in FIELDS:
     values=[[F(x)] if not isinstance(x,list) else list(map(F,x)) for x in [r[field] for r in rs]];cells=[]
     for j in range(len(values[0])):
      v=[x[j] for x in values];d12=abs(v[0]-v[1]);d24=abs(v[1]-v[2]);machine=32*max(F(math.ulp(float(x))) for x in v)
      if field=='soil_temperature_C':budget=EL/10000
      elif field=='total_theta':budget=ML/100
      elif field=='ice_theta':budget=max(ML/100,EL/(333580*100))
      elif field.endswith('pressure_head_cm') or field=='reference_total_water_head_cm':
       key='liquid_capacity_per_cm' if field=='liquid_pressure_head_cm' else 'reference_capacity_per_cm';budget=max(ML/(100*F(r[key][j])) for r in rs)
      else:
       seconds=(F(times[0])-F(.125+(macro-1)*(.001 if exposure=='short' else .01)))*86400;budget=EL/(7*seconds)
      floor=max(machine,budget);ratio=d12/d24 if d24 else None;resolved=d24>8*floor
      status='NOT_RESOLVED' if not resolved else 'RESOLVED_EMPIRICAL_FIRST_ORDER' if F(7,4)<=ratio<=F(9,4) else 'RESOLVED_OUTSIDE_PREREGISTERED_FIRST_ORDER_WINDOW'
      cells.append(dict(cell=j+1,coarse=float(v[0]),medium=float(v[1]),fine=float(v[2]),coarse_difference=float(d12),fine_difference=float(d24),resolution_floor=float(floor),fine_over_floor=float(d24/floor),ratio=float(ratio) if ratio is not None else None,status=status))
     coarse=max(c['coarse_difference'] for c in cells);fine=max(c['fine_difference'] for c in cells);floor=max(c['resolution_floor'] for c in cells);ratio=coarse/fine if fine else None;resolved=fine>8*floor
     status='NOT_RESOLVED' if not resolved else 'RESOLVED_EMPIRICAL_FIRST_ORDER' if 1.75<=ratio<=2.25 else 'RESOLVED_OUTSIDE_PREREGISTERED_FIRST_ORDER_WINDOW'
     trends.append(dict(exposure=exposure,scenario=case,macro=macro,actual_equal_time=times[0],field=field,cells=cells,max_norm_coarse_difference=coarse,max_norm_fine_difference=fine,max_resolution_floor=floor,max_norm_ratio=ratio,max_norm_status=status,all_cells_resolved_first_order=all(c['status']=='RESOLVED_EMPIRICAL_FIRST_ORDER' for c in cells)))
 assert len(trends)==72
 result=dict(status='TEMPORAL79_EQUAL_CLOCK_ENDPOINTS_AND_FORCING_DOSES_READ',actual_reader=actor,actual_producer=b['actual_source'],optimization=opt,prior_coarse78_data=coarse_pin,original_coarse_endpoints_read=6,original_coarse_model_replays=0,new_subinterval_balance_report_sha256=H(balance_file.read_bytes()),trends=trends,doses=doses,empirical_max_norm_first_order_all_short_fields=all(r['max_norm_status']=='RESOLVED_EMPIRICAL_FIRST_ORDER' for r in trends if r['exposure']=='short'),empirical_max_norm_first_order_all_long_fields=all(r['max_norm_status']=='RESOLVED_EMPIRICAL_FIRST_ORDER' for r in trends if r['exposure']=='long'),every_unresolved_field_preserved=True,absolute_continuum_accuracy_certified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n')
 from collections import Counter
 print(json.dumps(dict(status=result['status'],optimization=opt,endpoint_field_checks=len(trends),statuses={e:dict(Counter(r['max_norm_status'] for r in trends if r['exposure']==e)) for e in ['short','long']},compiler_executions=0,model_executions=0)))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--balance-report',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.balance_report.resolve(),a.output.resolve())
