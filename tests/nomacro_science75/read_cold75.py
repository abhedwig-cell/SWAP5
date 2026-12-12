"""Independent exact-rational caloric/local/native read; no model execution.

Decimal phase oracle evaluates the declared physical equations independently.
It neither imports producer calorics nor uses column closure to infer a face.
"""
import argparse,json,math,struct
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science75.build_cold75 import scope
EL=F(1,10**5);ML=F(1,10**12)

def binary64(words):
 values=[struct.unpack('>d',bytes.fromhex(w))[0] for w in words]
 assert all(map(math.isfinite,values))
 return list(map(F,values))

def quad(words,offset):
 bits=words[offset]|(words[offset+1]<<64);sign=-1 if bits>>127 else 1
 exponent=(bits>>112)&32767;fraction=bits&((1<<112)-1);assert exponent!=32767
 return sign*F(fraction if exponent==0 else (1<<112)|fraction)*F(2)**((1 if exponent==0 else exponent)-16383-112)

def quads(words):
 assert len(words)%2==0
 words=[int(w,16) for w in words]
 return [quad(words,j) for j in range(0,len(words),2)]

def native(body,n):
 words=struct.unpack('<'+'Q'*(len(body)//8),body);m=1+66*n
 assert words[:4]==(0x5335465745303735,1,n,m)
 assert len(words)==4+m+3*n+25+9*n
 image=words[4:4+m];physical=binary64([f'{v:016x}' for v in words[4+m:4+m+3*n]])
 child=words[4+m+3*n:];assert child[:3]==(0x5335504745303632,1,n)
 val=lambda i:F(struct.unpack('<d',struct.pack('<Q',child[i]))[0])
 return words,image,physical,child,val

def parse(text):
 steps={};record=None;cells=None
 for line in text.splitlines():
  w=line.split();assert w
  if w[0]=='STEP':
   step,n,generation=map(int,w[1:]);record={'n':n,'generation':generation,'cells':[]};steps[step]=record;cells=None
  elif record is not None:
   if w[0]=='CELL':
    assert int(w[1])==len(record['cells'])+1
    cells={};record['cells'].append(cells)
   elif w[0] in ['U0','U1','NET']:
    assert cells is not None and w[0] not in cells;cells[w[0]]=w[1:]
   else:
    assert w[0] not in record,w[0];record[w[0]]=w[1:]
  else:assert w==['CONSTRUCTOR','0']
 return steps

def main(directory,output):
 actor=scope();b=json.loads((directory/'BUILD.json').read_bytes())
 assert b['status']=='COLD_REFERENCE_PG62_EXECUTED_INDEPENDENT_READ_PENDING'
 is_native=b.get('native_actor',False)
 assert b['actual_compiles']==4 and b['actual_links']==1 and b['actual_model_processes']==(10 if is_native else 8)
 assert len(b['reused_objects'])==27 and len(b['source_sha256'])==31
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']
 assert {p:H(v) for p,v in blobs(b['actual_source'],b['source_sha256']).items()}==b['source_sha256']
 assert H((directory/'cold75.exe').read_bytes())==b['executable_sha256']
 if is_native:
  from tests.nomacro_science74.native_cache74 import OriginalNative73Cache
  ar=OriginalNative73Cache(b['optimization'],b['retained_provider']['original73_artifact']);assert ar.pin==b['retained_provider']
 else:ar=RetainedArchive(b['retained_provider'])
 for row in b['reused_objects'].values():assert H(ar.read(row['member']))==row['sha256']
 for e in b['events']:
  assert e['returncode']==0
  for channel in ['stdout','stderr']:
   body=(directory/(e['kind']+'.'+channel)).read_bytes();assert H(body)==e[channel+'_sha256']
   if channel=='stderr':assert not body
 maxima={};rows=[];counts=dict(committed_intervals=0,local_cells=0,cold_native_image_pairs=0,stale_refusals=0,forged_refusals=0,late_donor_refusals=0,exact_direct_retry_images=0)
 def limit(name,value,tolerance):
  value=abs(value);assert value<=tolerance,(name,float(value),float(tolerance))
  maxima[name]=max(maxima.get(name,F(0)),value)
 def row(r,name,count):
  values=binary64(r[name]);assert len(values)==count,(name,len(values),count)
  return values
 def qrow(r,name,count):
  values=quads(r[name]);assert len(values)==count;return values
 cp=[F(4180),F(2100),F(1005)];href=[F(0),F(-333580),F(0)]
 h=lambda phase,temp:cp[phase]*temp+href[phase]
 for n in [1,2]:
  hot=parse((directory/('N'+str(n)+'_hot.stdout')).read_text());assert set(hot)=={1,2,3}
  for mode in ['hot','cold']:
   for step in [1,2,3]:
    r=hot[step] if mode=='hot' else parse((directory/('N'+str(n)+'_cold'+str(step)+'.stdout')).read_text())[step]
    assert r['n']==n and r['generation']==step-1 and r['STATUS'][:4]==['0','1','0','0']
    assert len(r['cells'])==n
    base=directory/('N'+str(n)+'-'+('hot' if mode=='hot' else 'cold'+str(step)))
    before=(base/('step'+str(step)+'-before.bin')).read_bytes();after=(base/('step'+str(step)+'-accepted.bin')).read_bytes()
    bw,bi,bp,bc,bv=native(before,n);aw,ai,ap,ac,av=native(after,n)
    assert bi==ai and bc[3]==step-1 and ac[3]==step
    if step==1:assert bv(4)==F(.125)
    dt=row(r,'DT',1)[0];assert float(dt)==1e-4 and av(4)==F(float(bv(4))+float(dt))
    t0=row(r,'T0',n);t1=row(r,'T1',n);th0=row(r,'THETA0',n);th1=row(r,'THETA1',n)
    h0=row(r,'HEAD0',n);h1=row(r,'HEAD1',n);ref0=row(r,'REFERENCE0',n);ref1=row(r,'REFERENCE1',n)
    ice0=row(r,'ICE0',n);ice1=row(r,'ICE1',n)
    assert bp==h0+ref0+ice0 and ap==h1+ref1+ice1
    assert all(v<0 for v in h0+h1+ref0+ref1+t0+t1) and all(v>0 for v in ice0+ice1)
    assert ice0!=ice1 and h1!=row(r,'WATER_HEAD1',n) and t0!=t1 and th0!=th1
    assert [bv(25+9*j) for j in range(n)]==t0 and [av(25+9*j) for j in range(n)]==t1
    assert [bv(27+9*j) for j in range(n)]==th0 and [av(27+9*j) for j in range(n)]==th1
    assert all(F(.05)<v<F(.45) for v in th0+th1)
    face=row(r,'FACE',n+1);assert face[0]==F(float(10*float(dt)*(.1*step))) and face[-1]==0
    kmean=row(r,'KMEAN',n+1);grad=row(r,'GRADIENT',n-1)
    for j in range(1,n):limit('actual_native_face_product',face[j]-10*dt*kmean[j]*grad[j-1],ML/16)
    mass=qrow(r,'LOCAL_WATER',n);native_mass=qrow(r,'NATIVE_LOCAL_WATER',n)
    for j in range(n):
     residual=100*(th1[j]-th0[j])-face[j]+face[j+1]
     assert residual==mass[j]
     limit('local_actual_water',residual,ML);limit('native_vs_inventory_local_water',native_mass[j]-residual,ML)
    m0=row(r,'CALORIC_M0',3*n);m1=row(r,'CALORIC_M1',3*n)
    solid=row(r,'CALORIC_SOLID',n);assert solid==[F(10000)]*n
    assert row(r,'CALORIC_T0',n)==t0 and row(r,'CALORIC_T1',n)==t1
    pf=row(r,'CALORIC_FACE',3*(n+1));sin=row(r,'CALORIC_SOURCE_IN',3*n);sout=row(r,'CALORIC_SOURCE_OUT',3*n)
    st=row(r,'CALORIC_SOURCE_T',3*n);bt=row(r,'CALORIC_BOUNDARY_T',6)
    conduction=row(r,'CALORIC_CONDUCTION',n+1);heat=row(r,'CALORIC_HEAT',n)
    assert heat==[F([500,-200,300][step-1])]*n and conduction[0]==conduction[-1]==0
    for j in range(n+1):assert pf[3*j:3*j+3]==[face[j],F(0),F(0)]
    phase_flux=[]
    for j in range(n+1):
     donor=j-1 if face[j]>0 else j
     temp=bt[0] if donor<0 else bt[3] if donor==n else t1[donor]
     phase_flux.append(face[j]*h(0,temp))
    cells0=qrow(r,'CELL_EXTERIOR0',3*n);cells1=qrow(r,'CELL_EXTERIOR1',3*n);origin=qrow(r,'ORIGINS',3*n)
    ext=qrow(r,'EXTERIOR1',3);native_ext=[quad(ac,19+2*j) for j in range(3)];assert ext==native_ext
    energies0=[];energies1=[];nets=[]
    for j in range(n):
     a=3*j
     e0=solid[j]*t0[j]+sum(m0[a+p]*h(p,t0[j]) for p in range(3))
     e1=solid[j]*t1[j]+sum(m1[a+p]*h(p,t1[j]) for p in range(3))
     net=phase_flux[j]-phase_flux[j+1]+conduction[j]-conduction[j+1]+heat[j]+sum(sin[a+p]*h(p,st[a+p])-sout[a+p]*h(p,t1[j]) for p in range(3))
     energies0.append(e0);energies1.append(e1);nets.append(net)
     u0=row(r['cells'][j],'U0',1)[0];u1=row(r['cells'][j],'U1',1)[0];leafnet=row(r['cells'][j],'NET',1)[0]
     limit('caloric_u0_rounding',u0-e0,EL/64);limit('caloric_u1_rounding',u1-e1,EL/64)
     limit('interior_donor_and_conduction_consistency',leafnet-net,EL/1024)
     limit('local_complete_energy',e1-e0-net,EL)
     limit('local_cumulative_complete_energy',e1-origin[a]-cells1[a],EL)
     assert cells1[a]-cells0[a]==leafnet
     for v,mass0,mass1,src in [(1,sum(m0[a:a+2]),sum(m1[a:a+2]),face[j]-face[j+1]),(2,m0[a+2],m1[a+2],sin[a+2]-sout[a+2])]:
      limit('local_'+('water' if v==1 else 'gas')+'_phase_inventory',mass1-mass0-src,ML)
      limit('local_cumulative_'+('water' if v==1 else 'gas'),mass1-origin[a+v]-cells1[a+v],ML)
     for side,theta,ice,temp,reference,head,mm in [(0,th0[j],ice0[j],t0[j],ref0[j],h0[j],m0),(1,th1[j],ice1[j],t1[j],ref1[j],h1[j],m1)]:
      limit('hydraulic_thermal_total_inventory',sum(mm[a:a+2])-100*theta,ML/16)
      limit('fixed_ice_feedback_inventory',mm[a+1]-100*ice,ML/16)
      with localcontext() as ctx:
       ctx.prec=100
       dd=lambda value:D(value.numerator)/D(value.denominator)
       tr,ts,alpha,nn,exponent=map(lambda x:D.from_float(x),[.05,.45,2.,1.5,1/3])
       retention=lambda psi:tr+(ts-tr)*(1+(-alpha*psi)**nn)**(-exponent)
       psi=dd(reference)/100;g,tm,latent=map(D.from_float,[9.81,273.15,333580.])
       threshold=g*tm*psi/latent;phase_psi=psi+latent/(g*(tm+threshold))*(dd(temp)-threshold) if dd(temp)<threshold else psi
       phase_liquid=retention(phase_psi);liquid_from_head=retention(dd(head)/100)
       limit('reference_head_original_retention_inventory',F(retention(psi)-dd(theta))*100,ML/16)
       limit('liquid_head_original_retention_inventory',F(liquid_from_head)*100-mm[a],ML/16)
       limit('independent_clapeyron_phase_liquid_inventory',F(phase_liquid)*100-mm[a],ML/16)
     for p in range(3):assert quad(ac,28+9*j+2*p)==cells1[a+p]
    limit('column_complete_interval_energy',sum(energies1)-sum(energies0)-sum(nets),EL)
    limit('column_cumulative_complete_energy',sum(energies1)-sum(origin[::3])-ext[0],EL)
    limit('actual_complete_exterior_energy',sum(nets)-qrow(r,'ENERGY_EXTERIOR',1)[0],EL/64)
    assert r['STALE_AND_FORGED_REFUSALS']==['1','3']
    if mode=='hot' and step==2:
     assert r['LATE_DONOR_REFUSAL_AND_DIRECT_RETRY']==['7514','6205']
     counts['late_donor_refusals']+=1;counts['exact_direct_retry_images']+=1
    counts['committed_intervals']+=1;counts['local_cells']+=n;counts['stale_refusals']+=1;counts['forged_refusals']+=3
    if mode=='cold':
     for suffix in ['before','accepted']:
      assert (directory/('N'+str(n)+'-hot')/('step'+str(step)+'-'+suffix+'.bin')).read_bytes()==(base/('step'+str(step)+'-'+suffix+'.bin')).read_bytes();counts['cold_native_image_pairs']+=1
    rows.append(dict(n=n,mode=mode,step=step,source=b['actual_source'],before_sha256=H(before),accepted_sha256=H(after)))
 assert counts['committed_intervals']==12 and counts['local_cells']==18 and counts['late_donor_refusals']==2
 internal_native=[]
 if is_native:
  for n in [1,2]:
   r=parse((directory/('N'+str(n)+'_probe.stdout')).read_text());assert set(r)=={2};r=r[2]
   expected=parse((directory/('N'+str(n)+'_hot.stdout')).read_text())[2]
   assert r.pop('INTERNAL_ONE_NEWTON_REFUSAL')==['7513','2']
   if n==2:assert r.pop('INTERNAL_ONE_HEAT_ITERATION_REFUSAL')==['7514','6209','1']
   assert r.pop('BOUNDED_COLD_REFERENCE_PG62_ONLY_GLOBAL_ENERGY_NOT_QUALIFIED')==[]
   assert r==expected
   for suffix in ['before','accepted']:assert (directory/('N'+str(n)+'-probe')/('step2-'+suffix+'.bin')).read_bytes()==(directory/('N'+str(n)+'-hot')/('step2-'+suffix+'.bin')).read_bytes()
   internal_native.append(dict(n=n,actual_one_Newton_water_refusal=True,actual_one_iteration_heat_refusal=n==2,all_accepted_physical_records_and_native_images_literal_to_same_actor_hot=True))
 result=dict(status='BOUNDED_COLD_REFERENCE_PG62_INDEPENDENT_LOCAL_READ_PASS',actual_reader=actor,actual_producer=b['actual_source'],optimization=b['optimization'],counts=counts,maxima={k:float(v) for k,v in maxima.items()},fixed_budgets=dict(energy_J_m2=float(EL),water_gas_kg_m2=float(ML),unchanged=True),rows=rows,bounded_manufactured_cold_profile_locally_qualified=True,temporal_convergence_qualified=False,actual_surface_atmosphere_cold_coupling_qualified=False,actual_original_frozen_material_transport_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',production_B1_heat_defect_established=False,excluded_pair_actual_selections=0)
 result.update(native_actor=is_native,actual_native_internal_refusals=internal_native)
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k] for k in ['status','actual_reader','actual_producer','optimization','counts','maxima','actual_native_internal_refusals']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
