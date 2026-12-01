"""Independent exact native mutants and genuine original TTUTIL input-bit custody."""
import hashlib,io,json,math,re,struct,subprocess,zipfile
from pathlib import Path
from ria12_active_native_layout import layout
from ria12_temperature_routes_context_archive_science import native as ria_native
from ria12_aquifer_composition_inputs import replace_token
R=Path(__file__).resolve().parents[2]
SHA=lambda raw:hashlib.sha256(raw).hexdigest()
KEYS=['DAQUIF','POROS','KFSAT','DECSAT','CDRAINI']

def original_input_bits(store,prefix,build,body,executable):
 root=prefix+'/original-aquifer-reader';raw_record=store.get(root+'/RESULT.json');q=json.loads(raw_record);oracle=q['actual_original_oracle'];bits=store.get(root+'/original-input-bits.bin')
 assert store.get(root+'/actual_input.swp')==body and q['input_sha256']==SHA(body)
 assert len(bits)==40 and SHA(bits)==q['bits_sha256'] and q['bit_comparison_tolerance']==0
 assert oracle['status']=='ACTUAL_ORIGINAL_TTUTIL_AQUIFER_INPUT_READER_BUILT_ZERO_MODEL_DAYS'
 meta=json.loads(store.get(build+'/BUILD.json'))['identity']
 assert oracle['actual_original_ttutil_library_sha256']==meta['ttutil_library'] and oracle['compiler_sha256']==meta['compiler_sha256']
 assert SHA(store.get(executable))==oracle['executable_sha256']
 path='tests/nomacro_drainage/aquifer_exchange29_input_reference.f90'
 source=subprocess.check_output(['git','show',oracle['actual_source']+':'+path],cwd=R)
 compiled=[v for v in [source,source.replace(b'\n',b'\r\n')] if SHA(v)==oracle['actual_driver_raw_sha256']];assert len(compiled)==1
 current=(R/path).read_bytes();assert current.replace(b'\r\n',b'\n')==compiled[0].replace(b'\r\n',b'\n')
 assert not store.get(root+'/reader.stderr') and b'ACTUAL_ORIGINAL_AQUIFER_INPUT_REFERENCE' in store.get(root+'/reader.stdout')
 return bits,dict(actual_original_oracle=oracle,actual_executed_original_executable_sha256=SHA(store.get(executable)),actual_original_input_sha256=SHA(body),actual_five_input_words_40_bytes_sha256=SHA(bits),bit_comparison_tolerance=0,original_reader_record_sha256=SHA(raw_record),physical_input_or_native_bytes_normalized=False)


def aquifer_layout(raw,body,domain,nodes,row,bits):
 assert raw[:8]==b'S5RAQC01' and raw.count(b'S5AQIN01')==1
 position=raw.index(b'S5AQIN01');assert struct.unpack_from('<4i',raw,position+8)==(1,5,1,5)
 values=[]
 for key in KEYS:
  tokens=re.findall(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)',body)
  assert len(tokens)==1;values.append(float(tokens[0].decode().replace('D','e').replace('d','e')))
 assert len(bits)==40 and all(math.isfinite(v) for v in struct.unpack('<5d',bits))
 assert raw[position+24:position+64]==raw[position+64:position+104]==bits
 ria=layout(raw,domain,nodes);assert ria['parameter_offset']==position+104
 header=struct.pack('<14i',*([1,nodes,0,1,1,0,1]*2));assert raw.count(header)==1
 domain_position=raw.index(header);state_position=48+8*(nodes+2)
 state=struct.unpack_from('<6dq',raw,state_position)
 assert list(state[:6])==[float(v) for v in row['aquifer_state'][:6]] and state[6]==int(row['aquifer_state'][6])
 return position,domain_position,state_position,state,bits


def native(store,prefix,profile,build,inputs,domain,nodes,original_oracle_executable):
 raw_record=store.get(prefix+'/RESULT.json');q=json.loads(raw_record)
 assert q['status']=='ACTUAL_COMPOSED_RIA_AQUIFER_NATIVE_STATE_INPUT_WITNESS_AND_ORIGINAL_READER_CONTROLS_PASS'
 assert q['model_days']==q['model_executions']==q['compiler_executions']==0 and q['actual_checkpoint_day'] in (2,15)
 day=q['actual_checkpoint_day']
 assert q['actual_BUILD_sha256']==SHA(store.get(build+'/BUILD.json'))
 checked_ria=ria_native(store,prefix+'/ria',profile,build,domain,nodes,day)
 assert q['actual_RIA_control_result']==json.loads(store.get(prefix+'/ria/RESULT.json'))
 checkpoint=store.get(profile+'/trajectory/accepted-column-1-day-'+str(day)+'.zip');assert SHA(checkpoint)==q['original_checkpoint_sha256']
 with zipfile.ZipFile(io.BytesIO(checkpoint)) as z:raw=z.read('macro.bin')
 row=[json.loads(line) for line in store.get(profile+'/trajectory/daily.jsonl').splitlines() if json.loads(line)['day']==day][0]
 body=store.get(inputs+'/swap.swp');bits,original_oracle=original_input_bits(store,prefix,build,body,original_oracle_executable)
 position,domain_position,state_position,state,bits=aquifer_layout(raw,body,domain,nodes,row,bits)
 assert [position,domain_position,state_position]==[q['actual_input_binding_position'],q['actual_aquifer_domain_position'],q['actual_original_aquifer_state_position']]
 assert SHA(bits)==q['actual_aquifer_input_bits_sha256']
 expected={}
 for index in range(5):
  for paired in [0,1]:
   value=bytearray(raw)
   for offset in [position+24,position+64] if paired else [position+24]:value[offset+index*8]^=1
   expected['input-'+str(index)+'-'+str(paired)]=bytes(value)
 for index in range(7):
  value=bytearray(raw)
  for offset in [domain_position,domain_position+28]:
   original=struct.unpack_from('<i',value,offset+index*4)[0];struct.pack_into('<i',value,offset+index*4,original+1)
  expected['domain-'+str(index)]=bytes(value)
 for index in range(6):
  value=bytearray(raw);struct.pack_into('<Q',value,state_position+index*8,0x7ff8000000000001);expected['nonfinite-'+str(index)]=bytes(value)
 for index,new in [(0,-1.),(1,state[1]+1.),(2,state[2]+1.),(4,-1.),(5,-1.)]:
  value=bytearray(raw);struct.pack_into('<d',value,state_position+index*8,new);expected['invalid-'+str(index)]=bytes(value)
 value=bytearray(raw);struct.pack_into('<q',value,state_position+48,-1);expected['invalid-limits']=bytes(value)
 expected['missing-input-binding']=raw[:position]+raw[position+104:]
 assert len(expected)==30 and len(q['refusals'])==30 and {v['attack'] for v in q['refusals']}==set(expected)
 def startup(record,original,positive=False):
  root=prefix+'/aq/'+record['attack'];stdout=store.get(root+'/donor.stdout');stderr=store.get(root+'/donor.stderr')
  assert SHA(stdout)==record['actual_stdout_sha256'] and SHA(stderr)==record['actual_stderr_sha256']
  assert b'HYBRID_DAY_RETURN' not in stdout
  if positive:assert record['returncode'] in (0,100) and not stderr and b'HYBRID_READY' in stdout
  else:assert record['returncode'] not in (0,100) and b'ERROR STOP' in stderr and b'HYBRID_READY' not in stdout
  mutant=store.get(root+'/origin/macro.bin');assert mutant==original
  return root
 own=q['genuine_own_positive'];assert own['attack']=='own-positive';own_root=startup(own,raw,True)
 prepared=store.get(own_root+'/original/swap.swp')
 for key in KEYS:
  pattern=rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)'
  assert re.findall(pattern,prepared)==re.findall(pattern,body)
 assert store.get(prefix+'/ria/original-reader/actual_input.swp')==body
 for record in q['refusals']:
  mutant=expected[record['attack']];assert SHA(mutant)==record['mutant_sha256'];startup(record,mutant)
 assert len(q['input_refusals'])==5 and {v['original_input_key'] for v in q['input_refusals']}==set(KEYS)
 for record in q['input_refusals']:
  root=startup(record,raw);key=record['original_input_key']
  tokens=re.findall(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)',prepared);assert len(tokens)==1
  new={'DAQUIF':b'111.0','POROS':b'0.5','KFSAT':b'0.3','DECSAT':b'2.0','CDRAINI':b'0.3'}[key]
  changed,_=replace_token(prepared,key,tokens[0],new);assert store.get(root+'/original/swap.swp')==changed
 count=checked_ria['compiled_native_refusals']+35
 assert q['actual_compiled_native_refusals']==count and q['actual_native_own_positives']==2
 return dict(actual_result_sha256=SHA(raw_record),actual_compiled_native_refusals=count,actual_native_own_positives=2,actual_binary_producer=q['actual_binary_producer'],all30_native_mutants_independently_reconstructed=True,five_foreign_original_inputs_literal=True,original_RIA_reader=checked_ria,original_TTUTIL_five_input_words=original_oracle)
