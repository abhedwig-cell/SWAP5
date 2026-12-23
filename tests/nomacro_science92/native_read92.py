"""Independent per-cell/fixed-origin balances and measured temporal self differences."""
import argparse,json,math,sys
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science75.read_cold75 import parse,binary64,quads
from tests.nomacro_science89 import read_leaf89 as leaf
from tests.nomacro_science90.read_joint90 import joint_native,EL,ML
from tests.nomacro_science92.native_balance92 import joint_balance92
from tests.nomacro_science92.native_scope92 import scope
def read(directory,output=None):
 actor,sel=scope();original=leaf.inventory(directory);b=json.loads((directory/'BUILD.json').read_bytes());producer=b['actual_source']
 original_glob_refusal=False
 assert b['native_actor'] and b['all45_objects_fresh_current_compiler'] and not b['historical_compiler_product_ABI_reuse'] and b['reused_objects']=={}
 assert b['status']=='NATIVE92_FRESH45_DYADIC_TEMPORAL_JOINT_ENERGY_TRAJECTORIES_EXECUTED_INDEPENDENT_READ_PENDING' and b['committed_intervals']==186
 assert b['actual_compiles']==45 and b['actual_links']==1 and b['actual_model_processes']==10
 assert b['source_sha256']==sel['source_sha256']=={p:H(v) for p,v in blobs(producer,sel['source_sha256']).items()}
 assert b['literal_reader_dependency_sha256']==sel['literal_reader_dependency_sha256'] and H((directory/'temporal_joint92.exe').read_bytes())==b['executable_sha256']
 assert [e['kind'] for e in b['events']]==['compile_'+str(j) for j in range(45)]+['link']+[sc+'-r'+str(r) for sc in sel['scenarios'] for r in sel['refinements']]
 for e in b['events']:
  assert e['returncode']==0
  for stream in ['stdout','stderr']:assert H((directory/(e['kind']+'.'+stream)).read_bytes())==e[stream+'_sha256']
  assert not (directory/(e['kind']+'.stderr')).read_bytes()
 assert b['flags']==sel['original_native90_flags']['contexts'][b['input_context']]['flags']
 assert set(b['compiled_objects'])==set(sel['source_sha256']) and b['compiler_identity_queries']
 for j,(path,row) in enumerate(b['compiled_objects'].items()):
  assert row['file']=='object'+str(j)+'.o' and H((directory/row['file']).read_bytes())==row['sha256']
  cmd=b['events'][j]['command'];assert cmd[-3].replace(chr(92),'/').endswith('/'+path) and cmd[-2]=='-o' and cmd[-1].replace(chr(92),'/').endswith('/'+row['file'])
 for name,sha in b['fresh_modules'].items():assert H((directory/name).read_bytes())==sha
 for query in b['compiler_identity_queries']:assert query['returncode']==0 and H(query['stdout'].encode())==query['stdout_sha256'] and H(query['stderr'].encode())==query['stderr_sha256']
 maxima={};rows=[];ends={};initials={};counts=dict(committed_intervals=0,local_cells=0,exact_forward_clock_intervals=0,actual_original_or_separate_baseline_periods_repeated=0)
 for scenario in sel['scenarios']:
  initial=None
  for refinement in sel['refinements']:
   label=scenario+'-r'+str(refinement);folder=directory/label;records=parse((directory/(label+'.stdout')).read_text());nsteps=3*refinement;dt=F(1,1024*refinement)
   assert set(records)==set(range(1,nsteps+1)) and records[nsteps]['ACTUAL92_PROCESS_COUNTS']==[str(nsteps),'0','0',str(nsteps)] and records[nsteps]['BOUNDED92_TEMPORAL_JOINT_RESEARCH_NO_WHOLE_CROP_OR_SWAP_CLAIM']==[]
   cumulative={};previous=None;ends[label]={};forcing_totals={p:dict(heat=F(0),shortwave=F(0),longwave=F(0),leafQ=F(0),leafH=F(0),seconds=F(0)) for p in [1,2,3]}
   for step in range(1,nsteps+1):
    row=records[step];period=(step-1)//refinement+1
    assert row['n']==2 and row['generation']==step-1 and row['SCENARIO']==[scenario] and row['REFINEMENT_AND_PERIOD']==[str(refinement),str(period)] and row['STATUS'][:4]==['0','1','0','0']
    assert row['ACTUAL92_JOINT_TRIAL_START']==[str(step),'BASELINE'] and row['ACTUAL_SAME_SOLVE_ROOT_POINT_BINDING_REFUSALS']==['0']
    before=(folder/f'step{step}-before.bin').read_bytes();after=(folder/f'step{step}-accepted.bin').read_bytes();a,z=joint_native(before),joint_native(after)
    if previous is not None:assert before==previous
    previous=after
    if step==1:
     if initial is None:initial=before
     else:assert before==initial,'Refinement changed initial complete state'
    assert a['soil']==(folder/f'step{step}-soil-before.bin').read_bytes() and z['soil']==(folder/f'step{step}-soil-accepted.bin').read_bytes()
    bw,bi,bp,bs,bc,bv=a['soil_parts'];aw,ai,ap,as_,ac,av=z['soil_parts'];assert bi==ai and bc[3]==step-1 and ac[3]==step and a['generation']==step-1 and z['generation']==step
    assert binary64(row['DT'])==[dt] and bv(4)==F(1,8)+(step-1)*dt and av(4)==F(1,8)+step*dt
    seconds=86400*dt;assert quads(row['ACTUAL_DURATION_SECONDS'])==[seconds]
    assert binary64(row['HEAD0'])+binary64(row['REFERENCE0'])+binary64(row['ICE0'])==bp and binary64(row['HEAD1'])+binary64(row['REFERENCE1'])+binary64(row['ICE1'])==ap
    t0,t1=binary64(row['T0']),binary64(row['T1']);th0,th1=binary64(row['THETA0']),binary64(row['THETA1'])
    assert t0==[bv(25+9*j) for j in range(2)] and t1==[av(25+9*j) for j in range(2)] and th0==[bv(27+9*j) for j in range(2)] and th1==[av(27+9*j) for j in range(2)]
    assert t1==binary64(row['CALORIC_T1'])
    root=binary64(row['ACTUAL_ROOT_SINK_MASS']);assert root==binary64(row['CALORIC_SOURCE_OUT'])[0::3] and all(x>0 for x in root)
    hydraulic_theta=binary64(row['WATER_THETA1']);faces=binary64(row['FACE']);actual_local=quads(row['LOCAL_WATER']);native_local=quads(row['NATIVE_LOCAL_WATER']);representation=quads(row['HYDRAULIC_THERMAL_INVENTORY_ERROR'])
    for j in range(2):
     residual=100*(hydraulic_theta[j]-th0[j])-faces[j]+faces[j+1]+root[j]
     assert residual==actual_local[j] and representation[j]==100*(th1[j]-hydraulic_theta[j])
     leaf.limit(maxima,'local_actual_reference_hydraulic_water_kg_m2',residual,ML)
     leaf.limit(maxima,'native_vs_inventory_local_hydraulic_water_kg_m2',native_local[j]-residual,ML)
     leaf.limit(maxima,'explicit_actual_hydraulic_thermal_inventory_representation_kg_m2',representation[j],ML/16)
    assert binary64(row['ROOT_REQUEST_RATE'])==binary64(row['NATIVE_ROOT_PROVIDER_RATE'])==[F(.001),F(.002)]
    for j in range(2):leaf.limit(maxima,'actual_root_rate_duration_binding_kg_m2',root[j]-10*dt*[F(.001),F(.002)][j],ML/16)
    assert binary64(row['RAIN_POND_EVAPORATION_RATES_CM_DAY'])==[F([.1,100,.1][period-1]),F([.0001,.0002,.0001][period-1])]
    assert binary64(row['ACTUAL_SURFACE_NATIVE'])[0]==dt
    case=dict(binding=dict(step=step,period=period,refinement=refinement),row=row,before=a['soil'],after=z['soil'],bw=bw,bi=bi,bp=bp,bs=bs,bc=bc,bv=bv,aw=aw,ai=ai,ap=ap,as_=as_,ac=ac,av=av,root=root,temp=t1)
    req=leaf.request((folder/f'step{step}-leaf-request.bin').read_bytes());res=leaf.result((folder/f'step{step}-leaf-result.bin').read_bytes());q,hair,ta=leaf.rational(req['scalar'])[:3]
    assert [q,hair,ta]==[F(.1)/refinement,F(.01)/refinement,F(15)] and leaf.rational(req['donor'])==t1
    r=joint_balance92(case,req,res,before,after,cumulative)
    for key,value in r['maxima'].items():maxima[key]=max(maxima.get(key,F(0)),value)
    totals=forcing_totals[period];totals['heat']+=binary64(row['CALORIC_HEAT'])[0];totals['shortwave']+=binary64(row['ATMOSPHERE_FORCING'])[0];totals['longwave']+=binary64(row['ATMOSPHERE_FORCING'])[1];totals['leafQ']+=q;totals['leafH']+=hair;totals['seconds']+=seconds
    if step%refinement==0:
     ends[label][period]=dict(soil_head_cm=binary64(row['HEAD1']),soil_temperature_C=t1,soil_liquid_kg_m2=binary64(row['CALORIC_M1'])[0::3],soil_ice_kg_m2=binary64(row['CALORIC_M1'])[1::3],skin_mass_kg_m2=[leaf.rational(list(as_[24:27]))[0]],skin_temperature_C=[leaf.rational(list(as_[24:27]))[2]],algebraic_leaf_temperature_C=[z['temperature']],true_exterior_energy_J_m2=[cumulative['energy']],true_exterior_water_kg_m2=[cumulative['water']])
    counts['committed_intervals']+=1;counts['local_cells']+=2;counts['exact_forward_clock_intervals']+=1
    rows.append(dict(scenario=scenario,refinement=refinement,step=step,period=period,before_sha256=H(before),accepted_sha256=H(after),actual_end_time_day=float(av(4)),complete_fixed_origin_energy_residual_max_J_m2=float(r['maxima']['complete_fixed_origin_soil_skin_leaf_energy_J_m2'])))
   for period,totals in forcing_totals.items():
    assert totals==dict(heat=F([500,-200,300][period-1]),shortwave=F([1,2,.5][period-1])*F(86400,1024),longwave=310*F(86400,1024),leafQ=F(.1),leafH=F(.01),seconds=F(86400,1024)),'Refinement changed integrated exterior forcing'
  initials[scenario]=H(initial)
 assert counts['committed_intervals']==186 and counts['local_cells']==372 and counts['exact_forward_clock_intervals']==186
 differences=[]
 for scenario in sel['scenarios']:
  for period in [1,2,3]:
   keys=ends[scenario+'-r1'][period]
   for key in keys:
    errors=[]
    for coarse,fine in [(1,2),(2,4),(4,8),(8,16)]:
     a,c=ends[scenario+'-r'+str(coarse)][period][key],ends[scenario+'-r'+str(fine)][period][key];errors.append(max(abs(x-y) for x,y in zip(a,c)))
    ratios=[float(a/b) if b else None for a,b in zip(errors,errors[1:])];orders=[math.log2(x) if x and x>0 else None for x in ratios]
    differences.append(dict(scenario=scenario,period=period,quantity=key,adjacent_grid_max_differences=list(map(float,errors)),difference_ratios=ratios,observed_self_difference_orders=orders,strictly_decreasing_nonzero_differences=all(a>b>0 for a,b in zip(errors,errors[1:]))))
 assert original==leaf.inventory(directory) and actor==scope()[0]
 r=dict(native_actor=True,input_context=b['input_context'],actual_original_compiler_sha256=b['compiler_sha256'],all45_objects_fresh_current_compiler=True,historical_compiler_product_ABI_reuse=False,status='BOUNDED_NATIVE92_FRESH45_EVERY_CELL_FULL_FIXED_ORIGIN_ENERGY_READ_PASS_TEMPORAL_SELF_DIFFERENCES_MEASURED',actual_reader=actor,actual_producer=producer,optimization=b['optimization'],source_sha256=b['source_sha256'],counts=counts,maxima={k:float(v) for k,v in maxima.items()},initial_complete_image_sha256=initials,rows=rows,coarse_endpoint_values={label:{str(p):{k:list(map(float,v)) for k,v in row.items()} for p,row in periods.items()} for label,periods in ends.items()},temporal_self_difference_observations=differences,original_producer_final_glob_counter_assertion_failure_preserved=original_glob_refusal,original_producer_harness_outcome='FAILED_AFTER_8_SUCCESSFUL_MODEL_PROCESSES_DOUBLE_COUNTED_SOIL_SUBIMAGES_AS_INTERVALS' if original_glob_refusal else 'SUCCESS',original_BUILD_and_model_bytes_unchanged=True,all_refinements_same_actual_integrated_exterior_forcing=True,energy_and_mass_limits_unchanged=True,absolute_temporal_or_continuum_accuracy_certified=False,universal_convergence_order_qualified=False,old79_short11_long9_failures_promoted=False,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,B1_patch_selected=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 if output is not None:assert not output.resolve().is_relative_to(directory.resolve());output.write_text(json.dumps(r,indent=2)+'\n')
 print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.directory.resolve(),a.output.resolve())
