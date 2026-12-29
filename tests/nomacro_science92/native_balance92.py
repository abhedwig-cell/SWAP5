"""Literal90 native stock/book checks with explicitly new92 forcing reader."""
from tests.nomacro_science75.read_cold75 import binary64,quads
from tests.nomacro_science90.read_joint90 import joint_native,rounding,EL,ML
from tests.nomacro_science89 import read_leaf89 as physical
from tests.nomacro_science92.energy_balance92 import soil_leaf_balance92
def joint_balance92(case,req,res,before,after,cumulative):
 row=case['row'];a,b=joint_native(before),joint_native(after);assert a['soil']==case['before'] and b['soil']==case['after'] and b['generation']==a['generation']+1
 leaf=physical.leaf_balance(req,res);out=soil_leaf_balance92(case,leaf,cumulative);maxima=dict(leaf['maxima']);maxima.update(out['maxima'])
 def limit(label,value,bound):physical.limit(maxima,label,value,bound)
 def qrow(key,n):
  v=quads(row[key]);assert len(v)==n;return v
 m0=binary64(row['CALORIC_M0']);m1=binary64(row['CALORIC_M1']);faces=binary64(row['FACE']);sin=binary64(row['CALORIC_SOURCE_IN']);sout=binary64(row['CALORIC_SOURCE_OUT'])
 for j in range(2):
  local=sum(m1[3*j:3*j+2])-sum(m0[3*j:3*j+2])-(faces[j]-faces[j+1]+sum(sin[3*j:3*j+2])-sum(sout[3*j:3*j+2]))
  limit('joint_every_cell_water_kg_m2',local,ML)
 assert qrow('JOINT_BOOK0',4)==a['book'] and qrow('JOINT_BOOK1',4)==b['book']
 inc=qrow('JOINT_INCREMENT',4);root=case['root'];t=case['temp'];root_terms=[root[j]*4180*t[j] for j in range(2)]
 q,hair,ta,evap=physical.rational(req['scalar'])[:4];tv,root_out,air_out,vapor_out,_,_=res['leaf_values']
 expected=[sum(root_terms),10000*(q+air_out-vapor_out),sum(root),10*evap]
 terms=[root_terms,[10000*q,10000*air_out,-10000*vapor_out],root,[10*evap]]
 for j in range(4):
  rounding(maxima,'native_signed_port_increment_'+str(j),inc[j],expected[j],terms[j])
  rounding(maxima,'native_cumulative_port_addition_'+str(j),b['book'][j],a['book'][j]+inc[j],[a['book'][j],inc[j]],4)
 assert b['temperature']==tv
 limit('independent_cumulative_root_enthalpy_J_m2',b['book'][0]-cumulative['root_heat'],EL/1024)
 limit('independent_cumulative_leaf_own_exterior_J_m2',b['book'][1]-cumulative['leaf_own'],EL/1024)
 for suffix,frame in [('0',a),('1',b)]:
  origin=qrow('GLOBAL_ORIGINS',3);old=qrow('GLOBAL_EXTERIOR'+suffix,3);combined=qrow('JOINT_EXTERIOR'+suffix,3);stock=qrow('JOINT_STOCK'+suffix,3)
  expected_ext=[old[0]+frame['book'][0]+frame['book'][1],old[1]+frame['book'][2]-frame['book'][3],old[2]]
  for j,parts in enumerate([[old[0],frame['book'][0],frame['book'][1]],[old[1],frame['book'][2],-frame['book'][3]],[old[2]]]):rounding(maxima,'native_combined_exterior_'+str(j),combined[j],expected_ext[j],parts)
  mass=binary64(row['CALORIC_M'+suffix]);temps=binary64(row['T'+suffix]);skin=physical.rational(list(frame['soil_parts'][3][24:27]))
  h=lambda p,t:[4180*t,2100*t-333580,1005*t][p]
  energy=sum(10000*temps[j]+sum(mass[3*j+p]*h(p,temps[j]) for p in range(3)) for j in range(2))+skin[0]*4180*skin[2]
  water=sum(mass[3*j]+mass[3*j+1] for j in range(2))+skin[0]+skin[1];gas=sum(mass[2::3]);independent=[energy,water,gas]
  for j,gate in enumerate([EL/1024,ML/16,ML/16]):limit('actual_native_stock_binding_'+str(j),stock[j]-independent[j],gate)
  for j,gate in enumerate([EL,ML,ML]):limit('joint_actual_native_fixed_origin_'+str(j),stock[j]-origin[j]-combined[j],gate)
  if suffix=='1':
   residual=qrow('JOINT_NATIVE_COMBINED_RESIDUAL',3)
   for j in range(3):rounding(maxima,'native_combined_residual_'+str(j),residual[j],stock[j]-origin[j]-combined[j],[stock[j],-origin[j],-combined[j]])
 return dict(maxima=maxima,independent=out,book_after=b['book'])

