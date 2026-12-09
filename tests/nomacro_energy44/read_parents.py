"""Read every actual E42 parent in application observer streams; no model replay."""
import pathlib,hashlib,copy,json
from decimal import Decimal as D,localcontext
from app.soil_energy08.protocol import read_request,read_result
from tests.nomacro_energy39.reference import E08,atmosphere
from tests.nomacro_energy33.reference import Record,qualify,inventory,graph,near
EX=lambda x:D.from_float(float(x));H=lambda b:hashlib.sha256(b).hexdigest()
def read(directory,forcing):
 from tests.nomacro_energy43.read_application import OpenStream
 p=directory;cfg=forcing.read_text().splitlines();cp,tmin,tmax=map(float,cfg[5].split());optical=list(map(float,cfg[9+int(cfg[8])].split()));assert optical==[14000000.,25920000.,.8,.98,5.67e-8,432000.]
 contacts=[r.split() for r in (p/'energy43-contact-steps.txt').read_text().splitlines()]
 roles=[r.split() for r in (p/'energy43-parent-roles.txt').read_text().splitlines()]
 forcing_rows=iter((p/'energy43-parent-forcing.txt').read_text().splitlines());phase=OpenStream((p/'energy43-parent-phase.bin').read_bytes());initial=Record((p/'energy43-parent-initial.bin').read_bytes())
 maximum_cell=D(0);maximum_phase=D(0);counts=[0,0,0];parent_statuses={};soil_count=phase_count=0;last_soil=None
 with localcontext() as ctx,(p/'energy43-parent-soil.txt').open() as source:
  ctx.prec=100;source=iter(source)
  for row in roles:
   assert len(row)==10;ident,stage,serial,phase_serial,soil_status,initial_status,phase_status=map(int,row[:7]);assert 1<=ident<=len(contacts) and stage in [0,1,2]
   counts[stage]+=1;v=list(map(float,contacts[ident-1][3:]));assert len(v)==25
   time,dt,l0,i0,t0,l1,i1,t1,k,contact_t=v[:10]
   c=dict(cp=cp,tmin=tmin,tmax=tmax,known=1,owner=1,liquid=l0,ice=i0,t=t0,tk=1,snow=0.,rain=0.,snow_t=0.,rain_t=0.,subl=v[19],retention=1.,fk=1,fo=1,sk=0,rk=0)
   f=dict(shortwave=optical[0]*dt,longwave=optical[1]*dt,albedo=optical[2],emissivity=optical[3],sigma=optical[4],air_contact=optical[5]*dt,seconds=86400.*dt,air_t=15.)
   if stage==0:
    assert ident==counts[0];iv=initial.phase();assert iv['status']==initial_status==0 and iv['candidate_available'] and row[8]=='T'
    prior=[l0,i0,t0];near(iv['candidate'],graph(EX(l0)+EX(i0),inventory(prior,cp),cp,tmin,tmax))
    value=inventory(iv['candidate'],cp)-inventory(prior,cp);assert abs(value)<=D('1e-5') and abs(EX(iv['ledger']['energy_column'])-value)<D('1e-20')
   elif stage==1:
    h=next(source).split();soil_count+=1;assert h==['ENERGY08_STEP',str(soil_count),'1'] and serial==soil_count
    q=read_request(source);sr=read_result(source,len(q['dz']));assert sr['status']==soil_status and sr['produced']==(row[7]=='T');last_soil=(ident,serial,q,sr)
    assert sr['produced'] and soil_status==0
    independent=E08.solve(q,sr['temperature']);res=max(abs(D(x)) for x in independent['cell_residual']);assert res<=D('1e-9') and abs(D(independent['column_residual']))<=D('1e-9');maximum_cell=max(maximum_cell,res)
   else:
    phase_count+=1;assert phase_serial==phase_count and last_soil and last_soil[:2]==(ident,serial);q,sr=last_soil[2:];fr=next(forcing_rows).split();assert len(fr)==13 and list(map(int,fr[:3]))==[ident,phase_serial,serial]
    actual=list(map(float,fr[3:10]));assert actual[:4]==[0.,0.,0.,0.] and actual[5:]==[c['subl'],1.] and fr[10:]==['T','F','F']
    qa,_=atmosphere(f,EX(q['contact_t'][0]));contact=D(10000)*EX(k)*(EX(sr['temperature'][0])-EX(q['contact_t'][0]));assert actual[4]==float(qa+contact);c['heat']=actual[4]
    packet=phase.result();assert packet['status']==phase_status and packet['candidate_available']==(row[9]=='T');parent_statuses[str(phase_status)]=parent_statuses.get(str(phase_status),0)+1
    check=qualify(dict(name='actual-application-parent-'+str(phase_count),status=phase_status,input=c),packet)
    if packet['candidate_available']:maximum_phase=max(maximum_phase,abs(D(check['independent_full_energy_residual_J_m2'])))
  assert counts[0]==len(contacts) and counts[1]==soil_count and counts[2]==phase_count
  assert initial.at==len(initial.body) and phase.at==len(phase.body) and next(source,None) is None and next(forcing_rows,None) is None
 return dict(status='ALL_REAL_APPLICATION_E42_INITIAL_SOIL_AND_OPEN_PHASE_PARENTS_INDEPENDENT_PASS',actual_solver_invocations=counts[0],actual_soil_parents=soil_count,actual_open_phase_parents=phase_count,phase_status_counts=parent_statuses,maximum_soil_cell_J_cm2=str(maximum_cell),maximum_open_parent_energy_J_m2=str(maximum_phase),all_parent_graphs_and_ledgers_rebuilt=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
