"""Literal89 complete energy equations with explicit new92 integrated inputs."""
from fractions import Fraction as F
from tests.nomacro_science75.read_cold75 import binary64,quads,quad
from tests.nomacro_science89.read_leaf89 import rational,limit
from tests.nomacro_science87.read_persistent87 import physical
EL=F(1,10**5);ML=F(1,10**12)
def soil_leaf_balance92(case,leaf,cumulative):
 row=case['row'];m={};h=lambda p,t:[4180*t,2100*t-333580,1005*t][p]
 def rv(key,n):
  v=binary64(row[key]);assert len(v)==n;return v
 def qv(key,n):
  v=quads(row[key]);assert len(v)==n;return v
 t0=rv('T0',2);t1=rv('T1',2);m0=rv('CALORIC_M0',6);m1=rv('CALORIC_M1',6);solid=rv('CALORIC_SOLID',2);assert solid==[F(10000)]*2
 root=case['root'];assert t1==leaf['donor_temperature'] and len(root)==2
 assert all(m1[3*j]>root[j] for j in range(2))
 for j in range(2):limit(m,'actual_root_mass_unit_binding_kg_m2',10*leaf['root_cm'][j]-root[j],ML/16)
 limit(m,'actual_root_transpiration_unit_binding_kg_m2',leaf['transpiration_kg_m2']-sum(root),ML/16)
 sin=rv('CALORIC_SOURCE_IN',6);sout=rv('CALORIC_SOURCE_OUT',6);st=rv('CALORIC_SOURCE_T',6);heat=rv('CALORIC_HEAT',2);conduction=rv('CALORIC_CONDUCTION',3);face=rv('FACE',3)
 assert heat==[F([500,-200,300][case['binding']['period']-1])/case['binding']['refinement']]*2 and conduction[2]==face[2]==0
 assert sin[0::3]==sin[1::3]==sout[1::3]==[F(0)]*2 and sout[0::3]==root
 th0=rv('THETA0',2);th1=rv('THETA1',2);ref0=rv('REFERENCE0',2);ref1=rv('REFERENCE1',2);head0=rv('HEAD0',2);head1=rv('HEAD1',2)
 for j in range(2):
  for theta,t,ref,head,masses in [(th0[j],t0[j],ref0[j],head0[j],m0),(th1[j],t1[j],ref1[j],head1[j],m1)]:
   p=physical(theta,t,ref,head)
   for channel in range(3):limit(m,'unchanged_independent100digit_phase_mass_kg_m2',p['masses'][channel]-masses[3*j+channel],ML/16)
 stock0=[solid[j]*t0[j]+sum(m0[3*j+p]*h(p,t0[j]) for p in range(3)) for j in range(2)];stock1=[solid[j]*t1[j]+sum(m1[3*j+p]*h(p,t1[j]) for p in range(3)) for j in range(2)]
 bs,as_=case['bs'],case['as_'];skin0=rational(list(bs[24:27]));skin1=rational(list(as_[24:27]));assert skin0[1]==skin1[1]==0 and skin0[0]>0 and skin1[0]>0
 skin_t=rv('SKIN_T',1)[0];assert skin_t==skin1[2] and 0<skin_t<=20
 skin_energy0=skin0[0]*4180*skin0[2];skin_energy1=skin1[0]*4180*skin1[2]
 liquid_faces=[face[0]*4180*skin_t,face[1]*4180*(t1[0] if face[1]>0 else t1[1]),F(0)]
 for j in range(2):
  net=liquid_faces[j]-liquid_faces[j+1]+conduction[j]-conduction[j+1]+heat[j]+sum(sin[3*j+p]*h(p,st[3*j+p])-sout[3*j+p]*h(p,t1[j]) for p in range(3))
  limit(m,'unchanged_every_soil_cell_energy_J_m2',stock1[j]-stock0[j]-net,EL)
 rain,infil,bare,pond_vapor,runoff=rv('ACTUAL_SURFACE_MASS',7)[2:];assert bare==0 and infil==face[0]
 seconds=(case['av'](4)-case['bv'](4))*86400;assert qv('ACTUAL_DURATION_SECONDS',1)==[seconds]
 forcing=rv('ATMOSPHERE_FORCING',3);rates=rv('ATMOSPHERE_RATES_W_M2',2);assert rates==[F([1.,2.,.5][case['binding']['period']-1]),F(310)]
 assert forcing==[F(float(rates[0]*seconds)),F(float(rates[1]*seconds)),F(0)]
 atmosphere=(1-F(.2))*forcing[0]+F(.95)*forcing[1]-F(.95)*F(5.670374419e-8)*F(float(seconds))*(skin_t+F(27315,100))**4+F(float(5*seconds))*(forcing[2]-skin_t)
 limit(m,'unchanged_actual_atmosphere_energy_J_m2',atmosphere-qv('ATMOSPHERE_HEAT',1)[0],EL/1024)
 rain_t=rv('RAIN_TEMPERATURE',1)[0];assert rain_t==10
 rain_heat=rain*4180*rain_t;vapor_heat=pond_vapor*(2501000+1819*skin_t);runoff_heat=runoff*4180*skin_t
 contact=qv('SKIN_CONTACT',1)[0];assert contact==conduction[0]
 limit(m,'unchanged_liquid_skin_energy_J_m2',skin_energy1-skin_energy0-rain_heat+liquid_faces[0]+runoff_heat+vapor_heat-atmosphere+contact,EL/1024)
 root_heat=sum(root[j]*4180*t1[j] for j in range(2));gas_energy=sum(sin[3*j+2]*1005*st[3*j+2]-sout[3*j+2]*1005*t1[j] for j in range(2))
 limit(m,'actual_signed_root_enthalpy_unit_binding_J_m2',leaf['root_enthalpy_J_m2']-root_heat,EL/1024)
 without_root=atmosphere+rain_heat-vapor_heat-runoff_heat+sum(heat)+gas_energy
 old_exterior=without_root-root_heat;combo_exterior=without_root+leaf['leaf_own_exterior_J_m2']
 origins=qv('GLOBAL_ORIGINS',3);old0=qv('GLOBAL_EXTERIOR0',3);old1=qv('GLOBAL_EXTERIOR1',3)
 assert origins==[quad(as_,11+2*p) for p in range(3)] and old1==[quad(as_,17+2*p) for p in range(3)] and old0==[quad(bs,17+2*p) for p in range(3)]
 limit(m,'unchanged_actual_soil_skin_exterior_J_m2',old1[0]-old0[0]-old_exterior,EL/64)
 energy0=sum(stock0)+skin_energy0;energy1=sum(stock1)+skin_energy1
 limit(m,'complete_soil_skin_leaf_interval_energy_J_m2',energy1-energy0-combo_exterior,EL)
 if case['binding']['step']==1:
  cumulative.update(energy=F(0),water=F(0),gas=F(0),root_heat=F(0),leaf_own=F(0),origins=origins)
  limit(m,'unchanged_energy_origin_J_m2',energy0-origins[0],EL/64)
 else:assert cumulative['origins']==origins
 water_increment=rain-pond_vapor-runoff-leaf['transpiration_kg_m2'];gas_increment=sum(sin[2::3])-sum(sout[2::3])
 cumulative['energy']+=combo_exterior;cumulative['water']+=water_increment;cumulative['gas']+=gas_increment;cumulative['root_heat']+=root_heat;cumulative['leaf_own']+=leaf['leaf_own_exterior_J_m2']
 limit(m,'complete_fixed_origin_soil_skin_leaf_energy_J_m2',energy1-origins[0]-cumulative['energy'],EL)
 limit(m,'complete_fixed_origin_water_kg_m2',sum(m1[3*j]+m1[3*j+1] for j in range(2))+skin1[0]-origins[1]-cumulative['water'],ML)
 limit(m,'unchanged_fixed_origin_gas_kg_m2',sum(m1[2::3])-origins[2]-cumulative['gas'],ML)
 limit(m,'original_exterior_root_internal_cancellation_J_m2',old1[0]+cumulative['root_heat']+cumulative['leaf_own']-cumulative['energy'],EL/64)
 return dict(maxima=m,root_signed_enthalpy_J_m2=float(root_heat),combined_true_exterior_increment_J_m2=float(combo_exterior),combined_independent_fixed_origin_exterior_J_m2=float(cumulative['energy']),leaf_temperature_C=float(leaf['temperature']))

