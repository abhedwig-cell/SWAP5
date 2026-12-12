"""Coherent cancelled-port, native history and full-energy controls; no models."""
import argparse,contextlib,copy,io,json,struct
from pathlib import Path
from fractions import Fraction as F
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science90 import read_joint90 as reader

def pack(w):return struct.pack('<'+'Q'*len(w),*w)
def double(v):return struct.unpack('<Q',struct.pack('<d',v))[0]
def quad_words(value):
 v=F(value);sign=int(v<0);v=abs(v)
 if not v:return [0,0]
 e=v.numerator.bit_length()-v.denominator.bit_length()
 if F(2)**e>v:e-=1
 assert -16382<=e<=16383
 scaled=v/F(2)**(e-112);q,r=divmod(scaled.numerator,scaled.denominator)
 if 2*r>scaled.denominator or (2*r==scaled.denominator and q%2):q+=1
 if q==1<<113:q>>=1;e+=1
 bits=(sign<<127)|((e+16383)<<112)|(q-(1<<112));return [bits&reader.MASK,bits>>64]
def setq(w,at,value):w[at:at+2]=quad_words(value)
def rowq(row,key,values):row[key]=[f'{w:016x}' for v in values for w in quad_words(v)]
def reseal(w):w[-1]=reader.checksum(w[:-1]);return pack(w)

def main(directory,output):
 actor=git('rev-parse','HEAD').decode().strip();original=reader.physical.inventory(directory)
 with contextlib.redirect_stdout(io.StringIO()):baseline=reader.main(directory,None)
 b=json.loads((directory/'BUILD.json').read_bytes());bindings=json.loads(git('show',reader.BASE+':tests/nomacro_science89/ROOT_PACKET_BINDINGS_V1.json'));roots=reader.RetainedRoots89(b.get('input_context','local-'+b['optimization']),bindings)
 folder=directory/'frozen-hot';row=reader.parse90((directory/'frozen_hot.stdout').read_bytes(),'hot')[1];case=roots.case(0);case['row']=row
 before=(folder/'step1-before.bin').read_bytes();after=(folder/'step1-accepted.bin').read_bytes();reqraw=(folder/'step1-leaf-request.bin').read_bytes();resraw=(folder/'step1-leaf-result.bin').read_bytes();req=reader.physical.request(reqraw);res=reader.physical.result(resraw);refused=[]
 def reject(label,fn):
  try:fn()
  except (AssertionError,ValueError,OverflowError):refused.append(label)
  else:raise AssertionError(('joint corruption accepted',label))
 def balance(case=case,req=req,res=res,after=after):return reader.joint_balance(copy.deepcopy(case),copy.deepcopy(req),copy.deepcopy(res),before,after,{})
 w=reader.physical.words(after)
 for label,edit in [('schema',lambda v:v.__setitem__(1,2)),('context',lambda v:v.__setitem__(13,v[13]^1)),('leaf_temperature_outside_domain',lambda v:v.__setitem__(4,double(51.))),('nonfinite_leaf_temperature',lambda v:v.__setitem__(4,double(float('nan')))),('negative_root_mass',lambda v:setq(v,9,F(-1))),('root_vapor_mass_mismatch',lambda v:setq(v,9,reader.quad(v,9)+F(1,1000))),('root_leaf_energy_mismatch',lambda v:setq(v,5,reader.quad(v,5)+F(1,1000))),('missing_leaf_history_at_positive_generation',lambda v:v.__setitem__(slice(3,13),[0]*10))]:
  bad=list(w);edit(bad);body=reseal(bad);reject('coherent_native:'+label,lambda body=body:reader.joint_native(body))
 bad=list(w);bad[-1]^=1;reject('native_checksum',lambda:reader.joint_native(pack(bad)))
 for label,at,value in [('clamped_negative_root_enthalpy',17,abs(float(reader.physical.rational([res['words'][17]])[0]))),('missing_leaf_air',18,0.),('missing_leaf_vapor',19,0.),('wrong_leaf_temperature',16,30.),('whole_crop_promotion',9,1),('whole_model_promotion',10,1)]:
  v=list(res['words']);v[at]=double(value) if at>=16 else value;bad=reader.physical.result(pack(v));reject('leaf:'+label,lambda bad=bad:balance(res=bad))
 for label,at,value in [('unknown_donor_phase',29,0),('forcing_unknown',4,0),('unqualified_cold_leaf',19,double(-1.)),('unsigned_donor',27,double(abs(float(reader.physical.rational(req['donor'])[0]))))]:
  v=list(req['words']);v[at]=value;bad=reader.physical.request(pack(v));reject('request:'+label,lambda bad=bad:balance(req=bad))
 # Coherently forge two internal port histories with equal/opposite heat errors:
 # candidate checksum, cumulative fields and published increments all agree.
 # The combined scalar energy still cancels; independent actual-root binding
 # must reject the physically false primitive, before any scalar promotion.
 for label,channels,transform in [('cancelled_internal_heat_ports',[0,1],lambda a:[a[0]+F(1,1000),a[1]-F(1,1000)]),('cancelled_root_vapor_mass_unit_error',[2,3],lambda a:[10*a[0],10*a[1]])]:
  altered=copy.deepcopy(case);v=list(w);inc=reader.quads(altered['row']['JOINT_INCREMENT']);new=transform([inc[j] for j in channels])
  for j,value in zip(channels,new):setq(v,5+2*j,value);inc[j]=reader.quad(v,5+2*j)
  rowq(altered['row'],'JOINT_INCREMENT',inc);rowq(altered['row'],'JOINT_BOOK1',[reader.quad(v,5+2*j) for j in range(4)]);body=reseal(v)
  reader.joint_native(body) # must survive structure/history and scalar gates
  reject('coherent_primitive:'+label,lambda altered=altered,body=body:balance(case=altered,after=body))
 for label,key,channel,delta in [('root_heat_added_as_exterior_again','JOINT_EXTERIOR1',0,F(-1,100)),('root_mass_counted_exterior_again','JOINT_EXTERIOR1',1,F(1,1000)),('actual_native_stock_forged','JOINT_STOCK1',0,F(1)),('native_fixed_origin_residual_forged','JOINT_NATIVE_COMBINED_RESIDUAL',0,F(1)),('missing_cumulative_root_receipt','JOINT_BOOK1',0,F(1,1000))]:
  altered=copy.deepcopy(case);q=reader.quads(altered['row'][key]);q[channel]+=delta;rowq(altered['row'],key,q);reject('joint:'+label,lambda altered=altered:balance(case=altered))
 altered=copy.deepcopy(case);v=reader.binary64(altered['row']['CALORIC_CONDUCTION']);v[1]+=1;altered['row']['CALORIC_CONDUCTION']=[struct.pack('>d',float(x)).hex() for x in v];reject('local_interior_heat_error_cancels_in_column',lambda:balance(case=altered))
 assert len(refused)==27 and len(set(refused))==27
 with contextlib.redirect_stdout(io.StringIO()):after_report=reader.main(directory,None)
 assert baseline==after_report and original==reader.physical.inventory(directory) and actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 r=dict(status='TWENTY_SEVEN_COHERENT_JOINT_HISTORY_SIGNED_INTERNAL_PORT_AND_COMPLETE_ENERGY_CORRUPTIONS_REFUSED',actual_reader=actor,actual_producer=b['actual_source'],optimization=b['optimization'],refused=refused,count=len(refused),cancelled_port_forgeries_survived_reader_native_frame_scalar_checks_but_failed_independent_port_physics=True,positive_reports_kept_in_memory=True,full_baseline_report_exact_after_controls=True,all_original_source_and_raw_bytes_unchanged=True,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,excluded_pair_actual_selections=0)
 if output is not None:
  assert not output.resolve().is_relative_to(reader.physical.R);body=(json.dumps(r,indent=2)+'\n').encode()
  if output.exists() and output.resolve().is_relative_to(directory.resolve()):assert output.read_bytes()==body
  else:output.write_bytes(body)
 print(json.dumps(r));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
