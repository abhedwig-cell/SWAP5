"""Independent exact caloric, local water, signed-port and full joint native read."""
import argparse,copy,json,struct
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science90.build_joint90 import scope,BASE
from tests.nomacro_science89 import read_leaf89 as physical
from tests.nomacro_science89.retained_roots89 import RetainedRoots89
from tests.nomacro_science75.read_cold75 import parse,binary64,quads,quad
from tests.nomacro_science87.read_persistent87 import native as soil_native
EL=F(1,10**5);ML=F(1,10**12);U=F(2)**-112
PRODUCER='fdd4b916c135ae4be23965beedb599be00c8c1d2'
MAGIC=0x53354A4F494E5439;MASK=(1<<64)-1

def checksum(w):
 v=MAGIC
 for x in w:v=(((v<<7)|(v>>57))&MASK)^x
 return v

def joint_native(body):
 w=physical.words(body);assert len(w)>=23 and w[:2]==[MAGIC,1];n=w[2]
 assert len(w)==n+22 and w[3] in [0,1] and checksum(w[:-1])==w[-1]
 assert struct.pack('<8Q',*w[13:21])==b'8721'*16
 soil=struct.pack('<'+'Q'*n,*w[21:21+n]);parts=soil_native(soil);generation=parts[4][3]
 book=[quad(w,5+2*j) for j in range(4)];temp=physical.rational([w[4]])[0]
 assert bool(w[3])==(generation>0)
 if w[3]:assert 0<=temp<=50 and min(book[2:])>0
 else:assert temp==0 and book==[0]*4
 assert abs(book[0]+book[1])<=EL/16 and abs(book[2]-book[3])<=ML/16
 return dict(words=w,soil=soil,soil_parts=parts,book=book,temperature=temp,generation=generation)

def parse90(raw,mode):
 text=raw.decode();lines=text.splitlines();markers=[line.split() for line in lines if line.split() and line.split()[0]=='ACTUAL90_JOINT_TRIAL_START']
 expected=5 if mode=='hot' else 1;assert len(markers)==expected and [int(v[1]) for v in markers]==list(range(1,expected+1))
 records=parse('\n'.join(line for line in lines if line.split() and line.split()[0]!='ACTUAL90_JOINT_TRIAL_START'))
 assert records[max(records)]['ACTUAL90_PROCESS_COUNTS']==(['5','1','1','3'] if mode=='hot' else ['1','0','0','1'])
 assert records[max(records)]['BOUNDED90_JOINT_TRANSACTION_NO_WHOLE_CROP_OR_SWAP_CLAIM']==[]
 return records

def rounding(m,label,actual,expected,terms,factor=8):
 error=abs(actual-expected);bound=factor*U*sum(map(abs,terms));assert error<=bound,(label,float(error),float(bound))
 m[label]=max(m.get(label,F(0)),error);m[label+'_forward_bound']=max(m.get(label+'_forward_bound',F(0)),bound)

def joint_balance(case,req,res,before,after,cumulative):
 row=case['row'];a,b=joint_native(before),joint_native(after);assert a['soil']==case['before'] and b['soil']==case['after'] and b['generation']==a['generation']+1
 leaf=physical.leaf_balance(req,res);out=physical.soil_leaf_balance(case,leaf,cumulative);maxima=dict(leaf['maxima']);maxima.update(out['maxima'])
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

def main(directory,output):
 actor,selection,_=scope();original=physical.inventory(directory);b=json.loads((directory/'BUILD.json').read_bytes());native=bool(b.get('native_actor',False));producer=b['actual_source'];assert len(producer)==40 and (native or producer==PRODUCER)
 assert b['status']==('NATIVE90_' if native else 'LOCAL90_')+'PERSISTENT_SOIL_SKIN_COLD_ROOT_WARM_LEAF_HOT_COLD_AND_POST_SOIL_LEAF_REFUSAL_EXECUTED_INDEPENDENT_READ_PENDING'
 assert b['actual_compiles']==(45 if native else 5) and len(b['reused_objects'])==(0 if native else 40) and b['actual_links']==1 and b['actual_model_processes']==6 and b['committed_intervals']==10 and b['actual_joint_trial_calls']==14
 assert b['source_sha256']==selection['source_sha256']=={p:H(v) for p,v in blobs(producer,b['source_sha256']).items()}
 dependencies=['tests/nomacro_science71/git_bytes.py','tests/nomacro_science75/read_cold75.py','tests/nomacro_science87/read_persistent87.py','tests/nomacro_science87/original_native87.py','tests/nomacro_science89/read_leaf89.py','tests/nomacro_science89/retained_roots89.py']
 assert blobs(actor,dependencies)==blobs(BASE,dependencies)
 assert H((directory/'persistent_joint90.exe').read_bytes())==b['executable_sha256']
 kinds=['compile_'+str(j) for j in range(45 if native else 5)]+['link']+[s+'_'+m for s in ['frozen','mixed'] for m in ['hot','cold2','cold3']];assert [e['kind'] for e in b['events']]==kinds
 for e in b['events']:
  assert e['returncode']==0
  for stream in ['stdout','stderr']:assert H((directory/(e['kind']+'.'+stream)).read_bytes())==e[stream+'_sha256']
 context=b['input_context'] if native else 'local-'+b['optimization'];prior_prefix='' if native else context+'/'
 if native:
  from tests.nomacro_science90.native_prior90 import OriginalLeaf89,original_soil87,check_original_soil_descriptor90
  prior=original_soil87(context,b['optimization']);oldleaf=OriginalLeaf89(context);leaf_read=oldleaf.read
  assert b['all45_objects_fresh_current_compiler'] and b['no_compiler_product_ABI_reuse'] and b['compiler_identity_queries']
  check_original_soil_descriptor90(b['original_native87_provider'],prior.descriptor)
 else:
  prior=RetainedArchive(selection['qualified_local87']);p89=json.loads(git('show',BASE+':integration/nomacro-science89/CURRENT_CUSTODY_V1.json'));oldleaf=RetainedArchive(p89['local89']);leaf_read=lambda n:oldleaf.read(context+'/'+n)
 bindings=json.loads(git('show',BASE+':tests/nomacro_science89/ROOT_PACKET_BINDINGS_V1.json'));roots=RetainedRoots89(context,bindings)

 maxima={};rows=[];counts=dict(committed_intervals=0,local_cells=0,post_soil_leaf_refusals=0,exact_direct_retry_images=0,stale_refusals=0,forged_refusals=0,exact_own_cold_joint_image_pairs=0,exact_retained87_soil_images=0,exact_retained89_leaf_request_result_images=0)
 for sn,scenario in enumerate(['frozen','mixed']):
  hot_cumulative={};hot_after={};cold_cumulative=None
  for mode,steps in [('hot',[1,2,3]),('cold2',[2]),('cold3',[3])]:
   records=parse90((directory/(scenario+'_'+mode+'.stdout')).read_bytes(),mode);folder=directory/(scenario+'-'+mode)
   if mode=='cold2':cold_cumulative=copy.deepcopy(hot_after[1])
   cumulative=hot_cumulative if mode=='hot' else cold_cumulative
   for step in steps:
    row=records[step];index=sn*3+step-1;case=roots.case(index)
    # Root packets are the six HOT references; diagnostics must instead bind
    # the actual matching original hot/cold process. Only hot step2 executes
    # the six read-only observer-binding controls. Cold processes execute zero.
    oldrow=parse(prior.read(prior_prefix+scenario+'_'+mode+'.stdout').decode())[step]
    before=(folder/f'step{step}-before.bin').read_bytes();after=(folder/f'step{step}-accepted.bin').read_bytes();a,c=joint_native(before),joint_native(after)
    assert a['soil']==(folder/f'step{step}-soil-before.bin').read_bytes()==case['before'] and c['soil']==(folder/f'step{step}-soil-accepted.bin').read_bytes()==case['after']
    for kind,image in [('before',a['soil']),('accepted',c['soil'])]:assert image==prior.read(prior_prefix+folder.name+f'/step{step}-{kind}.bin');counts['exact_retained87_soil_images']+=1
    shared=(set(oldrow)&set(row))-{'STALE_AND_FORGED_REFUSALS'}
    for key in shared:assert row[key]==oldrow[key],('actual original soil primitive changed',scenario,mode,step,key)
    case['row']=row;case['before']=a['soil'];case['after']=c['soil']
    req_raw=(folder/f'step{step}-leaf-request.bin').read_bytes();res_raw=(folder/f'step{step}-leaf-result.bin').read_bytes();assert req_raw==leaf_read(f'case{index+1}-before.bin') and res_raw==leaf_read(f'case{index+1}-result.bin');counts['exact_retained89_leaf_request_result_images']+=2
    r=joint_balance(case,physical.request(req_raw),physical.result(res_raw),before,after,cumulative)
    for k,v in r['maxima'].items():maxima[k]=max(maxima.get(k,F(0)),v)
    assert row['STALE_AND_FORGED_REFUSALS']==['1','4'];counts['stale_refusals']+=1
    for j in range(1,5):
     forged=(folder/f'step{step}-forged{j}-request.bin').read_bytes()
     try:joint_native(forged)
     except AssertionError:counts['forged_refusals']+=1
     else:raise AssertionError(('reader accepted forged joint frame',scenario,mode,step,j))
    if mode=='hot':hot_after[step]=copy.deepcopy(cumulative)
    else:
     hot=directory/(scenario+'-hot')
     for kind in ['before','accepted']:assert (hot/f'step{step}-{kind}.bin').read_bytes()==(folder/f'step{step}-{kind}.bin').read_bytes();counts['exact_own_cold_joint_image_pairs']+=1
     assert cumulative==hot_after[step]
    if mode=='hot' and step==1:
     assert row['ACTUAL90_POST_SOIL_LEAF_REFUSAL']==['9005','0','8902','1','1','0'] and row['ACTUAL90_EXACT_DIRECT_RETRY_AFTER_LEAF_REFUSAL']==['1']
     assert (folder/f'step{step}-leaf-refusal-state.bin').read_bytes()==before and (folder/f'step{step}-direct-retry.bin').read_bytes()==after
     counts['post_soil_leaf_refusals']+=1;counts['exact_direct_retry_images']+=1
    counts['committed_intervals']+=1;counts['local_cells']+=2;rows.append(dict(scenario=scenario,mode=mode,step=step,complete_before_sha256=H(before),complete_accepted_sha256=H(after),actual_leaf_temperature_C=float(c['temperature']),combined_independent_fixed_origin_exterior_J_m2=r['independent']['combined_independent_fixed_origin_exterior_J_m2']))
 assert counts==dict(committed_intervals=10,local_cells=20,post_soil_leaf_refusals=2,exact_direct_retry_images=2,stale_refusals=10,forged_refusals=40,exact_own_cold_joint_image_pairs=8,exact_retained87_soil_images=20,exact_retained89_leaf_request_result_images=20)
 assert original==physical.inventory(directory) and actor==scope()[0]
 r=dict(status=('BOUNDED_NATIVE90_' if native else 'BOUNDED_LOCAL90_')+'PERSISTENT_SOIL_SKIN_COLD_LIQUID_ROOT_WARM_DRY_LEAF_COMPLETE_ENERGY_AND_COLD_REFUSAL_RETRY_READ_PASS',actual_reader=actor,actual_producer=producer,native_actor=native,optimization=b['optimization'],source_sha256=b['source_sha256'],counts=counts,maxima={k:float(v) for k,v in maxima.items()},rows=rows,bounded_persistent_joint_worker_for_this_profile_qualified=True,native_four_qualified=False,all_prior_source_and_raw_bytes_unchanged=True,root_liquid_mass_and_signed_enthalpy_internal_once=True,actual_new_joint_soil_skin_heat_trial_periods=14,old_separate_baseline_periods_repeated=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',production_B1_heat_defect_established=False,universal_private_rollback_qualified=False,runtime_robustness_qualified=False,excluded_pair_actual_selections=0)
 if output is not None:
  assert not output.resolve().is_relative_to(physical.R);body=(json.dumps(r,indent=2)+'\n').encode()
  if output.exists() and output.resolve().is_relative_to(directory.resolve()):assert output.read_bytes()==body
  else:output.write_bytes(body)
 print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
