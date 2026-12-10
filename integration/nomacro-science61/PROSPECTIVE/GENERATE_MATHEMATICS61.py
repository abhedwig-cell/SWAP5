"""Persist explicit prospective N-cell mathematical generalization before evaluating."""
import hashlib,json,subprocess
from pathlib import Path
W=Path(__file__).resolve().parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
base='44eeb87b9c3080344f82eece74d479e4a71d09a4';original=subprocess.check_output(['git','show',base+':tests/nomacro_science60/physics.py'],cwd=R).decode();s=original;changes=[]
def change(a,b):
 global s
 count=s.count(a);assert count>0,a;s=s.replace(a,b);changes.append(dict(before=a,after=b,count=count))
change('def ideal_sequence(contract,properties):','def ideal_sequence(contract,case):')
change("p=contract['material'];init=contract['initial_soil']","p=case['material'][0];init=case['initial_soil'];ncells=case['cells'];assert ncells==len(case['material'])")
change("forcing=contract['soil_forcing']","forcing=case['soil_forcing']")
change('def partition(mass,t):','def partition(mass,t,j):\n  p=case[\'material\'][j]')
change('def stock(mass,t):\n  l,i,_=partition(mass,t);','def stock(mass,t,j):\n  p=case[\'material\'][j]\n  l,i,_=partition(mass,t,j);')
change("G=properties['surface_conductance'];G12=properties['soil_conductance'];retention=properties['retention']","G=contract['surface_conductance_W_m2_K'];conductance=case['interior_conductance_W_m2_K'];retention=contract['retention']")
change('range(2)','range(ncells)')
change('stock(mass[j],tsoil[j])','stock(mass[j],tsoil[j],j)')
change('partition(mass[j],tsoil[j])','partition(mass[j],tsoil[j],j)')
change('soil_cumulative=[d(0),d(0)]','soil_cumulative=[d(0)]*ncells')
change('def evaluate(x,t1,t2):\n   ts=[t1,t2]','def evaluate(x,*ts):\n   t1=ts[0]')
change("contact=d(G)*dt*(used-t1);q12=d(soil['face'][1]);qb=d(soil['face'][2]);cp=d(p['water_cp'])\n   adv=[q*cp*(used if q>0 else t1),q12*cp*(t1 if q12>0 else t2),qb*cp*(t2 if qb>0 else d(soil['bottom_T']))]\n   cond=d(G12)*dt*(t1-t2)\n   net=[d(soil['heat'][j])+adv[j]-adv[j+1]+cp*(d(soil['source_in'][j])*d(soil['source_T'][j])-d(soil['source_out'][j])*ts[j])+(contact-cond if j==0 else cond)for j in range(ncells)]\n   newmass=[mass[j]+([q,q12][j]-[q12,qb][j])+d(soil['source_in'][j])-d(soil['source_out'][j])for j in range(ncells)]", "contact=d(G)*dt*(used-t1);cp=d(p['water_cp']);faces=[q,*map(d,soil['face'][1:])];assert len(faces)==ncells+1\n   adv=[]\n   for face,amount in enumerate(faces):\n    donor=(used if amount>0 else ts[0])if face==0 else(ts[-1]if amount>0 else d(soil['bottom_T']))if face==ncells else(ts[face-1]if amount>0 else ts[face])\n    adv.append(amount*cp*donor)\n   cond=[contact,*[d(conductance[j])*dt*(ts[j]-ts[j+1])for j in range(ncells-1)],d(0)]\n   net=[d(soil['heat'][j])+adv[j]-adv[j+1]+cp*(d(soil['source_in'][j])*d(soil['source_T'][j])-d(soil['source_out'][j])*ts[j])+cond[j]-cond[j+1]for j in range(ncells)]\n   newmass=[mass[j]+faces[j]-faces[j+1]+d(soil['source_in'][j])-d(soil['source_out'][j])for j in range(ncells)]")
change('stock(newmass[j],ts[j])','stock(newmass[j],ts[j],j)')
change('def residual(x,a,b):return tuple(evaluate(x,a,b)[0])','def residual(*x):return tuple(evaluate(*x)[0])')
change('adv[2]','adv[ncells]')
change("d(soil['face'][2])","d(soil['face'][ncells])")
change('stock(newmass[j],answer[j+1])','stock(newmass[j],answer[j+1],j)')
change('partition(newmass[j],answer[j+1])','partition(newmass[j],answer[j+1],j)')
# Source is persisted before any mathematical evaluation.
(W/'PROSPECTIVE_PROFILE_MATHEMATICS_V1.py').write_text(s,encoding='utf-8');compile(s,'PROSPECTIVE_PROFILE_MATHEMATICS_V1.py','exec')
(W/'PROSPECTIVE_MATH_DERIVATION_V1.json').write_text(json.dumps(dict(role='Explicit spatial generalization of pure observer equations only, no Fortran producer or old source owner executed.',original_source=base,original_path='tests/nomacro_science60/physics.py',original_sha256=hashlib.sha256(original.encode()).hexdigest(),replacements=changes),indent=2))
print('PROSPECTIVE61_MATHEMATICAL_METHOD_PERSISTED_NOT_EXECUTED')
