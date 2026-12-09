"""Independent bit conversion of actual owner snapshots; no model execution."""
import argparse,hashlib,json,pathlib,struct,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy47.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
def convert(body):
 p=0
 def take(n):
  nonlocal p
  assert p+n<=len(body);b=body[p:p+n];p+=n;return b
 def i4():return struct.unpack('<i',take(4))[0]
 def words(b):assert len(b)%8==0;return list(struct.unpack('<'+'q'*(len(b)//8),b))
 ready=i4();identity=take(64);steps=i4();clock=take(8);quad=take(80);assert ready==1
 v=[words(b'S5TW4701')[0],1,34,ready,steps,*words(clock),*words(identity),*words(quad)]
 for _ in range(2):
  allocated=i4();assert allocated==1;n=i4();assert n==34;v.extend([allocated,n,*words(take(n*8))])
 count=i4();v.extend(words(take(count*8)));assert p==len(body);assert len(v)>96
 return v,identity.decode(),struct.unpack('<d',clock)[0]
def emit(probe,retained,output):
 scope=check();result_path=probe/'INDEPENDENT.json';result=json.loads((result_path if result_path.exists() else probe.parent/'OWNER_O0_INDEPENDENT_V1.json').read_bytes());assert result['all_published_owned_state_cache_bytes_exact'] and result['valid_retry_without_owned_restore_exact'] and result['complete_actual_observed_parent_trace_byte_exact'];output.mkdir(exist_ok=False);(output/'INPUT.dat').write_bytes((retained/'inputs-v1/INPUT.dat').read_bytes());rows=[];cases=[];identity=None
 def add(name,v,clock,status,source=None):
  path=output/(name+'.words');b=struct.pack('<'+'q'*len(v),*v);path.write_bytes(b);rows.append(f'{name} {status} {clock:.17e} {len(v)}');cases.append(dict(name=name,expected_status=status,expected_clock=clock,words_sha256=H(b),words=len(v),original_snapshot=source,old_model_executions=0))
 baseline=None;base_clock=None
 for name,path in [('seed','SEED_BEFORE.bin'),('populated','POPULATED_BEFORE.bin'),('two-interval','VALID_RETRY.bin')]:
  body=(probe/path).read_bytes();v,key,clock=convert(body)
  if identity is None:identity=key
  assert identity==key;add(name,v,clock,0,dict(path=path,sha256=H(body),bytes=len(body)))
  if name=='populated':baseline=v;base_clock=clock
 assert baseline is not None
 edits=[]
 def change(name,index,value,status):
  v=baseline[:];v[index]=value;edits.append((name,v,base_clock,status))
 change('wrong-magic',0,baseline[0]^1,4710)
 change('wrong-version',1,2,4710)
 change('wrong-node-count',2,35,4711)
 change('wrong-ready',3,0,4711)
 change('overflow-step-count',4,2**40,4710)
 change('wrong-context',6,baseline[6]^1,4711)
 change('wrong-water-shape',25,35,4710)
 v=baseline[:];v[14]=v[15]=0;edits.append(('wrong-origin-energy',v,base_clock,4712))
 # Cache begins after24header words and two(2+34) array blocks.
 offset=24+2*(2+34)+6+4+5+4+2
 old=struct.unpack('<d',struct.pack('<q',baseline[offset]))[0];change('wrong-cache-temperature',offset,struct.unpack('<q',struct.pack('<d',old+1))[0],4712)
 edits.extend([('trailing-word',baseline+[0],base_clock,4710),('truncated-word',baseline[:-1],base_clock,4710),('wrong-expected-clock',baseline[:],base_clock+1,4711)])
 for name,v,clock,status in edits:add(name,v,clock,status)
 (output/'CASES.txt').write_text(str(len(rows))+'\n'+'\n'.join(rows)+'\n');record=dict(status='CODEC_FIXTURES_FIXED_BEFORE_CODEC_EXECUTION',actual_emission_source=scope['actual_source'],context_identity=identity,original_probe_binding=json.loads((probe/'BINDING.json').read_bytes()),original_probe_execution=json.loads((probe/'EXECUTION.json').read_bytes()),positive=3,negative=len(edits),cases=cases,model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0);(output/'CASES.json').write_text(json.dumps(record,indent=2)+'\n');print({k:v for k,v in record.items() if k not in ['cases','original_probe_binding','original_probe_execution']});return record
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--probe',type=pathlib.Path,required=True);p.add_argument('--retained',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();emit(a.probe,a.retained,a.output)
