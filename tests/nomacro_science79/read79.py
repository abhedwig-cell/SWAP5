"""Independent exact local/atmosphere balances and complete native77/SG63 read."""
import argparse,json,math,struct
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science75.read_cold75 import parse,binary64,quads,quad
from tests.nomacro_science79.build79 import scope,NEW,SELECTIONS
EL=F(1,10**5);ML=F(1,10**12)
def round_clock_binary64(value):
 """Integer nearest/ties-even rounding on the normal binary64 lattice."""
 assert value>0
 exponent=value.numerator.bit_length()-value.denominator.bit_length()
 if value<F(2)**exponent:exponent-=1
 assert -1022<=exponent<=1023 and F(2)**exponent<=value<F(2)**(exponent+1)
 scale=F(2)**(52-exponent);v=value*scale;n,rem=divmod(v.numerator,v.denominator)
 if 2*rem>v.denominator or (2*rem==v.denominator and n%2):n+=1
 return F(n)/scale

def clock_targets79(macro,substep,refinement,macro_dt):
 factor=F(macro-1)+F(substep,refinement)
 separate=round_clock_binary64(F(1,8)+round_clock_binary64(factor*macro_dt))
 contracted=round_clock_binary64(F(1,8)+factor*macro_dt)
 # Macro endpoints remain exact preregistered targets, without a ULP tolerance.
 return {separate} if substep==refinement else {separate,contracted}

def quad_ulp(words,at):
 exponent=(words[at+1]>>48)&32767;assert exponent!=32767
 return F(2)**((exponent if exponent else 1)-16383-112)
def native(body):
 w=struct.unpack('<'+'Q'*(len(body)//8),body);n=2;m=10+67*n
 assert w[:4]==(0x5335464556303738,1,n,m) and len(w)==4+m+3*n+27+25+9*n
 image=w[4:4+m];physical=binary64([f'{v:016x}' for v in w[4+m:4+m+3*n]])
 sg=w[4+m+3*n:];assert sg[:3]==(0x5335534745303633,1,n)
 pg=sg[27:];assert pg[:3]==(0x5335504745303632,1,n)
 val=lambda j:F(struct.unpack('<d',struct.pack('<Q',pg[j]))[0])
 assert sg[23:27]==(0,0,0,0),'Bare skin must have no stored mass or temperature'
 return w,image,physical,sg,pg,val
def physical(theta,temp,reference,head):
 with localcontext() as ctx:
  ctx.prec=100;dd=lambda v:D(v.numerator)/D(v.denominator)
  tr,ts,alpha,n,m=map(D.from_float,[.05,.45,2.,1.5,1/3]);rho,dz=map(D.from_float,[1000.,.1])
  retention=lambda psi:tr+(ts-tr)*(1+(-alpha*psi)**n)**(-m)
  th=dd(theta);t=dd(temp);ref=-(( (th-tr)/(ts-tr))**(-1/m)-1)**(1/n)/alpha
  g,tm,latent=map(D.from_float,[9.81,273.15,333580.]);threshold=g*tm*ref/latent
  psi=ref+latent/(g*(tm+threshold))*(t-threshold) if t<threshold else ref
  liquid=retention(psi);ice=th-liquid
  masses=[rho*dz*liquid,rho*dz*ice,D.from_float(1.2)*dz*(ts-th)]
  return dict(masses=list(map(F,masses)),liquid_from_actual_head=F(retention(dd(head)/100)),total_from_actual_reference=F(retention(dd(reference)/100)),frozen=t<threshold)
def main(directory,output):
 actor=scope();b=json.loads((directory/'BUILD.json').read_bytes());producer=b['actual_source']
 assert b['status']=='ACTUAL79_TEMPORAL_COLD_EVAPORATION_EXECUTED_INDEPENDENT_READ_PENDING'
 native_actor=b.get('native_actor',False)
 assert b['actual_compiles']==1 and b['actual_links']==1 and b['actual_model_processes']==20 and b['committed_intervals']==104 and b['short_original_coarse_model_replays']==0
 assert len(b['source_sha256'])==40 and len(b['reused_objects'])==39
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']=={p:H(v) for p,v in blobs(producer,b['source_sha256']).items()}
 assert H((directory/'temporal79.exe').read_bytes())==b['executable_sha256']
 for p,row in b['reused_objects'].items():
  name='object'+str(list(b['source_sha256']).index(p))+'.o'
  assert H((directory/name).read_bytes())==row['sha256']
 for event in b['events']:
  assert event['returncode']==0
  for stream in ['stdout','stderr']:
   body=(directory/(event['kind']+'.'+stream)).read_bytes();assert H(body)==event[stream+'_sha256']
   if stream=='stderr':assert not body
 maxima={};rows=[];counts=dict(committed_intervals=0,local_cells=0,cold_native_image_pairs=0,actual_one_Newton_water_refusals=0,actual_outer_heat_refusals=0,actual_active_gas_donor_refusals=0,exact_direct_retry_images=0,stale_refusals=0,forged_refusals=0)
 def limit(name,value,tolerance):
  value=abs(value);assert value<=tolerance,(name,float(value),float(tolerance));maxima[name]=max(maxima.get(name,F(0)),value)
 h=lambda phase,t:[F(4180)*t,F(2100)*t-F(333580),F(1005)*t][phase]
 for exposure,refinement,scenario in [(a,b,c) for a,b in SELECTIONS for c in ['frozen','mixed']]:
  stem=exposure+'-r'+str(refinement)+'-'+scenario
  hot=parse((directory/(stem+'_hot.stdout')).read_text());assert set(hot)==set(range(1,3*refinement+1))
  initial=hot[1];mass_initial=binary64(initial['CALORIC_M0']);t_initial=binary64(initial['T0'])
  origin_energy=[F(10000)*t_initial[j]+sum(mass_initial[3*j+p]*h(p,t_initial[j]) for p in range(3)) for j in range(2)]
  origin_water=[sum(mass_initial[3*j:3*j+2]) for j in range(2)];origin_gas=[mass_initial[3*j+2] for j in range(2)]
  for mode,steps in [('hot',list(range(1,3*refinement+1))),('cold2',list(range(refinement+1,2*refinement+1)))]:
   records=hot if mode=='hot' else parse((directory/(stem+'_cold2.stdout')).read_text());previous=None
   for step in steps:
    r=records[step];assert r['SCENARIO']==[scenario] and r['n']==2 and r['generation']==step-1 and r['STATUS'][:4]==['0','1','0','0']
    assert r['PARENT_DIAGNOSTIC'][:2]==['0','0'] and int(r['PARENT_DIAGNOSTIC'][2])>=1
    counts['committed_intervals']+=1;counts['local_cells']+=2
    d=directory/(stem+'-'+mode);before=(d/f'step{step}-before.bin').read_bytes();after=(d/f'step{step}-accepted.bin').read_bytes()
    if previous is not None:assert before==previous
    previous=after
    bw,bi,bp,bs,bc,bv=native(before);aw,ai,ap,as_,ac,av=native(after)
    assert bi==ai and bc[3]==step-1 and ac[3]==step
    def row(key,n):
     v=binary64(r[key]);assert len(v)==n;return v
    def qrow(key,n):
     v=quads(r[key]);assert len(v)==n;return v
    macro,substep,rr=map(int,r['MACRO_GRID']);assert rr==refinement and macro==(step-1)//refinement+1 and substep==(step-1)%refinement+1
    labels=[k for k in r if k.startswith('EXPOSURE_MODE')];assert len(labels)==1
    assert (labels[0]=='EXPOSURE_MODE' and r[labels[0]]==[exposure]) or (labels[0]=='EXPOSURE_MODE'+exposure and r[labels[0]]==[])
    macro_dt=row('MACRO_DT',1)[0];assert macro_dt==F(.001 if exposure=='short' else .01)
    target=row('TARGET_TIME',1)[0];allowed_targets=clock_targets79(macro,substep,refinement,macro_dt);assert target in allowed_targets
    clock_evaluation='STRICT_MACRO_ENDPOINT' if substep==refinement else 'ROUNDING_FORMS_AGREE' if len(allowed_targets)==1 else 'EXACT_SEPARATE_OR_CONTRACTED_ARITHMETIC'
    dt=row('DT',1)[0];assert dt>0 and dt==target-bv(4) and row('TIME0',1)==[bv(4)] and av(4)==target
    assert av(4)==F(float(bv(4))+float(dt))
    seconds=(av(4)-bv(4))*86400;assert qrow('ACTUAL_DURATION_SECONDS',1)==[seconds]
    t0=row('T0',2);t1=row('T1',2);th0=row('THETA0',2);th1=row('THETA1',2);wt1=row('WATER_THETA1',2)
    head0=row('HEAD0',2);head1=row('HEAD1',2);ref0=row('REFERENCE0',2);ref1=row('REFERENCE1',2);ice0=row('ICE0',2);ice1=row('ICE1',2)
    assert bp==head0+ref0+ice0 and ap==head1+ref1+ice1
    assert [bv(25+9*j) for j in range(2)]==t0 and [av(25+9*j) for j in range(2)]==t1
    assert [bv(27+9*j) for j in range(2)]==th0 and [av(27+9*j) for j in range(2)]==th1
    assert ice0[0]>0 and ice1[0]>0
    if scenario=='mixed':assert ice0[1]==ice1[1]==0 and t0[1]>0 and t1[1]>0
    else:assert ice0[1]>0 and ice1[1]>0 and max(t0+t1)<0
    face=row('FACE',3);assert face[0]<0 and face[2]==0 and face[1]!=0
    rate=row('EVAPORATION_RATE_CM_DAY',1)[0];assert rate==F([.1,.2,.05][macro-1])
    evaporated=row('ACTUAL_EVAPORATED_MASS',1)[0];assert evaporated==-face[0]
    limit('actual_top_evaporation_rate_product',face[0]+10*dt*rate,ML/16)
    km=row('KMEAN',3);grad=row('GRADIENT',1);limit('actual_native_face_product',face[1]-10*dt*km[1]*grad[0],ML/16)
    local=qrow('LOCAL_WATER',2);nr=qrow('NATIVE_LOCAL_WATER',2);representation=qrow('HYDRAULIC_THERMAL_INVENTORY_ERROR',2)
    for j in range(2):
     res=100*(wt1[j]-th0[j])-face[j]+face[j+1];assert res==local[j]
     limit('local_actual_Reference_water',res,ML);limit('native_vs_inventory_local_water',nr[j]-res,ML)
     assert representation[j]==100*(th1[j]-wt1[j]);limit('explicit_actual_hydraulic_thermal_inventory_representation',representation[j],ML/16)
    m0=row('CALORIC_M0',6);m1=row('CALORIC_M1',6);solid=row('CALORIC_SOLID',2);assert solid==[F(10000)]*2
    assert row('CALORIC_T0',2)==t0 and row('CALORIC_T1',2)==t1
    pf=row('CALORIC_FACE',9);sin=row('CALORIC_SOURCE_IN',6);sout=row('CALORIC_SOURCE_OUT',6);st=row('CALORIC_SOURCE_T',6);bt=row('CALORIC_BOUNDARY_T',6)
    conduction=row('CALORIC_CONDUCTION',3);heat=row('CALORIC_HEAT',2);assert heat==[F([500,-200,300][macro-1])*(1 if exposure=='short' else 10)/refinement]*2 and conduction[2]==0
    limit('actual_interior_conductance_law',conduction[1]-F(float(F(.02)*seconds))*(t1[0]-t1[1]),EL/1024)
    for j in range(3):assert pf[3*j:3*j+3]==[face[j],F(0),F(0)]
    flux=[face[0]*h(0,t1[0]),face[1]*h(0,t1[0] if face[1]>0 else t1[1]),F(0)]
    energies0=[];energies1=[];nets=[]
    for j in range(2):
     a=3*j;e0=solid[j]*t0[j]+sum(m0[a+p]*h(p,t0[j]) for p in range(3));e1=solid[j]*t1[j]+sum(m1[a+p]*h(p,t1[j]) for p in range(3))
     net=flux[j]-flux[j+1]+conduction[j]-conduction[j+1]+heat[j]+sum(sin[a+p]*h(p,st[a+p])-sout[a+p]*h(p,t1[j]) for p in range(3))
     energies0.append(e0);energies1.append(e1);nets.append(net)
     u0=binary64(r['cells'][j]['U0'])[0];u1=binary64(r['cells'][j]['U1'])[0];ln=binary64(r['cells'][j]['NET'])[0]
     limit('caloric_u0_rounding',u0-e0,EL/64);limit('caloric_u1_rounding',u1-e1,EL/64)
     # Literal62 bounds each incident advective and conductive face separately.
     # This selected N2 has exactly one nonzero incident face of each kind;
     # fixed boundary contacts and own-temperature source terms are shared.
     # Sum the measured primitive bounds and binary64 reporting roundoff.
     primitive=qrow('SKIN_INTERFACE',4)[3];limit('unchanged_primitive_interface_max',primitive,EL/1024)
     reporting=2*F(math.ulp(float(ln)))+sum(F(math.ulp(float(flux[k]))) for k in [j,j+1])
     limit('independent_full_local_interface_sum',ln-net,2*primitive+reporting)
     limit('local_complete_energy',e1-e0-net,EL)
     c0=[quad(bc,28+9*j+2*p) for p in range(3)];c1=[quad(ac,28+9*j+2*p) for p in range(3)]
     assert c1[0]-c0[0]==ln;limit('fixed_origin_local_cumulative_energy',e1-origin_energy[j]-c1[0],EL)
     for channel,mass0,mass1,transport,origin in [(1,sum(m0[a:a+2]),sum(m1[a:a+2]),face[j]-face[j+1],origin_water[j]),(2,m0[a+2],m1[a+2],sin[a+2]-sout[a+2],origin_gas[j])]:
      limit('local_phase_'+str(channel)+'_mass',mass1-mass0-transport,ML);limit('fixed_origin_local_phase_'+str(channel)+'_mass',mass1-origin-c1[channel],ML)
     for temp,theta,reference,head,ice,mm in [(t0[j],th0[j],ref0[j],head0[j],ice0[j],m0),(t1[j],th1[j],ref1[j],head1[j],ice1[j],m1)]:
      oracle=physical(theta,temp,reference,head)
      for p in range(3):limit('independent_piecewise_phase_'+str(p),oracle['masses'][p]-mm[a+p],ML/16)
      limit('independent_actual_liquid_head_reproduction',100*oracle['liquid_from_actual_head']-mm[a],ML/16)
      limit('independent_actual_reference_head_reproduction',100*(oracle['total_from_actual_reference']-theta),ML/16)
      limit('actual_hydraulic_phase_total_inventory',sum(mm[a:a+2])-100*theta,ML/16);limit('actual_phase_ice_inventory',mm[a+1]-100*ice,ML/16)
     assert sin[a]==sin[a+1]==sout[a]==sout[a+1]==0 and st[a+2]==F(-.02)
     expected_vent=F(float(F(1.2)*F(.1)*(th0[j]-th1[j])));assert sin[a+2]-sout[a+2]==expected_vent
    skin=row('SKIN_T',1)[0];forcing=row('ATMOSPHERE_FORCING',3);rates=row('ATMOSPHERE_RATES_W_M2',2)
    assert rates==[F([1.,2.,.5][macro-1]),F(310)] and forcing==[F(float(rates[0]*seconds)),F(float(rates[1]*seconds)),F(0)]
    terms=[(1-F(.2))*forcing[0],F(.95)*forcing[1],F(.95)*F(5.670374419e-8)*F(float(seconds))*(skin+F(27315,100))**4,F(float(5*seconds))*(forcing[2]-skin)]
    observed=qrow('ATMOSPHERE_PARTS',4)
    for actual,expected in zip(observed,terms):limit('independent_atmosphere_component',actual-expected,EL/1024)
    atmosphere=terms[0]+terms[1]-terms[2]+terms[3];limit('independent_atmosphere_total',qrow('ATMOSPHERE_HEAT',1)[0]-atmosphere,EL/1024)
    contact=qrow('SKIN_CONTACT',1)[0];assert contact==conduction[0]
    vapor=evaporated*(F(2501000)+F(1819)*skin)
    latent_conversion=vapor+flux[0];assert vapor>0 and latent_conversion>0
    limit('independent_skin_contact_law',contact-2*seconds*(skin-t1[0]),EL/1024)
    limit('independent_empty_skin_vapor_liquid_closure',atmosphere-contact-vapor-flux[0],EL/1024)
    # Omitting vapor or its latent offset must fail the same physical EL.
    assert abs(atmosphere-contact-flux[0])>EL and evaporated*2501000>EL
    assert row('SURFACE_MASS',3)==[F(0)]*3 and r['SURFACE_T_AVAILABLE']==['F']
    for value in qrow('SKIN_INTERFACE',4):limit('actual_skin_interface',value,EL/1024)
    actual_ext=qrow('GLOBAL_EXTERIOR1',3);old_ext=qrow('GLOBAL_EXTERIOR0',3);origins=qrow('GLOBAL_ORIGINS',3)
    assert actual_ext==[quad(as_,17+2*p) for p in range(3)] and origins==[quad(as_,11+2*p) for p in range(3)]
    assert old_ext==[quad(bs,17+2*p) for p in range(3)]
    limit('independent_global_initial_energy',origins[0]-sum(origin_energy),EL/64)
    limit('independent_global_initial_water',origins[1]-sum(origin_water),ML/16);limit('independent_global_initial_gas',origins[2]-sum(origin_gas),ML/16)
    exterior=sum(nets)-contact-flux[0]+atmosphere-vapor;increments=qrow('GLOBAL_INCREMENT',3)
    limit('independent_full_exterior_energy',increments[0]-exterior,EL/64);assert increments[1]==face[0]
    limit('independent_full_exterior_gas',increments[2]-sum(sin[2::3])+sum(sout[2::3]),ML/16)
    for p in range(3):limit('native_quad_integral_roundoff_channel_'+str(p),actual_ext[p]-old_ext[p]-increments[p],quad_ulp(as_,17+2*p))
    limit('column_complete_interval_energy',sum(energies1)-sum(energies0)-exterior,EL)
    limit('fixed_origin_global_complete_energy',sum(energies1)-origins[0]-actual_ext[0],EL)
    limit('fixed_origin_global_water',sum(m1[a]+m1[a+1] for a in [0,3])-origins[1]-actual_ext[1],ML)
    limit('fixed_origin_global_gas',sum(m1[2::3])-origins[2]-actual_ext[2],ML)
    assert r['STALE_AND_FORGED_REFUSALS']==['1','3'];counts['stale_refusals']+=1;counts['forged_refusals']+=3
    if mode=='cold2':
     for kind in ['before','accepted']:assert (d/f'step{step}-{kind}.bin').read_bytes()==(directory/(stem+'-hot')/f'step{step}-{kind}.bin').read_bytes();counts['cold_native_image_pairs']+=1
    liquid_capacity=row('LIQUID_CAPACITY_END',2);reference_capacity=row('REFERENCE_CAPACITY_END',2)
    assert min(liquid_capacity+reference_capacity)>0
    rows.append(dict(exposure=exposure,refinement=refinement,macro=macro,substep=substep,actual_time=float(av(4)),exact_clock_evaluation=clock_evaluation,soil_temperature_C=list(map(float,t1)),liquid_pressure_head_cm=list(map(float,head1)),reference_total_water_head_cm=list(map(float,ref1)),total_theta=list(map(float,th1)),ice_theta=list(map(float,ice1)),liquid_capacity_per_cm=list(map(float,liquid_capacity)),reference_capacity_per_cm=list(map(float,reference_capacity)),atmosphere_shortwave_J_m2=float(forcing[0]),atmosphere_longwave_down_J_m2=float(forcing[1]),declared_heat_J_m2_per_cell=list(map(float,heat)),scenario=scenario,mode=mode,step=step,before_sha256=H(before),accepted_sha256=H(after),actual_interior_liquid_face_kg_m2=float(face[1]),actual_evaporated_mass_kg_m2=float(evaporated),vapor_enthalpy_J_m2=float(vapor),liquid_top_advective_J_m2=float(flux[0]),atmosphere_heat_J_m2=float(atmosphere),skin_temperature_C=float(skin),global_exterior_J_m2=float(exterior)))
 assert counts==dict(committed_intervals=104,local_cells=208,cold_native_image_pairs=52,actual_one_Newton_water_refusals=0,actual_outer_heat_refusals=0,actual_active_gas_donor_refusals=0,exact_direct_retry_images=0,stale_refusals=104,forged_refusals=312)
 result=dict(status='BOUNDED79_NEW_TEMPORAL_SUBINTERVALS_COMPLETE_LOCAL_GLOBAL_ENERGY_AND_COLD_READ_PASS',actual_reader=actor,actual_producer=producer,optimization=b['optimization'],counts=counts,maxima={k:float(v) for k,v in maxima.items()},rows=rows,bounded_cold_bare_atmosphere_actual_water_energy_qualified=True,unchanged78_inner_refusal_qualification_reused_as_data_only=True,bounded_own_new_grid_process_cold_stale_forged_qualified=True,all_original_energy_and_mass_limits_unchanged=True,original_first_O0_O2_radiation_unit_failures_still_failure=True,original78_O0_nonfinite_guard_SIGFPE_still_failure=True,original79_Ubuntu_O2_clock_assertion_job_still_failure=True,clock_oracle_uses_exact_integer_rounding_no_ULP_tolerance=True,new_nonfinite_rate_duplicate_owner_negative_rate_refusals=0,short_original_coarse_model_replays=0,current_temporal_trend_qualified=False,absolute_continuum_accuracy_certified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',bounded_actual_liquid_evaporation_cold_coupling_qualified=True,actual_original_frozen_material_transport_qualified=False,production_B1_heat_defect_established=False,universal_private_rollback_qualified=False,runtime_robustness_qualified=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 result['native_actor']=native_actor
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
