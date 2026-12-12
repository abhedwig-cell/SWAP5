"""Pure staged-surface predicate body preserved from actual admitted61 observer."""
from decimal import Decimal as D
from tests.nomacro_science60.read import caloric,packet_check,hl,hi,hv,surface_stock,thermal_packet
from tests.nomacro_science57.packet import packet_from_bytes
from tests.nomacro_energy13.run import parse
EX=D.from_float;EL=EX(1e-5);ML=EX(1e-12)
def surface_check(folder,stem,o,b,a,case,properties,soil,f,dt,atm,step):
 p=case['material'][0];maximum=dict(bare_skin_energy=D(0),actual_staged_surface_energy=D(0))
 t1=[cell['temperature']for cell in a['soil']['cell']]
 material=None
 if not o['bare']:material=packet_from_bytes((folder/(stem+'-mix-request.txt')).read_bytes())
 mixed_temperature=D(0)
 if o['bare']:
  assert a['surface']==b['surface']==[0.,0.,0.]and not a['surface_available']and o['phase_calls']==0 and o['phase_status']==-1 and o['phase_stages']==0
  assert o['face']==-f['evaporation']and o['donor_temperature']==t1[0]and o['donor_known']
  skin=atm-o['contact']-EX(f['evaporation'])*(hv(EX(o['surface_temperature']))-hl(p,EX(t1[0])));assert abs(skin-o['skin_residual'])<D('1e-24')and abs(skin)<=EL/64;maximum['bare_skin_energy']=max(maximum['bare_skin_energy'],abs(skin))
 else:
  assert o['phase_calls']==o['iterations']and o['phase_status']==0 and o['phase_stages']==4
  lines=(folder/(stem+'-phase-actual-interface.txt')).read_text().splitlines();assert lines[0].split()==['0','4','T','T'];prior=list(map(float,lines[1].split()));mixed=list(map(float,lines[2].split()));sub=list(map(float,lines[3].split()));heated=list(map(float,lines[4].split()));exports=list(map(float,lines[5].split()));after=lines[6].split()
  assert prior[:3]==b['surface']and heated[2]==exports[0]==o['surface_temperature']and heated[3]==o['face']and exports[1]==f['sublimation']and mixed[2]==exports[2]
  assert list(map(float,after[:3]))==a['surface']and(after[3]=='T')==a['surface_available'];mixed_temperature=EX(mixed[2])
  for part in('mix','sublimation','drain'):packet_check(folder,stem+'-'+part)
  mq=packet_from_bytes((folder/(stem+'-mix-request.txt')).read_bytes());sq=packet_from_bytes((folder/(stem+'-sublimation-request.txt')).read_bytes());dq=packet_from_bytes((folder/(stem+'-drain-request.txt')).read_bytes())
  assert mq['m0']==[[b['surface'][0]],[0.],[b['surface'][1]]]and mq['m1']==[[mixed[0]],[0.],[mixed[1]]]and mq['source_in']==[[f['rain']],[0.],[f['snow']]]
  assert sq['m0']==mq['m1']and sq['m1']==[[sub[0]],[0.],[sub[1]]]and sq['source_out']==[[0.],[f['sublimation']],[0.]]and sq['heat']==[mixed[3]]
  assert dq['m0']==[[heated[0]],[0.],[heated[1]]]and dq['m1']==[[a['surface'][0]],[0.],[a['surface'][1]]]and dq['source_out']==[[o['face']],[0.],[0.]]and dq['t0']==dq['t1']==[heated[2]]
  caloric(thermal_packet(material,sub,heated,sub[3]),parse(folder/(stem+'-thermal-ledger.txt')))
  for endpoint in(mixed,sub,heated):assert min(endpoint[:2])>=0 and not(endpoint[0]>0 and endpoint[1]>0 and endpoint[2]!=0)
  staged=surface_stock(p,a['surface'])-surface_stock(p,b['surface'])-EX(f['rain'])*hl(p,EX(f['rain_T']))-EX(f['snow'])*hi(p,EX(f['snow_T']))-EX(prior[3])+EX(exports[1])*hv(EX(exports[2]))+EX(o['face'])*hl(p,EX(exports[0]))
  assert abs(staged)<=EL and abs(staged-EX(exports[3]))<EL/16;maximum['actual_staged_surface_energy']=max(maximum['actual_staged_surface_energy'],abs(staged))
  assert abs(EX(prior[3])+o['contact']-o['atmosphere']+o['atmosphere_residual']-o['heat_rounding'])<D('1e-24')
  assert abs(o['face']-max(0.,heated[0]-properties['retention']*heated[1]))<1e-14
  if o['face']>0:assert o['donor_known']and o['donor_temperature']==heated[2]
  if step==2:assert not a['surface_available']and a['surface']==[0.,0.,0.]and o['surface_temperature']>0 and EX(o['face'])*hl(p,EX(o['surface_temperature']))>D(1000)
 return mixed_temperature,maximum
