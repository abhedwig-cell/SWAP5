"""Independent exact local/atmosphere balances and complete native77/SG63 read."""
import argparse,json,math,struct
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science75.read_cold75 import parse,binary64,quads,quad
from tests.nomacro_science87.build_persistent87 import scope,PIN
from tests.nomacro_science71.git_bytes import RetainedArchive
EL=F(1,10**5);ML=F(1,10**12)
def quad_ulp(words,at):
 exponent=(words[at+1]>>48)&32767;assert exponent!=32767
 return F(2)**((exponent if exponent else 1)-16383-112)
def native(body):
 w=struct.unpack('<'+'Q'*(len(body)//8),body);n=2;m=18+67*n
 assert w[:4]==(0x5335465347323837,1,n,m) and len(w)==4+m+3*n+27+25+9*n
 image=w[4:4+m];physical=binary64([f'{v:016x}' for v in w[4+m:4+m+3*n]])
 sg=w[4+m+3*n:];assert sg[:3]==(0x5335534745303633,1,n)
 pg=sg[27:];assert pg[:3]==(0x5335504745303632,1,n)
 val=lambda j:F(struct.unpack('<d',struct.pack('<Q',pg[j]))[0])
 assert sg[25]==0 and sg[23] in [0,1]
 assert binary64([f'{v:016x}' for v in image[-8:]])==list(map(F,[1.,0.,5.,1.,.1,.001,1.,1.]))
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
 actor=scope();b=json.loads((directory/'BUILD.json').read_bytes());producer=b['actual_source'];opt=b['optimization'];native_actor=b.get('native_actor',False)
 assert b['status']==('NATIVE87_' if native_actor else 'LOCAL87_')+'PERSISTENT_ROOT_DYNAMIC_FROZEN_SURFACE_HOT_AND_CHAINED_COLD_EXECUTED_INDEPENDENT_READ_PENDING'
 assert opt in ['O0','O2'] and b['actual_compiles']==(2 if native_actor or opt=='O2' else 1) and b['actual_links']==1 and b['actual_model_processes']==6 and b['committed_intervals']==10 and b['exact_own_hot_chained_cold_native_image_pairs']==8
 assert len(b['source_sha256'])==41 and len(b['reused_objects'])==39
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']=={p:H(v) for p,v in blobs(producer,b['source_sha256']).items()}
 assert H((directory/'root_point_persistent87.exe').read_bytes())==b['executable_sha256']
 if native_actor:
  from tests.nomacro_science86.native_cache import OriginalNative85Cache
  ar=OriginalNative85Cache(opt,b['retained_native85_provider']['original_artifact']['id']);assert ar.descriptor==b['retained_native85_provider'] and b['retained_current_native85']==ar.pin
 else:ar=RetainedArchive(PIN);assert b['retained_qualified_local85']==PIN
 old=json.loads(ar.read(('' if native_actor else 'local-'+opt+'/')+'BUILD.json'));assert b['compiler_sha256']==old['compiler_sha256'] and b['adjacent_GNU_runtime_files']==old['adjacent_GNU_runtime_files'] and b['flags']==old['flags']
 for p,row in b['reused_objects'].items():
  name='object'+str(list(b['source_sha256']).index(p))+'.o'
  assert H((directory/name).read_bytes())==row['sha256']==H(ar.read(row['member']))
 for leaf,row in b['original_modules'].items():assert H((directory/leaf).read_bytes())==row['sha256']==H(ar.read(row['member']))
 pilot_pin=json.loads(git('show',actor+':integration/nomacro-science87/LOCAL_PILOT_CUSTODY_V1.json'));pilot=None if native_actor else RetainedArchive(pilot_pin);assert b['retained_qualified_pilot87']==pilot_pin
 if not native_actor and opt=='O0':
  row=b['reused_qualified_pilot_observer'];assert row['source_sha256']==b['source_sha256']['src/adapter/mod_reference_root_surface_energy_observer87.f90']
  assert H((directory/'observer87.o').read_bytes())==row['sha256']==H(pilot.read(row['member']))
  assert H((directory/'mod_reference_root_surface_energy_observer87.mod').read_bytes())==row['module_sha256']==H(pilot.read(row['module_member']))
  assert b['exact_unchanged_pilot_before_and_accepted_images']==2
  for kind in ['before','accepted']:assert (directory/'frozen-hot'/('step1-'+kind+'.bin')).read_bytes()==pilot.read('pilot-O0/frozen-hot/step1-'+kind+'.bin')
 kinds=(['compile_fixture'] if not native_actor and opt=='O0' else ['compile_observer','compile_fixture'])+['link']+[s+'_'+m for s in ['frozen','mixed'] for m in ['hot','cold2','cold3']]
 assert [e['kind'] for e in b['events']]==kinds
 for event in b['events']:
  assert event['returncode']==0
  for stream in ['stdout','stderr']:
   body=(directory/(event['kind']+'.'+stream)).read_bytes();assert H(body)==event[stream+'_sha256']
   if stream=='stderr':assert not body
 maxima={};rows=[];counts=dict(committed_intervals=0,local_cells=0,cold_native_image_pairs=0,actual_one_Newton_water_refusals=0,actual_outer_heat_refusals=0,actual_active_gas_donor_refusals=0,incoming_gas_probe_not_selected=0,exact_direct_retry_images=0,stale_refusals=0,forged_refusals=0)
 def limit(name,value,tolerance):
  value=abs(value);assert value<=tolerance,(name,float(value),float(tolerance));maxima[name]=max(maxima.get(name,F(0)),value)
 h=lambda phase,t:[F(4180)*t,F(2100)*t-F(333580),F(1005)*t][phase]
 for scenario in ['frozen','mixed']:
  hot=parse((directory/(scenario+'_hot.stdout')).read_text());assert set(hot)=={1,2,3}
  initial=hot[1];mass_initial=binary64(initial['CALORIC_M0']);t_initial=binary64(initial['T0'])
  origin_energy=[F(10000)*t_initial[j]+sum(mass_initial[3*j+p]*h(p,t_initial[j]) for p in range(3)) for j in range(2)]
  origin_water=[sum(mass_initial[3*j:3*j+2]) for j in range(2)];origin_gas=[mass_initial[3*j+2] for j in range(2)]
  origin_skin_energy=F(1)*4180*5;origin_skin_water=F(1)
  for mode,steps in [('hot',[1,2,3]),('cold2',[2]),('cold3',[3])]:
   records=hot if mode=='hot' else parse((directory/(scenario+'_'+mode+'.stdout')).read_text());previous=None
   for step in steps:
    r=records[step];assert r['SCENARIO']==[scenario] and r['n']==2 and r['generation']==step-1 and r['STATUS'][:4]==['0','1','0','0']
    assert r['PARENT_DIAGNOSTIC'][:2]==['0','0'] and int(r['PARENT_DIAGNOSTIC'][2])>=1
    counts['committed_intervals']+=1;counts['local_cells']+=2
    d=directory/(scenario+'-'+mode);before=(d/f'step{step}-before.bin').read_bytes();after=(d/f'step{step}-accepted.bin').read_bytes()
    if previous is not None:assert before==previous
    previous=after
    if mode=='cold3':assert before==(directory/(scenario+'-cold2')/'step2-accepted.bin').read_bytes()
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
    face=row('FACE',3);assert face[0]>0 and face[2]==0 and face[1]!=0
    rain_rate,pond_evap_rate=row('RAIN_POND_EVAPORATION_RATES_CM_DAY',2)
    assert rain_rate==F([.1,100.,.1][step-1]) and pond_evap_rate==F([.0001,.0002,.0001][step-1])
    mskin0,mskin1,rain,infil,bare,pond_evap,runoff=row('ACTUAL_SURFACE_MASS',7)
    native_dt,pond0,pond1,qtop,rain_cm,pond_evap_cm,runoff_cm=row('ACTUAL_SURFACE_NATIVE',7)
    assert native_dt==seconds/86400 and rain_cm==rain_rate and pond_evap_cm==pond_evap_rate and pond1>0 and bare==0
    limit('actual_rain_mass_rate_product',rain-10*native_dt*rain_rate,ML/16)
    limit('actual_pond_vapor_mass_rate_product',pond_evap-10*native_dt*pond_evap_rate,ML/16)
    limit('actual_runoff_mass_unit_conversion',runoff-10*runoff_cm,ML/16)
    limit('actual_top_infiltration_mass',face[0]-infil,ML/16)
    for mass,depth in [(mskin0,pond0),(mskin1,pond1)]:limit('actual_pond_mass_unit_conversion',mass-10*depth,ML/16)
    pool=10*(pond1-pond0)-10*native_dt*(rain_cm-pond_evap_cm+qtop)+10*runoff_cm
    limit('actual_surface_native_mass_balance',pool,ML)
    assert abs(pool-qrow('ACTUAL_SURFACE_MASS_RESIDUAL',1)[0])<F(1,10**28)
    limit('actual_surface_extensive_mass_balance',mskin1-mskin0-rain+infil+pond_evap+runoff,ML)
    skin=row('SKIN_T',1)[0];rain_t=row('RAIN_TEMPERATURE',1)[0];assert rain_t==10 and 0<skin<=20
    skin_before=binary64([f'{v:016x}' for v in bs[24:27]]);skin_after=binary64([f'{v:016x}' for v in as_[24:27]])
    assert skin_before[1]==skin_after[1]==0 and bs[23]==as_[23]==1 and skin_before[2]>0 and skin_after[2]==skin
    limit('actual_previous_surface_water_owner',skin_before[0]-mskin0,ML/16);assert skin_after[0]==mskin1
    skin_energy0=skin_before[0]*4180*skin_before[2];skin_energy1=skin_after[0]*4180*skin_after[2]
    # Independent Darcy law for the now complete fixed-ice point family.
    with localcontext() as ctx:
     ctx.prec=100;dd=lambda v:D(v.numerator)/D(v.denominator)
     tr,ts,alpha,n,m,lam,omega=map(D.from_float,[.05,.45,.02,1.5,1/3,.5,7.])
     se=(1+abs(alpha*dd(head0[0]))**n)**(-m)
     node=se**lam*(1-(1-se**(1/m))**m)**2;beta=D(10)**(-omega*dd(ice0[0])/(ts-tr))
     expected_face=beta*(1+node)/2;gradient_top=(dd(pond1)-dd(row('WATER_HEAD1',2)[0]))/D(5)+1
     predicted=10*dd(native_dt)*expected_face*gradient_top
     limit('independent_full_point_family_boundary_Darcy',face[0]-F(predicted),ML/16)
     old_warm_ghost=10*dd(native_dt)*(1+node*beta)/2*gradient_top
     assert abs(face[0]-F(old_warm_ghost))>ML
    km=row('KMEAN',3);grad=row('GRADIENT',1);limit('actual_native_face_product',face[1]-10*native_dt*km[1]*grad[0],ML/16)
    roots=row('NATIVE_ROOT_PROVIDER_RATE',2);root_mass=row('ACTUAL_ROOT_SINK_MASS',2)
    assert roots==row('ROOT_REQUEST_RATE',2)==list(map(F,[.001,.002])) and all(v>0 for v in root_mass)
    assert r['ACTUAL_CLOSED81_85_COMBINED_REFUSALS']==['6601','6601']
    if mode=='hot' and step==2:
     assert r['ACTUAL_SAME_SOLVE_ROOT_POINT_BINDING_REFUSALS']==['6'] and r['ACTUAL_SAME_SOLVE_BINDING_STATUSES']==['6601','6602','6602','6601','6601','6601']
    else:assert r['ACTUAL_SAME_SOLVE_ROOT_POINT_BINDING_REFUSALS']==['0'] and r['ACTUAL_SAME_SOLVE_BINDING_STATUSES']==['0']*6
    for j in range(2):limit('actual_root_provider_mass_receipt',root_mass[j]-10*native_dt*roots[j],ML/16)
    local=qrow('LOCAL_WATER',2);nr=qrow('NATIVE_LOCAL_WATER',2);representation=qrow('HYDRAULIC_THERMAL_INVENTORY_ERROR',2)
    for j in range(2):
     res=100*(wt1[j]-th0[j])-face[j]+face[j+1]+root_mass[j];assert res==local[j]
     limit('local_actual_Reference_water',res,ML);limit('native_vs_inventory_local_water',nr[j]-res,ML)
     assert representation[j]==100*(th1[j]-wt1[j]);limit('explicit_actual_hydraulic_thermal_inventory_representation',representation[j],ML/16)
    m0=row('CALORIC_M0',6);m1=row('CALORIC_M1',6);solid=row('CALORIC_SOLID',2);assert solid==[F(10000)]*2
    assert row('CALORIC_T0',2)==t0 and row('CALORIC_T1',2)==t1
    pf=row('CALORIC_FACE',9);sin=row('CALORIC_SOURCE_IN',6);sout=row('CALORIC_SOURCE_OUT',6);st=row('CALORIC_SOURCE_T',6);bt=row('CALORIC_BOUNDARY_T',6)
    conduction=row('CALORIC_CONDUCTION',3);heat=row('CALORIC_HEAT',2);assert heat==[F([500,-200,300][step-1])]*2 and conduction[2]==0
    limit('actual_interior_conductance_law',conduction[1]-F(float(F(.02)*seconds))*(t1[0]-t1[1]),EL/1024)
    for j in range(3):assert pf[3*j:3*j+3]==[face[j],F(0),F(0)]
    assert bt[0]==skin
    flux=[face[0]*h(0,skin),face[1]*h(0,t1[0] if face[1]>0 else t1[1]),F(0)]
    energies0=[];energies1=[];nets=[]
    for j in range(2):
     a=3*j;e0=solid[j]*t0[j]+sum(m0[a+p]*h(p,t0[j]) for p in range(3));e1=solid[j]*t1[j]+sum(m1[a+p]*h(p,t1[j]) for p in range(3))
     net=flux[j]-flux[j+1]+conduction[j]-conduction[j+1]+heat[j]+sum(sin[a+p]*h(p,st[a+p])-sout[a+p]*h(p,t1[j]) for p in range(3))
     energies0.append(e0);energies1.append(e1);nets.append(net)
     u0=binary64(r['cells'][j]['U0'])[0];u1=binary64(r['cells'][j]['U1'])[0];ln=binary64(r['cells'][j]['NET'])[0]
     limit('caloric_u0_rounding',u0-e0,EL/64);limit('caloric_u1_rounding',u1-e1,EL/64)
     # Literal62 bounds each incident advective and conductive face separately.
     # This selected top cell has two nonzero liquid and conductive faces;
     # the lower cell has one of each. Count the actual incident primitives.
     # Fixed boundary donors/contacts and own-temperature sources are shared.
     # Sum the measured primitive bounds and binary64 reporting roundoff.
     primitive=qrow('SKIN_INTERFACE',4)[3];limit('unchanged_primitive_interface_max',primitive,EL/1024)
     reporting=2*F(math.ulp(float(ln)))+sum(F(math.ulp(float(flux[k]))) for k in [j,j+1])
     incident=sum(face[k]!=0 for k in [j,j+1])+sum(conduction[k]!=0 for k in [j,j+1])
     assert incident in [2,4]
     limit('independent_full_local_interface_sum',ln-net,incident*primitive+reporting)
     limit('local_complete_energy',e1-e0-net,EL)
     c0=[quad(bc,28+9*j+2*p) for p in range(3)];c1=[quad(ac,28+9*j+2*p) for p in range(3)]
     assert c1[0]-c0[0]==ln;limit('fixed_origin_local_cumulative_energy',e1-origin_energy[j]-c1[0],EL)
     for channel,mass0,mass1,transport,origin in [(1,sum(m0[a:a+2]),sum(m1[a:a+2]),face[j]-face[j+1]-root_mass[j],origin_water[j]),(2,m0[a+2],m1[a+2],sin[a+2]-sout[a+2],origin_gas[j])]:
      limit('local_phase_'+str(channel)+'_mass',mass1-mass0-transport,ML);limit('fixed_origin_local_phase_'+str(channel)+'_mass',mass1-origin-c1[channel],ML)
     for temp,theta,reference,head,ice,mm in [(t0[j],th0[j],ref0[j],head0[j],ice0[j],m0),(t1[j],th1[j],ref1[j],head1[j],ice1[j],m1)]:
      oracle=physical(theta,temp,reference,head)
      for p in range(3):limit('independent_piecewise_phase_'+str(p),oracle['masses'][p]-mm[a+p],ML/16)
      limit('independent_actual_liquid_head_reproduction',100*oracle['liquid_from_actual_head']-mm[a],ML/16)
      limit('independent_actual_reference_head_reproduction',100*(oracle['total_from_actual_reference']-theta),ML/16)
      limit('actual_hydraulic_phase_total_inventory',sum(mm[a:a+2])-100*theta,ML/16);limit('actual_phase_ice_inventory',mm[a+1]-100*ice,ML/16)
     assert sin[a]==sin[a+1]==sout[a+1]==0 and st[a+2]==F(-.02)
     limit('actual_root_liquid_caloric_port',sout[a]-root_mass[j],ML/16)
     expected_vent=F(float(F(1.2)*F(.1)*(th0[j]-th1[j])));assert sin[a+2]-sout[a+2]==expected_vent
    skin=row('SKIN_T',1)[0];forcing=row('ATMOSPHERE_FORCING',3);rates=row('ATMOSPHERE_RATES_W_M2',2)
    assert rates==[F([1.,2.,.5][step-1]),F(310)] and forcing==[F(float(rates[0]*seconds)),F(float(rates[1]*seconds)),F(0)]
    terms=[(1-F(.2))*forcing[0],F(.95)*forcing[1],F(.95)*F(5.670374419e-8)*F(float(seconds))*(skin+F(27315,100))**4,F(float(5*seconds))*(forcing[2]-skin)]
    observed=qrow('ATMOSPHERE_PARTS',4)
    for actual,expected in zip(observed,terms):limit('independent_atmosphere_component',actual-expected,EL/1024)
    atmosphere=terms[0]+terms[1]-terms[2]+terms[3];limit('independent_atmosphere_total',qrow('ATMOSPHERE_HEAT',1)[0]-atmosphere,EL/1024)
    contact=qrow('SKIN_CONTACT',1)[0];assert contact==conduction[0]
    vapor=pond_evap*(F(2501000)+F(1819)*skin);rain_heat=rain*4180*rain_t;runoff_heat=runoff*4180*skin
    limit('independent_skin_contact_law',contact-2*seconds*(skin-t1[0]),EL/1024)
    skin_residual=skin_energy1-skin_energy0-rain_heat+flux[0]+runoff_heat+vapor-atmosphere+contact
    limit('independent_liquid_skin_complete_energy',skin_residual,EL/1024)
    assert vapor>EL and flux[0]>EL
    if runoff>0:assert runoff_heat>EL
    assert row('SURFACE_MASS',3)==skin_after and r['SURFACE_T_AVAILABLE']==['T']
    for value in qrow('SKIN_INTERFACE',4):limit('actual_skin_interface',value,EL/1024)
    actual_ext=qrow('GLOBAL_EXTERIOR1',3);old_ext=qrow('GLOBAL_EXTERIOR0',3);origins=qrow('GLOBAL_ORIGINS',3)
    assert actual_ext==[quad(as_,17+2*p) for p in range(3)] and origins==[quad(as_,11+2*p) for p in range(3)]
    assert old_ext==[quad(bs,17+2*p) for p in range(3)]
    limit('independent_global_initial_energy',origins[0]-sum(origin_energy)-origin_skin_energy,EL/64)
    limit('independent_global_initial_water',origins[1]-sum(origin_water)-origin_skin_water,ML/16);limit('independent_global_initial_gas',origins[2]-sum(origin_gas),ML/16)
    exterior=sum(nets)-contact-flux[0]+atmosphere+rain_heat-vapor-runoff_heat;increments=qrow('GLOBAL_INCREMENT',3)
    limit('independent_full_exterior_energy',increments[0]-exterior,EL/64);assert increments[1]==rain-pond_evap-runoff-sum(root_mass)
    limit('independent_full_exterior_gas',increments[2]-sum(sin[2::3])+sum(sout[2::3]),ML/16)
    for p in range(3):limit('native_quad_integral_roundoff_channel_'+str(p),actual_ext[p]-old_ext[p]-increments[p],quad_ulp(as_,17+2*p))
    limit('column_complete_interval_energy',sum(energies1)-sum(energies0)+skin_energy1-skin_energy0-exterior,EL)
    limit('fixed_origin_global_complete_energy',sum(energies1)+skin_energy1-origins[0]-actual_ext[0],EL)
    limit('fixed_origin_global_water',sum(m1[a]+m1[a+1] for a in [0,3])+mskin1-origins[1]-actual_ext[1],ML)
    limit('fixed_origin_global_gas',sum(m1[2::3])-origins[2]-actual_ext[2],ML)
    assert r['STALE_AND_FORGED_REFUSALS']==['1','3'];counts['stale_refusals']+=1;counts['forged_refusals']+=3
    if mode=='hot' and step==2:
     assert r['DUPLICATE_OWNER_NEGATIVE_NONFINITE_RATE_REFUSALS']==['3']
     assert r['ACTUAL_ONE_NEWTON_OUTCOME']==['8713','2','0'];counts['actual_one_Newton_water_refusals']+=1
     assert r['ACTUAL_OUTER_HEAT_REFUSAL']==['8714','6307','1'];counts['actual_outer_heat_refusals']+=1
     if max(sin[2::3])>0:
      assert r['ACTUAL_ACTIVE_GAS_DONOR_REFUSAL']==['8714','6305','6205'] and r['EXACT_DIRECT_RETRY_AFTER_SELECTED_REFUSALS']==['8714','6305','6205']
      counts['actual_active_gas_donor_refusals']+=1
     else:
      assert 'INCOMING_GAS_DONOR_PROBE_NOT_SELECTED_NO_ACTIVE_INCOMING_GAS' in r and r['EXACT_DIRECT_RETRY_AFTER_SELECTED_REFUSALS']==['8714','6307','0']
      counts['incoming_gas_probe_not_selected']+=1
     counts['exact_direct_retry_images']+=1
    if mode in ['cold2','cold3']:
     for kind in ['before','accepted']:assert (d/f'step{step}-{kind}.bin').read_bytes()==(directory/(scenario+'-hot')/f'step{step}-{kind}.bin').read_bytes();counts['cold_native_image_pairs']+=1
    rows.append(dict(scenario=scenario,mode=mode,step=step,before_sha256=H(before),accepted_sha256=H(after),actual_root_sink_kg_m2=list(map(float,root_mass)),actual_root_rates_cm_day=list(map(float,roots)),outgoing_root_liquid_enthalpy_J_m2=[float(root_mass[j]*h(0,t1[j])) for j in range(2)],old81_and85_same_actual_combined_request_refused=True,actual_interior_liquid_face_kg_m2=float(face[1]),actual_infiltration_mass_kg_m2=float(infil),actual_rain_mass_kg_m2=float(rain),actual_pond_vapor_mass_kg_m2=float(pond_evap),actual_runoff_mass_kg_m2=float(runoff),vapor_enthalpy_J_m2=float(vapor),liquid_top_advective_J_m2=float(flux[0]),atmosphere_heat_J_m2=float(atmosphere),skin_temperature_C=float(skin),global_exterior_J_m2=float(exterior)))
 expected=dict(committed_intervals=10,local_cells=20,cold_native_image_pairs=8,actual_one_Newton_water_refusals=2,actual_outer_heat_refusals=2,actual_active_gas_donor_refusals=counts['actual_active_gas_donor_refusals'],incoming_gas_probe_not_selected=counts['incoming_gas_probe_not_selected'],exact_direct_retry_images=2,stale_refusals=10,forged_refusals=30)
 assert counts==expected and counts['actual_active_gas_donor_refusals']>=1 and counts['actual_active_gas_donor_refusals']+counts['incoming_gas_probe_not_selected']==2
 result=dict(status='BOUNDED87_LOCAL_PERSISTENT_ROOT_DYNAMIC_FROZEN_SURFACE_COMPLETE_ENERGY_HOT_CHAINED_COLD_AND_REFUSAL_RETRY_READ_PASS',actual_reader=actor,actual_producer=producer,optimization=opt,native_actor=native_actor,counts=counts,maxima={k:float(v) for k,v in maxima.items()},rows=rows,bounded_persistent_combined_root_point_complete_energy_qualified=True,same_actual_solve_observer_bindings_refused=12,additional_solver_or_heat_calls_for_observer_controls=0,all_original_energy_and_mass_limits_unchanged=True,original_default_B1_heat_source_unchanged=True,production_B1_heat_defect_established=False,unchanged_pilot_O0_images_preserved=not native_actor and opt=='O0',own_hot_chained_cold_native_images_exact=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',actual_original_frozen_material_transport_qualified=False,universal_private_rollback_qualified=False,runtime_robustness_qualified=False,native_four_qualified=False,old_closed_owners_executed=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 if output is not None:output.write_text(json.dumps(result,indent=2)+'\n')
 print(result['status']);return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
