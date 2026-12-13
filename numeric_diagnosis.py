"""Read retained actual words and localize first divergence, no models/builds."""
import argparse,io,json,pathlib,struct,sys,zipfile
R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');W=pathlib.Path(__file__).parent;sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import RetainedArchive,H,git
from tests.nomacro_science102.evidence import LogicalPath
from app.soil_energy08.protocol import frames
from tests.nomacro_science108.fresh_native import binary_image
CODE='7b7142b61829361e268054a0b7ff600204cd9996';META='59e9e83ef5241d30a95d8469245cd4911225e83b'
PAIRS=[('local-O0','local-O2'),('Windows-O0','Windows-O2'),('Ubuntu-O0','Ubuntu-O2'),('local-O0','Windows-O0'),('local-O2','Windows-O2'),('Windows-O0','Ubuntu-O0'),('Windows-O2','Ubuntu-O2')]

def different(a,b,path=''):
 if type(a) is float and type(b) is float:
  x,y=struct.pack('!d',a),struct.pack('!d',b)
  if x==y:return None
  def ordered(v):q=int.from_bytes(v,'big');return (~q)&((1<<64)-1) if q>>63 else q|(1<<63)
  return dict(path=path,left=a,right=b,left_binary64=x.hex(),right_binary64=y.hex(),absolute_difference=abs(a-b),ordered_binary64_word_distance=abs(ordered(x)-ordered(y)))
 if isinstance(a,dict):
  assert set(a)==set(b)
  for k in a:
   q=different(a[k],b[k],path+'/'+k)
   if q:return q
 elif isinstance(a,(list,tuple)):
  if len(a)!=len(b):return dict(path=path,left_length=len(a),right_length=len(b))
  for k,(x,y) in enumerate(zip(a,b)):
   q=different(x,y,path+'/'+str(k))
   if q:return q
 elif a!=b:return dict(path=path,left=a,right=b)
 return None

def different_numeric(a,b,path=''):
 if type(a) is float and type(b) is float:
  x,y=struct.pack('!d',a),struct.pack('!d',b)
  if a==b:return None
  def ordered(v):q=int.from_bytes(v,'big');return (~q)&((1<<64)-1) if q>>63 else q|(1<<63)
  return dict(path=path,left=a,right=b,left_binary64=x.hex(),right_binary64=y.hex(),absolute_difference=abs(a-b),ordered_binary64_word_distance=abs(ordered(x)-ordered(y)))
 if isinstance(a,dict):
  assert set(a)==set(b)
  for k in a:
   q=different_numeric(a[k],b[k],path+'/'+k)
   if q:return q
 elif isinstance(a,(list,tuple)):
  if len(a)!=len(b):return dict(path=path,left_length=len(a),right_length=len(b))
  for k,(x,y) in enumerate(zip(a,b)):
   q=different_numeric(x,y,path+'/'+str(k))
   if q:return q
 elif a!=b:return dict(path=path,left=a,right=b)
 return None

def sequence(reader,prefix):
 raw=reader(prefix+'/energy08-trace.txt');surface=reader(prefix+'/energy24-surface.txt');f=list(frames(LogicalPath(reader,prefix)/'energy08-trace.txt'));rows=surface.decode().splitlines();assert len(rows)==len(f)*4
 result=[];keys=set()
 for i,(t,dt,c,r) in enumerate(f):
  assert r['status']==0;key=struct.pack('!dd',t,dt);assert key not in keys;keys.add(key)
  s=tuple(tuple(map(float,rows[4*i+j].split())) for j in [1,2,3]);result.append(dict(key=key,t=t,dt=dt,request=c,response=r,surface=s))
 return result,dict(soil_trace_bytes=len(raw),soil_trace_sha256=H(raw),surface_bytes=len(surface),surface_sha256=H(surface),accepted_frames=len(f))

def compare(a,b):
 left,right=a,b;aa={q['key']:q for q in a};bb={q['key']:q for q in b};shared=set(aa)&set(bb)
 result=dict(left_frames=len(a),right_frames=len(b),exact_time_step_pairs=len(shared),unpaired_left=len(set(aa)-set(bb)),unpaired_right=len(set(bb)-set(aa)),groups={})
 timeline=next((i for i,(x,y) in enumerate(zip(a,b)) if x['key']!=y['key']),None)
 result['first_ordinal_timeline_divergence']=None if timeline is None else dict(index=timeline,left_time=a[timeline]['t'],left_step=a[timeline]['dt'],right_time=b[timeline]['t'],right_step=b[timeline]['dt'])
 groups=['request','surface']+['response/'+k for k in a[0]['response']]
 def value(q,group):return q['response'][group.split('/',1)[1]] if group.startswith('response/') else q[group]
 for group in groups:
  unequal=0;first=None;unequal_same_request=0;numeric_unequal=0;zero_only=0;first_numeric=None
  for x in a:
   if x['key'] not in shared:continue
   y=bb[x['key']];vx,vy=value(x,group),value(y,group)
   if binary_image(vx)==binary_image(vy):continue
   unequal+=1
   if vx==vy:zero_only+=1
   else:
    numeric_unequal+=1
    if first_numeric is None:first_numeric=dict(time=x['t'],step=x['dt'],word=different_numeric(vx,vy,group),actual_request_numerically_equal=x['request']==y['request'],complete_operator_and_caller_state_equality_established=False)
   same_request=binary_image(x['request'])==binary_image(y['request']);unequal_same_request+=same_request
   if first is None:first=dict(time=x['t'],step=x['dt'],word=different(vx,vy,group),actual_request_equal=same_request,complete_operator_and_caller_state_equality_established=False)
  result['groups'][group]=dict(unequal_exact_time_step_pairs=unequal,unequal_with_equal_actual_request=unequal_same_request,first_difference=first,numerically_unequal_exact_time_step_pairs=numeric_unequal,signed_zero_only_unequal_pairs=zero_only,first_numerically_unequal_value=first_numeric)
 result['numeric_comparison_role']='DIAGNOSTIC_ONLY_PYTHON_FINITE_NUMERIC_EQUALITY_SIGNED_ZERO_BITS_STILL_RETAINED_NO_NEW_EQUIVALENCE_TOLERANCE';result['source_level_cause']='NOT_ESTABLISHED_BY_OBSERVATION_ALONE';return result

def main(source_ref):
 assert git('show',source_ref+':numeric_diagnosis.py')==pathlib.Path(__file__).read_bytes();actor=git('rev-parse','HEAD').decode().strip();assert actor==META and not git('status','--porcelain')
 for path in ['app','src','reference']:assert git('rev-parse',CODE+':'+path)==git('rev-parse',META+':'+path)
 pins=json.loads(git('show',CODE+':integration/nomacro-science108/CURRENT_CUSTODY_V1.json'));local=RetainedArchive(pins['local108']);native=RetainedArchive(pins['native108']);cut=json.loads(native.read('audit/ORIGINAL_NATIVE108_HTTP_CUSTODY_V1.json'));fresh=native.manifest['qualification'];role=fresh['actual_controlled_input_role'];assert not role['new_values_invented_in108'] and not role['field_measurement_or_historical_equivalence_claimed'];seq={};contexts={}
 for opt in ['O0','O2']:
  name='local-'+opt;contexts[name]={}
  for kind in ['full','cold']:seq[name,kind],contexts[name][kind]=sequence(local.read,'audit/public-'+opt+'-v1/selected/'+kind+'/original')
 for ar in cut['artifacts']:
  raw=native.read('original-http/'+str(ar['id'])+'.zip');assert H(raw)==ar['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;host='Windows' if 'windows' in ar['name'] else 'Ubuntu'
  for n,sha in role['all_actual_controlled_input_hashes_exact'].items():assert H(z.read('inputs/case/'+n))==sha
  assert H(z.read('inputs/energy24.dat'))==role['forcing_sha256']
  for opt in ['O0','O2']:
   name=host+'-'+opt;contexts[name]=dict(original_HTTP_id=ar['id'],original_HTTP_sha256=ar['sha256'])
   for kind in ['full','cold']:seq[name,kind],contexts[name][kind]=sequence(z.read,opt+'/public/selected/'+kind+'/original')
 result=dict(status='BEFORE_SELECTED_EXACT_WORD_CROSS_PROFILE_DIAGNOSIS109',actual_reader_recipe_source=source_ref,actual_reader_recipe_sha256=H(pathlib.Path(__file__).read_bytes()),actual_application_source=CODE,actual_metadata_source=META,scientific_custody=pins,original_input_role=role,contexts=contexts,comparisons={},model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',source_level_cause='NOT_ESTABLISHED',root_task_active=True,excluded_pair_actual_selections=0)
 def save():(W/'DIAGNOSIS109_NUMERIC_AND_SIGNED_ZERO_V2.json').write_text(json.dumps(result,indent=2)+'\n')
 save()
 for left,right in PAIRS:
  for kind in ['full','cold']:result['comparisons'][left+'--'+right+'--'+kind]=compare(seq[left,kind],seq[right,kind]);save()
 assert len(result['comparisons'])==14 and actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');result['status']='SELECTED_SEVEN_PROFILE_PAIRS_FULL_AND_COLD_STRICT_BITS_PLUS_NUMERIC_AND_SIGNED_ZERO_DIAGNOSIS_READ_COMPLETE_NO_SCIENTIFIC_PROMOTION';save();print(json.dumps(dict(status=result['status'],profile_pairs=7,sequence_pairs=14,source_level_cause=result['source_level_cause'],model_executions=0,compiler_executions=0)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source-ref',required=True);main(p.parse_args().source_ref)
