"""Read actual malformed/unknown phase requests and exact post-refusal retries."""
import copy,math,struct,sys
from tests.nomacro_science71.git_bytes import H
def bit(v):return struct.unpack('<Q',struct.pack('<d',v))[0]
def value(v):return struct.unpack('<d',struct.pack('<Q',v))[0]
def validate_negatives(directory):
 from tests.nomacro_science89.read_leaf89 import request,result
 base=request((directory/'case1-before.bin').read_bytes());reference=(directory/'case1-result.bin').read_bytes();rows=[]
 labels=['unknown_or_nonliquid_phase','missing_phase_array','wrong_phase_shape','missing_donor_authority','missing_forcing_authority','missing_caloric_range','missing_water_authority','undeclared_liquid_transport','other_storage_or_heat_active','undeclared_warm_dry_leaf','nonfinite_donor','nonfinite_radiation','wrong_donor_shape','wrong_root_shape','wrong_soil_shape','negative_root_withdrawal','root_exceeds_actual_soil_withdrawal','transpiration_does_not_match_root','negative_air_contact','negative_transpiration','donor_below_declared_range','donor_above_declared_range','invalid_leaf_caloric_range','unqualified_donor_caloric_range','unanchored_massless_leaf','leaf_temperature_below_range','leaf_temperature_above_range','nonfinite_leaf_range','negative_soil_withdrawal','unallocated_donors','unallocated_roots','unallocated_soil_withdrawal','finite_forcing_overflows_binary64_leaf_temperature']
 statuses=[8902,8901,8901,8901,8901,8901,8901,8902,8902,8902,8901,8901,8901,8901,8901,8901,8903,8903,8901,8901,8902,8902,8902,8902,8904,8902,8902,8901,8901,8901,8901,8901,8902]
 for k in range(1,34):
  stem='negative'+str(k);before=(directory/(stem+'-before.bin')).read_bytes();assert before==(directory/(stem+'-after.bin')).read_bytes();actual=request(before);expected=copy.deepcopy(base)
  if k==1:expected['phase'][0]=0
  elif k==2:expected['phase']=None
  elif k==3:expected['phase']=[1]
  elif k in [4,5,6,7,8,9,10]:expected['flags'][{4:2,5:0,6:3,7:1,8:6,9:5,10:4}[k]]=int(k==9)
  elif k in [11,12]:
   field,at=('donor',0) if k==11 else ('scalar',0);word=actual[field][at];assert math.isnan(value(word)) and word&(1<<51);expected[field][at]=word
  elif k==13:expected['donor']=[bit(-.02)]
  elif k==14:expected['root']=[bit(1e-6)]
  elif k==15:expected['soil']=[bit(1e-6)]
  elif k==16:expected['root'][0]=bit(-1e-6)
  elif k==17:expected['root'][0]=bit(2*value(base['soil'][0]))
  elif k==18:expected['scalar'][3]=bit(2*value(base['scalar'][3]))
  elif k==19:expected['scalar'][1]=bit(-.01)
  elif k==20:expected['scalar'][3]=bit(-1e-6)
  elif k==21:expected['donor'][0]=bit(-21.)
  elif k==22:expected['donor'][0]=bit(21.)
  elif k==23:expected['scalar'][4]=bit(-1.)
  elif k==24:expected['scalar'][6]=bit(-21.)
  elif k==25:expected['root']=[bit(0.)]*2;expected['scalar'][3]=expected['scalar'][1]=bit(0.)
  elif k==26:expected['scalar'][0]=bit(-1.)
  elif k==27:expected['scalar'][0]=bit(10.)
  elif k==28:expected['scalar'][5]=bit(float('inf'))
  elif k==29:expected['soil'][0]=bit(-1e-6)
  elif k==30:expected['donor']=None
  elif k==31:expected['root']=None
  elif k==32:expected['soil']=None
  elif k==33:expected['scalar'][0]=bit(sys.float_info.max);expected['scalar'][1]=bit(0.)
  expected['sizes']=[-1 if expected[name] is None else len(expected[name]) for name in ['root','soil','donor','phase']]
  assert {key:v for key,v in actual.items() if key!='words'}=={key:v for key,v in expected.items() if key!='words'},('wrong actual negative request',k)
  raw_result=(directory/(stem+'-result.bin')).read_bytes();r=result(raw_result)
  assert r['words'][4:16]==[statuses[k-1],0,0,0,0,0,0,1901,0,0,0,0] and r['words'][16:]==[0]*6,('partial or incorrectly typed refusal',k)
  retry=(directory/(stem+'-retry.bin')).read_bytes();assert retry==reference
  rows.append(dict(case=k,label=labels[k-1],actual_status=statuses[k-1],actual_request_bytes=len(before),actual_request_sha256=H(before),actual_result_sha256=H(raw_result),direct_retry_sha256=H(retry),request_unchanged=True,partial_value_published=False,full_result_retry_exact=True))
 assert len(rows)==33 and len({r['label'] for r in rows})==33
 return rows
