"""Independent local/period energy reader; closed physics gates remain literal."""
import ast,io,json,struct,subprocess,sys,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy24.reference_original import reference as previous
from app.soil_energy24.render_original import transform,H
from app.soil_energy08.protocol import frames
DATA='11b518d640a645bab8b7168b0cd195c750f7bca5'
ARCHIVE='integration/nomacro-energy24/AUDIT/ENERGY24_ADMISSION_RAW_V1.zip'
PIN='75207235876fb276e7757325ceda7211982c76779bb534a802c791f0372ef30d'

def local_reader():
 old,body,parent=previous()
 pairs=[('def observe(directory,initial_temperature=18.,independent_same_time_trials=False):','def observe(directory,initial_temperature=18.,independent_same_time_trials=False,allow_bare_only=False):',1),('and ct==1','and ct in (1,2)',1),('emerged=h[6:] == [\'1\',\'T\'];assert emerged or h[6:]==[\'0\',\'F\']','emerged=h[6:] == [\'1\',\'T\'];assert emerged or h[6:]==[\'0\',\'F\']\n            assert not emerged or ct==1',1),('and count and active and wet_active and stored','and count and (allow_bare_only or (active and wet_active and stored))',1)]
 body,inverse=transform(body,pairs,'Preserve every old numeric cell/skin/root/leaf/whole gate. A dormant calendar may point at crop2; only explicit bare-only suffixes waive coverage counters, never numerical residual gates.')
 ns=dict(old.__globals__);exec(body,ns);inverse['parent']=parent;return ns['observe'],body,inverse

def period_reader():
 raw=subprocess.check_output(['git','cat-file','blob',DATA+':'+ARCHIVE],cwd=ROOT);assert H(raw)==PIN
 with zipfile.ZipFile(io.BytesIO(raw)) as z:source=z.read('audit/period_inventory.py').decode()
 n=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='observe');body=('\n'.join(source.splitlines()[n.lineno-1:n.end_lineno])+'\n').encode()
 pairs=[('def observe(directory):','def observe(directory,initial_native=None,final_native=None):',1),
 ('  for time,step,c,r in frames', '''  events=read_events(directory);event_index=0;event_heat=D(0)
  def apply_events(until):
   nonlocal event_index,previous_canopy,previous,final,storage_sum,net,event_heat
   while event_index<len(events) and events[event_index]['time']<=until+1e-8:
    e=events[event_index];a,b,t,q=map(ex,[e['stock0'],e['stock1'],e['temperature'],e['heat']])
    assert previous_canopy==(a,t),'Loss event lacks preceding actual thermal ownership'
    change=cl*(b-a)*t
    # Reassemble from the unchanged prior soil endpoint plus actual new water
    # stock, in the same expression order as the next physical endpoint. Adding
    # a small delta to a large total introduces a Decimal context rounding bit.
    previous_canopy=(b,t);previous=soil1+cl*b*t;final=previous;storage_sum+=change
    # Explicit independently reconstructed liquid export, never a closing remainder.
    independent=cl*ex(e['loss'])*t;net-=independent;event_heat+=independent;event_index+=1
  for time,step,c,r in frames''',1),
 ('   header=next(rows).split();assert','   apply_events(time)\n   header=next(rows).split();assert',1),
 ('   else:initial=total0','''   else:
    initial=total0
    if initial_native is not None:assert (float(S0),float(T0))==native_state(initial_native)''',1),
 ('  assert next(rows,None) is None and count and initial is not None','''  apply_events(float('inf'))
  assert event_index==len(events)
  if final_native is not None:assert tuple(map(float,previous_canopy))==native_state(final_native)
  assert next(rows,None) is None and count and initial is not None''',1),
 ('return dict(frames=count,','return dict(completed_liquid_export_events=len(events),independent_external_liquid_export_J_cm2=str(event_heat),initial_and_final_native_water_heat_checked=final_native is not None,frames=count,',1)]
 body,inverse=transform(body,pairs,'Literal closed E24 external period ledger extended solely by independently observed completed liquid exports and actual native endpoint stock/T; reported residual never closes a period.')
 inverse['original_archive']=dict(data=DATA,path=ARCHIVE,sha256=PIN,member='audit/period_inventory.py')
 ns=dict(D=D,localcontext=localcontext,frames=frames,read_events=read_events,native_state=native_state);exec(body,ns);return ns['observe'],body,inverse

def native_state(path):
 with zipfile.ZipFile(path) as z:body=z.read('macro.bin')
 assert body[:8]==b'S5FW2401' and len(body)>44
 return struct.unpack_from('=d',body,28)[0],struct.unpack('=d',body[-8:])[0]

def read_events(directory):
 rows=(directory/'energy26-export.txt').read_text(encoding='ascii').splitlines();events=[];pending=None;crop={}
 with localcontext() as ctx:
  ctx.prec=100;ex=D.from_float;cl=ex(4.18)
  for line in rows:
   h=line.split()
   if h[0]=='STAGED26':assert pending is None;pending=list(map(float,h[1:]));assert len(pending)==5
   elif h[0]=='NATIVE26':assert pending is None,'Native publication/read during uncompleted loss event'
   elif h[0]=='CROP26':
    assert len(h)==11;task=int(h[1]);assert task in (1,2,3,4)
    crop[task]=(list(map(float,h[3:9])),h[9:11])
   else:
    assert h[0]=='EXPORT26' and len(h)==11 and int(h[2])==1;kind=int(h[1]);time,a,seen,b,loss,t,q,reported=map(float,h[3:]);assert kind in (1,2)
    assert crop[3][0][0]==crop[4][0][0]==time
    observed,flags=crop[4];assert observed[3]==seen and observed[5]==loss
    assert (kind==2)==(flags==['F','T'])
    assert abs((a-crop[3][0][3])-crop[3][0][5])<=1e-10
    if kind==2:assert pending==[time,a,seen,loss,t] and b==0;pending=None
    else:assert pending is None and b==seen
    da,db,dl,dt,dq=map(ex,[a,b,loss,t,q]);mass=da-db-dl;expected=cl*dl*dt;residual=cl*(db-da)*dt+dq
    assert loss>0 and 0<=b<=seen<=a and 0<=t<=80
    assert abs(mass)<=min(D('1e-10'),128*ex(2**-52)*(da+db+dl))
    assert abs(dq-expected)<=128*ex(2**-52)*max(D(1),abs(expected))
    assert abs(residual)<=D('1e-9') and abs(ex(reported)-residual)<=128*ex(2**-52)*max(D(1),abs(residual))
    events.append(dict(kind=kind,time=time,stock0=a,stock_seen=seen,stock1=b,loss=loss,temperature=t,heat=q,fresh_event_residual_J_cm2=str(residual),fresh_expected_liquid_export_J_cm2=str(expected)))
 assert pending is None
 assert all(a['time']<b['time'] for a,b in zip(events,events[1:]))
 return events
