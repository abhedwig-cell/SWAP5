"""Independent original-project energy ledger, extended by witnessed canopy inventory."""
import ast,hashlib,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
from tests.nomacro_energy22 import native as previous
from app.soil_energy24.render_original import transform,BASE

def reference():
 original=subprocess.check_output(['git','cat-file','blob',BASE+':tests/nomacro_energy22/native.py'],cwd=ROOT).decode();n=next(n for n in ast.parse(original).body if isinstance(n,ast.FunctionDef) and n.name=='observe');body=('\n'.join(original.splitlines()[n.lineno-1:n.end_lineno])+'\n').encode();s=body.decode()
 pairs=[('def observe(directory):','def observe(directory,initial_temperature=18.,independent_same_time_trials=False):',1),('energy22-','energy24-',s.count('energy22-')),('ORIGINAL22_','ORIGINAL24_',1),('ENERGY22_','ENERGY24_',1),
 ("    original={};lines=", "    inventories={}\n    for row in (directory/'energy24-inventory.txt').read_text(encoding='ascii').splitlines():\n        h=row.split();assert h[0]=='INVENTORY24' and len(h)==10 and int(h[-1])==0\n        q=list(map(float,h[1:9]));assert tuple(q[:2]) not in inventories;inventories[tuple(q[:2])]=q\n    carried_temperature=initial_temperature;stored=0;filling=0;draining=0\n    original={};lines=",1),
 ('(1<=int(h[5])<=2 if emerged else 0<=int(h[5])<=2)','(int(h[5])==3 if emerged else 0<=int(h[5])<=3)',1),
 ('assert len(wet)==6','assert len(wet)==12',1),
 ('I,Iv,Train,im,irain,ivapor=map(ex,wet)','I,Iv,Train,im,irain,ivapor,S0,S1,T0,U0,U1,DU=map(ex,wet)\n            actual=inventories[(t,dt)];assert actual[6]==0 and actual[2:4]==[float(S0),float(S1)]\n            assert float(I)==actual[4]*dt and float(Iv)==actual[5]*dt\n            assert all(D(0)<=x<=ex(actual[7]) for x in [S0,S1]) and D(0)<=T0<=80\n            assert float(T0)==carried_temperature\n            inventory_mass=I-Iv-(S1-S0)\n            assert abs(inventory_mass)<=min(D(\'1e-10\'),128*ex(2**-52)*(I+Iv+S0+S1))\n            assert float(im)==float(inventory_mass)\n            stored+=S0>0 or S1>0;filling+=S1>S0;draining+=S1<S0',1),
 ('assert float(I)==scalars[1]*dt and I==Iv and im==0','assert float(I)==scalars[1]*dt',1),
 ('assert float(T0)==carried_temperature','assert float(T0)==(initial_temperature if independent_same_time_trials else carried_temperature)',1),
 ('assert 0<=scalars[3]<=1 and scalars[1]==scalars[2]>=0','assert 0<=scalars[3]<=1 and scalars[1]>=0 and scalars[2]>=0',1),
 ('leaf=Ql+Hl*(Ta-Tl)+root+cl*I*Train-(E+Iv)*(latent+cv*Tl)','water_temperature=Tl if emerged else T0\n            canopy0=cl*S0*T0;canopy1=cl*S1*water_temperature;change=canopy1-canopy0\n            for reported_heat,expected_heat in [(U0,canopy0),(U1,canopy1),(DU,change)]:\n                assert abs(reported_heat-expected_heat)<=128*ex(2**-52)*max(D(1),abs(expected_heat))\n            carried_temperature=float(water_temperature)\n            leaf=Ql+Hl*(Ta-Tl)+root+cl*I*Train-(E+Iv)*(latent+cv*Tl)-change',1),
 ('whole=storage-external','whole=storage+change-external',1),
 ('wet_active+=I>0;','wet_active+=I>0 or Iv>0 or S0>0 or S1>0;',1),
 ('and count and active and wet_active','and count and active and wet_active and stored',1),
 ('return dict(frames=count,','return dict(stored_canopy_frames=stored,filling_canopy_frames=filling,draining_canopy_frames=draining,initial_canopy_temperature=initial_temperature,final_canopy_temperature=carried_temperature,frames=count,',1)]
 generated,identity=transform(body,pairs,'Original independent 100-digit cell/soil/skin/root/leaf/whole inventories plus actual before/after-integral stocks and carried accepted canopy water temperature; no reported residual closes the ledger')
 ns=dict(previous.__dict__);exec(generated,ns);return ns['observe'],generated,identity
if __name__=='__main__':
 print(reference()[2]['generated_sha256'])
