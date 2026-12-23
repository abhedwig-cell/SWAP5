"""Independent exact mixed liquid/ice stock, retention, local and fixed-origin energy read."""
import argparse,json,math,struct
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science75.read_cold75 import parse as strict_parse,binary64,quads,quad
from tests.nomacro_science85.build_persistent85 import scope,R
EL=F(1,10**5);ML=F(1,10**12)

def parse(text):
 # The literal pilot carrier prints a mass-preview trace on every successful
 # trial, including the actual hot2 direct retry. Preserve that second trace
 # under an explicit key; reject unequal, extra or out-of-context duplicates.
 lines=[];seen={};retry_seen=set();after_heat=False;after_gas=False
 for line in text.splitlines():
  words=line.split();assert words
  if words[0]=='STEP':seen={};retry_seen=set();after_heat=False;after_gas=False
  if words[0]=='ACTUAL_HEAT_REFUSAL_CALL_COUNTS':after_heat=True
  if words[0] in ['ACTUAL_GAS_REFUSAL_CALL_COUNTS','INCOMING_GAS_DONOR_REFUSAL_NOT_SELECTED_INACTIVE']:after_gas=True
  key=words[0]
  if key.startswith('MELT_ITERATION_'):
   if key in seen:
    assert after_heat and after_gas and key not in retry_seen and words==seen[key],('unexpected retry trace',key)
    retry_seen.add(key);words[0]='ACTUAL_RETRY_'+key;line=' '.join(words)
   else:seen[key]=words
  lines.append(line)
 return strict_parse('\n'.join(lines))
def quad_ulp(words,at):
 exponent=(words[at+1]>>48)&32767;assert exponent!=32767
 return F(2)**((exponent if exponent else 1)-16383-112)
def native(body):
 w=struct.unpack('<'+'Q'*(len(body)//8),body);n=2;m=14+67*n
 assert w[:4]==(0x5335465254303835,1,n,m) and len(w)==4+m+3*n+27+25+9*n
 image=w[4:4+m];physical=binary64([f'{v:016x}' for v in w[4+m:4+m+3*n]])
 sg=w[4+m+3*n:];assert sg[:3]==(0x5335534745303633,1,n)
 pg=sg[27:];assert pg[:3]==(0x5335504745303632,1,n)
 val=lambda j:F(struct.unpack('<d',struct.pack('<Q',pg[j]))[0])
 skin=binary64([f'{v:016x}' for v in sg[24:27]])
 assert sg[23]==1 and skin[0]>=0 and skin[1]>0 and skin[2]<=0
 assert skin[0]==0 or skin[2]==0
 assert binary64([f'{image[-13]:016x}'])==[F(.001)]
 assert binary64([f'{v:016x}' for v in image[-4:]])==[F(0),F(10),F(-1),F(1)]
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
 assert b['status']=='LOCAL85_PERSISTENT_FROZEN_ROOT_RETENTION_AND_COOLING_EXECUTED_INDEPENDENT_READ_PENDING'
 native_actor=b.get('native_actor',False)
 if native_actor:assert producer==actor
 else:assert producer in ['1f4f146a55abfbd6bfaa1cfde926f30d3df8961e','68979d71dde8b94019c2d63e1a3b39169369d1e9']
 assert b['actual_compiles']==2 and b['actual_links']==1 and b['actual_model_processes']==2 and b['committed_intervals']==3
 assert len(b['source_sha256'])==40 and len(b['reused_objects'])==38
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']=={p:H(v) for p,v in blobs(producer,b['source_sha256']).items()}
 assert H((directory/'phase_root85.exe').read_bytes())==b['executable_sha256']
 for p,row in b['reused_objects'].items():
  name='object'+str(list(b['source_sha256']).index(p))+'.o'
  assert H((directory/name).read_bytes())==row['sha256']
 for event in b['events']:
  assert event['returncode']==0
  for stream in ['stdout','stderr']:
   body=(directory/(event['kind']+'.'+stream)).read_bytes();assert H(body)==event[stream+'_sha256']
   if stream=='stderr':assert not body
 maxima={};rows=[];gas_roles=[];counts=dict(committed_intervals=0,local_cells=0,cold_native_image_pairs=0,actual_one_Newton_water_refusals=0,actual_outer_heat_refusals=0,actual_active_gas_donor_refusals=0,exact_direct_retry_images=0,stale_refusals=0,forged_refusals=0)
 def limit(name,value,tolerance):
  value=abs(value);assert value<=tolerance,(name,float(value),float(tolerance));maxima[name]=max(maxima.get(name,F(0)),value)
 h=lambda phase,t:[F(4180)*t,F(2100)*t-F(333580),F(1005)*t][phase]
 for scenario in ['frozen']:
  hot=parse((directory/(scenario+'_hot.stdout')).read_text());assert set(hot)=={1,2}
  initial=hot[1];mass_initial=binary64(initial['CALORIC_M0']);t_initial=binary64(initial['T0'])
  origin_energy=[F(10000)*t_initial[j]+sum(mass_initial[3*j+p]*h(p,t_initial[j]) for p in range(3)) for j in range(2)]
  origin_water=[sum(mass_initial[3*j:3*j+2]) for j in range(2)];origin_gas=[mass_initial[3*j+2] for j in range(2)]
  initial_skin=binary64(initial['SURFACE0']);assert initial_skin==[F(0),F(10),F(-1)]
  surface_stock=lambda v:v[0]*4180*v[2]+v[1]*(2100*v[2]-333580)
  origin_skin_energy=surface_stock(initial_skin);origin_skin_water=initial_skin[1]
  for mode,steps in [('hot',[1,2]),('cold2',[2])]:
   records=hot if mode=='hot' else parse((directory/(scenario+'_cold2.stdout')).read_text());previous=None
   for step in steps:
    r=records[step];assert r['SCENARIO']==[scenario] and r['n']==2 and r['generation']==step-1 and r['STATUS'][:4]==['0','1','0','0']
    assert r['PARENT_DIAGNOSTIC'][:2]==['0','0'] and int(r['PARENT_DIAGNOSTIC'][2])>=1
    counts['committed_intervals']+=1;counts['local_cells']+=2
    d=directory/(scenario+'-'+mode);before=(d/f'step{step}-before.bin').read_bytes();after=(d/f'step{step}-accepted.bin').read_bytes()
    if previous is not None:assert before==previous
    previous=after
    bw,bi,bp,bs,bc,bv=native(before);aw,ai,ap,as_,ac,av=native(after)
    assert bi==ai and bc[3]==step-1 and ac[3]==step
    def row(key,n):
     v=binary64(r[key]);assert len(v)==n;return v
    def qrow(key,n):
     v=quads(r[key]);assert len(v)==n;return v
    dt=row('DT',1)[0];assert dt==F(.001) and av(4)==F(float(bv(4))+float(dt))
    seconds=(av(4)-bv(4))*86400;assert qrow('ACTUAL_DURATION_SECONDS',1)==[seconds]
    t0=row('T0',2);t1=row('T1',2);th0=row('THETA0',2);th1=row('THETA1',2);wt1=row('WATER_THETA1',2)
    head0=row('HEAD0',2);head1=row('HEAD1',2);ref0=row('REFERENCE0',2);ref1=row('REFERENCE1',2);ice0=row('ICE0',2);ice1=row('ICE1',2)
    assert bp==head0+ref0+ice0 and ap==head1+ref1+ice1
    assert [bv(25+9*j) for j in range(2)]==t0 and [av(25+9*j) for j in range(2)]==t1
    assert [bv(27+9*j) for j in range(2)]==th0 and [av(27+9*j) for j in range(2)]==th1
    assert ice0[0]>0 and ice1[0]>0
    if scenario=='mixed':assert ice0[1]==ice1[1]==0 and t0[1]>0 and t1[1]>0
    else:assert ice0[1]>0 and ice1[1]>0 and max(t0+t1)<0
    face=row('FACE',3);assert face[0]>=0 and face[2]==0 and face[1]!=0
    assert (face[0]>0) is (step==1)
    calls=list(map(int,r['ACTUAL_MELT_COUPLING']));assert 1<=calls[0]<=16 and calls[0]==calls[1]==calls[2]
    trace=binary64(r['MELT_ITERATION_'+str(calls[0])][1:]);assert len(trace)==4 and trace[0]<=0
    assert trace[3]==face[0]
    limit('actual_fixed_flux_legacy_sign_conversion',face[0]+10*trace[1]*trace[0],ML/16)
    limit('shared_melt_mass_error',quads(r['MELT_MASS_INTERFACE'])[0],ML/16)
    assert row('ACTUAL_EVAPORATED_MASS',1)==[-face[0]] # inherited label; signed top mass, no evaporation selected
    km=row('KMEAN',3);grad=row('GRADIENT',1);limit('actual_native_face_product',face[1]-10*(av(4)-bv(4))*km[1]*grad[0],ML/16)
    assert r['ACTUAL_CLOSED75_ROOT_SCOPE_REFUSAL']==['6601','0'] and r['ACTUAL_FROZEN_ROOT_PORT']==['1']
    roots=row('ROOT_REQUEST_RATE',2);native_roots=row('NATIVE_ROOT_PROVIDER_RATE',2)
    root_mass=row('ACTUAL_ROOT_SINK_MASS',2);gross_in=row('ACTUAL_GROSS_LIQUID_SOURCE',2);gross_out=row('ACTUAL_GROSS_LIQUID_SINK',2)
    assert roots==native_roots==[F(.001),F(.002)] and gross_in==[F(0)]*2 and gross_out==root_mass
    for j in range(2):
     assert root_mass[j]>0
     limit('actual_root_provider_mass_receipt',root_mass[j]-10*(av(4)-bv(4))*roots[j],ML/16)
    local=qrow('LOCAL_WATER',2);nr=qrow('NATIVE_LOCAL_WATER',2);representation=qrow('HYDRAULIC_THERMAL_INVENTORY_ERROR',2)
    for j in range(2):
     res=100*(wt1[j]-th0[j])-face[j]+face[j+1]-gross_in[j]+gross_out[j];assert res==local[j]
     limit('local_actual_Reference_water',res,ML);limit('native_vs_inventory_local_water',nr[j]-res,ML)
     assert representation[j]==100*(th1[j]-wt1[j]);limit('explicit_actual_hydraulic_thermal_inventory_representation',representation[j],ML/16)
    m0=row('CALORIC_M0',6);m1=row('CALORIC_M1',6);solid=row('CALORIC_SOLID',2);assert solid==[F(10000)]*2
    assert row('CALORIC_T0',2)==t0 and row('CALORIC_T1',2)==t1
    pf=row('CALORIC_FACE',9);sin=row('CALORIC_SOURCE_IN',6);sout=row('CALORIC_SOURCE_OUT',6);st=row('CALORIC_SOURCE_T',6);bt=row('CALORIC_BOUNDARY_T',6)
    conduction=row('CALORIC_CONDUCTION',3);heat=row('CALORIC_HEAT',2);assert heat==[F([500,-200,300][step-1])]*2 and conduction[2]==0
    limit('actual_interior_conductance_law',conduction[1]-F(float(F(.02)*seconds))*(t1[0]-t1[1]),EL/1024)
    assert pf[0]>=0 and (pf[0]>0) is (step==1)
    limit('shared_phase_reference_top_mass',pf[0]-face[0],ML/16)
    assert pf[1:3]==[F(0),F(0)]
    for j in [1,2]:assert pf[3*j:3*j+3]==[face[j],F(0),F(0)]
    assert bt==[F(0)]*6
    thermal_face=[pf[0],face[1],face[2]]
    flux=[(thermal_face[0]*h(0,bt[0]) if thermal_face[0]!=0 else F(0)),face[1]*h(0,t1[0] if face[1]>0 else t1[1]),F(0)]
    assert flux[0]==0 # genuine nonzero melt mass at actual zero-C donor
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
     for channel,mass0,mass1,transport,origin in [(1,sum(m0[a:a+2]),sum(m1[a:a+2]),thermal_face[j]-thermal_face[j+1]+sin[a]-sout[a],origin_water[j]),(2,m0[a+2],m1[a+2],sin[a+2]-sout[a+2],origin_gas[j])]:
      limit('local_phase_'+str(channel)+'_mass',mass1-mass0-transport,ML);limit('fixed_origin_local_phase_'+str(channel)+'_mass',mass1-origin-c1[channel],ML)
     for temp,theta,reference,head,ice,mm in [(t0[j],th0[j],ref0[j],head0[j],ice0[j],m0),(t1[j],th1[j],ref1[j],head1[j],ice1[j],m1)]:
      oracle=physical(theta,temp,reference,head)
      for p in range(3):limit('independent_piecewise_phase_'+str(p),oracle['masses'][p]-mm[a+p],ML/16)
      limit('independent_actual_liquid_head_reproduction',100*oracle['liquid_from_actual_head']-mm[a],ML/16)
      limit('independent_actual_reference_head_reproduction',100*(oracle['total_from_actual_reference']-theta),ML/16)
      limit('actual_hydraulic_phase_total_inventory',sum(mm[a:a+2])-100*theta,ML/16);limit('actual_phase_ice_inventory',mm[a+1]-100*ice,ML/16)
     assert sin[a]==sin[a+1]==sout[a+1]==0 and sout[a]==root_mass[j]==gross_out[j] and st[a+2]==F(-.02)
     root_enthalpy=root_mass[j]*h(0,t1[j]);assert abs(root_enthalpy)>EL and root_enthalpy<0
     assert abs(e1-e0-(net+root_enthalpy))>EL # Omitting this actual outgoing root port must fail locally.
     limit('actual_root_liquid_caloric_port',sout[a]-root_mass[j],ML/16)
     expected_vent=F(float(F(1.2)*F(.1)*(th0[j]-th1[j])));assert sin[a+2]-sout[a+2]==expected_vent
    skin=row('SKIN_T',1)[0];forcing=row('ATMOSPHERE_FORCING',3);rates=row('ATMOSPHERE_RATES_W_M2',2)
    assert rates==[F(400 if step==1 else 1),F(310)] and forcing==[F(float(rates[0]*seconds)),F(float(rates[1]*seconds)),F(0)]
    terms=[(1-F(.2))*forcing[0],F(.95)*forcing[1],F(.95)*F(5.670374419e-8)*F(float(seconds))*(skin+F(27315,100))**4,F(float(5*seconds))*(forcing[2]-skin)]
    observed=qrow('ATMOSPHERE_PARTS',4)
    for actual,expected in zip(observed,terms):limit('independent_atmosphere_component',actual-expected,EL/1024)
    atmosphere=terms[0]+terms[1]-terms[2]+terms[3];limit('independent_atmosphere_total',qrow('ATMOSPHERE_HEAT',1)[0]-atmosphere,EL/1024)
    contact=qrow('SKIN_CONTACT',1)[0];assert contact==conduction[0]
    skin0=row('SURFACE0',3);skin1=row('SURFACE_MASS',3)
    assert r['SURFACE_T_AVAILABLE']==['T']
    for ss,sg in [(skin0,bs),(skin1,as_)]:
     assert ss[0]>=0 and ss[1]>0 and ss[2]<=0
     assert ss[0]==0 or ss[2]==0
     assert ss==binary64([f'{v:016x}' for v in sg[24:27]]) and sg[23]==1
    assert skin1[2]==skin
    assert len(r['SNOW_SOURCE'])==2
    snow=binary64(r['SNOW_SOURCE'][:1])[0];snow_t=binary64(r['SNOW_SOURCE'][1:])[0] if snow else None
    sublimation=row('SUBLIMATION_MASS',1)[0]
    if step==1:
     assert snow==F(.001) and snow_t==F(-2) and sublimation==F(.00001)
     assert r['SNOW_DONOR_KNOWN']==r['VAPOR_DONOR_SELECTED']==['1']
    else:
     assert snow==sublimation==0 and snow_t is None and r['SNOW_DONOR_KNOWN']==r['VAPOR_DONOR_SELECTED']==['0']
    mixed=row('PHASE_MIXED',3);after_sub=row('PHASE_AFTER_SUBLIMATION',3);heated=row('PHASE_HEATED',3)
    assert len(r['PHASE_EXPORTS'])==4
    export_mass=binary64(r['PHASE_EXPORTS'][:1])[0];vapor_mass=binary64(r['PHASE_EXPORTS'][2:3])[0]
    exports=[export_mass,binary64(r['PHASE_EXPORTS'][1:2])[0] if export_mass else None,vapor_mass,binary64(r['PHASE_EXPORTS'][3:4])[0] if vapor_mass else None]
    export_energy=exports[0]*h(0,exports[1]) if exports[0] else F(0)
    stage_heat,allocated,remaining=row('SURFACE_STAGE_HEAT',3)
    for ss in [mixed,after_sub]:
     if step==1:assert ss[0]==0 and ss[1]>0 and ss[2]<0
     else:assert ss[0]>0 and ss[1]>0 and ss[2]==0
    assert heated[0]>0 and heated[1]>0 and heated[2]==0 and skin1[0]>0 and skin1[1:]==[heated[1],F(0)]
    limit('independent_existing_retention_law',exports[0]-max(F(0),heated[0]-F(.001)*heated[1]),ML/16)
    assert skin1[0]<=F(.001)*heated[1]+ML/16
    limit('independent_phase_drain_mass',heated[0]-skin1[0]-exports[0],ML/16)
    limit('independent_phase_drain_energy',surface_stock(skin1)-surface_stock(heated)+export_energy,EL)
    assert r['ACTUAL_MIXED_PHASE_RETENTION_EXPORT' if step==1 else 'ACTUAL_MIXED_PHASE_COOLING_NO_EXPORT']==['1']
    assert 0<=exports[0]<heated[0] and exports[0]==pf[0] and exports[2]==sublimation
    if step==1:assert exports[0]>0 and exports[1]==0 and exports[3]==mixed[2]
    else:assert exports[0]==0 and exports[1] is exports[3] is None and heated[0]<skin0[0] and heated[1]>skin0[1]
    assert skin==0 and (skin0[2]<0 if step==1 else skin0[2]==0)
    snow_enthalpy=snow*(2100*snow_t-333580) if snow else F(0)
    vapor=sublimation*(2501000+1819*exports[3]) if sublimation else F(0)
    assert vapor>0 if step==1 else vapor==0
    surface0_energy=surface_stock(skin0);surface1_energy=surface_stock(skin1)
    limit('surface_mix_mass',sum(mixed[:2])-sum(skin0[:2])-snow,ML)
    limit('surface_mix_energy',surface_stock(mixed)-surface0_energy-snow_enthalpy,EL)
    limit('surface_sublimation_mass',sum(after_sub[:2])-sum(mixed[:2])+sublimation,ML)
    assert after_sub[2]==mixed[2]
    limit('surface_sublimation_allocated_heat',allocated-sublimation*((2501000+1819*mixed[2])-(2100*mixed[2]-333580)),EL/1024)
    limit('surface_sublimation_energy',surface_stock(after_sub)-surface_stock(mixed)-allocated+vapor,EL)
    limit('surface_remaining_heat_roundoff',remaining+allocated-stage_heat,EL/1024)
    limit('surface_thermal_mass',sum(heated[:2])-sum(after_sub[:2]),ML)
    limit('surface_thermal_energy',surface_stock(heated)-surface_stock(after_sub)-remaining,EL)
    phase_mass=sum(skin1[:2])-sum(skin0[:2])-snow+sublimation+exports[0]
    phase_energy=surface1_energy-surface0_energy-snow_enthalpy-stage_heat+vapor+export_energy
    reported_mass,reported_energy=row('PHASE_RESIDUALS',2)
    limit('surface_full_mass',phase_mass,ML);limit('surface_full_phase_energy',phase_energy,EL)
    limit('surface_reported_mass_roundoff',reported_mass-phase_mass,ML/16)
    limit('surface_reported_energy_roundoff',reported_energy-phase_energy,EL/64)
    limit('independent_skin_contact_law',contact-2*seconds*(skin-t1[0]),EL/1024)
    limit('independent_surface_heat_ownership',stage_heat+contact-atmosphere,EL/1024)
    limit('independent_stored_ice_snow_vapor_skin_energy',surface1_energy-surface0_energy-snow_enthalpy+vapor-atmosphere+contact,EL)
    if step==1:
     assert abs(surface1_energy-surface0_energy-snow_enthalpy-atmosphere+contact)>EL
     assert abs(snow_enthalpy)>EL and sublimation*2501000>EL
    for value in qrow('SKIN_INTERFACE',4):limit('actual_skin_interface',value,EL/1024)
    actual_ext=qrow('GLOBAL_EXTERIOR1',3);old_ext=qrow('GLOBAL_EXTERIOR0',3);origins=qrow('GLOBAL_ORIGINS',3)
    assert actual_ext==[quad(as_,17+2*p) for p in range(3)] and origins==[quad(as_,11+2*p) for p in range(3)]
    assert old_ext==[quad(bs,17+2*p) for p in range(3)]
    limit('independent_global_initial_energy',origins[0]-sum(origin_energy)-origin_skin_energy,EL/64)
    limit('independent_global_initial_water',origins[1]-sum(origin_water)-origin_skin_water,ML/16);limit('independent_global_initial_gas',origins[2]-sum(origin_gas),ML/16)
    exterior=sum(nets)-contact-flux[0]+atmosphere+snow_enthalpy-vapor;increments=qrow('GLOBAL_INCREMENT',3)
    limit('independent_full_exterior_energy',increments[0]-exterior,EL/64);limit('independent_full_exterior_root_water',increments[1]-snow+sublimation-sum(gross_in)+sum(gross_out),ML/16)
    limit('independent_full_exterior_gas',increments[2]-sum(sin[2::3])+sum(sout[2::3]),ML/16)
    for p in range(3):limit('native_quad_integral_roundoff_channel_'+str(p),actual_ext[p]-old_ext[p]-increments[p],quad_ulp(as_,17+2*p))
    limit('column_complete_interval_energy',sum(energies1)+surface1_energy-sum(energies0)-surface0_energy-exterior,EL)
    limit('fixed_origin_global_complete_energy',sum(energies1)+surface1_energy-origins[0]-actual_ext[0],EL)
    limit('fixed_origin_global_water',sum(m1[a]+m1[a+1] for a in [0,3])+sum(skin1[:2])-origins[1]-actual_ext[1],ML)
    limit('fixed_origin_global_gas',sum(m1[2::3])-origins[2]-actual_ext[2],ML)
    assert r['ACTUAL_SAME_SOLVE_OBSERVER_BINDING_REFUSALS']==(['4'] if mode=='hot' and step==2 else ['0'])
    assert r['STALE_AND_FORGED_REFUSALS']==['1','3'];counts['stale_refusals']+=1;counts['forged_refusals']+=3
    if mode=='hot' and step==2:
     assert r['UNSELECTED_EVAPORATION_NEGATIVE_NONFINITE_DURATION_REFUSALS']==['3']
     assert r['ACTUAL_ONE_NEWTON_OUTCOME']==['8513','2','0'];counts['actual_one_Newton_water_refusals']+=1
     assert r['ACTUAL_WATER_REFUSAL_CALL_COUNTS']==['1','0']
     assert r['ACTUAL_OUTER_HEAT_REFUSAL']==['8514','6307','1'];counts['actual_outer_heat_refusals']+=1
     assert r['ACTUAL_HEAT_REFUSAL_CALL_COUNTS']==['1','1']
     if max(sin[2::3])>0:
      assert r['ACTUAL_ACTIVE_GAS_DONOR_REFUSAL']==['8514','6305','6205'] and r['ACTUAL_GAS_REFUSAL_CALL_COUNTS']==['1','1']
      counts['actual_active_gas_donor_refusals']+=1;gas_roles.append('ACTUAL_ACTIVE_INCOMING_GAS_DONOR_REFUSAL')
     else:
      assert r['INCOMING_GAS_DONOR_REFUSAL_NOT_SELECTED_INACTIVE']==['1'];gas_roles.append('NOT_SELECTED_INACTIVE')
     assert r['ACTUAL_REFUSAL_DIRECT_RETRY_EXACT']==['1'] and r['ACTUAL_RETRY_CALL_COUNTS']==['1','1'];counts['exact_direct_retry_images']+=1
     assert r['ACTUAL_RETRY_MELT_ITERATION_1']==r['MELT_ITERATION_1'] and not any(k.startswith('ACTUAL_RETRY_MELT_ITERATION_') and k!='ACTUAL_RETRY_MELT_ITERATION_1' for k in r)
    if mode=='cold2':
     for kind in ['before','accepted']:assert (d/f'step{step}-{kind}.bin').read_bytes()==(directory/(scenario+'-hot')/f'step{step}-{kind}.bin').read_bytes();counts['cold_native_image_pairs']+=1
    rows.append(dict(scenario=scenario,mode=mode,step=step,before_sha256=H(before),accepted_sha256=H(after),actual_interior_liquid_face_kg_m2=float(face[1]),actual_sublimated_ice_kg_m2=float(sublimation),actual_snowfall_kg_m2=float(snow),snow_enthalpy_J_m2=float(snow_enthalpy),actual_root_sink_kg_m2=list(map(float,root_mass)),actual_root_rates_cm_day=list(map(float,roots)),outgoing_root_liquid_enthalpy_J_m2=[float(root_mass[j]*h(0,t1[j])) for j in range(2)],old75_same_actual_root_request_refused=True,stored_surface_liquid_kg_m2=float(skin1[0]),stored_surface_ice_kg_m2=float(skin1[1]),actual_liquid_export_kg_m2=float(exports[0]),existing_retention_ratio=.001,stored_surface_energy_J_m2=float(surface1_energy),vapor_donor_temperature_C=(float(exports[3]) if sublimation else None),liquid_export_donor_temperature_C=(float(exports[1]) if exports[0]>0 else None),phase_equations_selected=True,vapor_enthalpy_J_m2=float(vapor),liquid_top_advective_J_m2=float(flux[0]),atmosphere_heat_J_m2=float(atmosphere),skin_temperature_C=float(skin),global_exterior_J_m2=float(exterior)))
 assert len(gas_roles)==1 and counts==dict(committed_intervals=3,local_cells=6,cold_native_image_pairs=2,actual_one_Newton_water_refusals=1,actual_outer_heat_refusals=1,actual_active_gas_donor_refusals=int(gas_roles[0]=='ACTUAL_ACTIVE_INCOMING_GAS_DONOR_REFUSAL'),exact_direct_retry_images=1,stale_refusals=3,forged_refusals=9)
 result=dict(status='BOUNDED85_PERSISTENT_FROZEN_ROOT_RETENTION_COOLING_LOCAL_GLOBAL_COLD_AND_REFUSAL_RETRY_READ_PASS',actual_reader=actor,actual_producer=producer,optimization=b['optimization'],counts=counts,maxima={k:float(v) for k,v in maxima.items()},rows=rows,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',production_B1_heat_defect_established=False,bounded_own_accepted_state_refusal_retry_and_cold_qualified=True,same_actual_solve_observer_binding_controls_refused=4,additional_solves_for_observer_controls=0,actual_incoming_gas_refusal_roles=gas_roles,native_four_qualified=False,universal_private_rollback_qualified=False)
 result['native_actor']=native_actor
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
