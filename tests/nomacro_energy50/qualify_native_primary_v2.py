"""Reuse hot independent arithmetic only after all cold physical bytes match."""
import argparse,concurrent.futures,hashlib,itertools,json,pathlib,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check
from tests.nomacro_energy50.primary_v2_native import native_body
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest()

def packets(directory,after,raw_pins,hot=False):
 initial=soil=phase=0
 def finish(header,digest,size):
  nonlocal initial,soil,phase
  stage,ns,np,ni,ist,ss,ps,step,role=map(int,header[1:10]);flags=header[10:];assert stage in[0,1,2,3,4]
  if stage==0:initial+=1
  elif stage==1:soil+=1
  else:phase+=1
  assert [ns,np,ni]==[soil,phase,initial]
  raw=None
  if stage==0:raw=directory/f'energy50v2-initial-phase-{ni}.bin'
  elif stage!=1:raw=directory/f'energy50v2-phase-parent-{np}.bin'
  pin=None
  if raw is not None and step>after:pin=raw_pins[(step,role)if stage==0 else np]if hot else raw_pins[raw.name]
  return step,([stage,ist,ss,ps,step,role,*flags],digest.hexdigest(),size,pin['sha256']if pin else H(b''),pin.get('bytes',0)if pin else 0)
 with(directory/'energy50v2-phase-parents.txt').open('rb')as f:
  header=None;digest=hashlib.sha256();size=0
  for line in f:
   if line.startswith(b'PHASE_PARENT50V2 '):
    if header is not None:
     step,row=finish(header,digest,size)
     if step>after:yield row
    header=line.decode().split();assert len(header)==13;digest=hashlib.sha256();size=0
   else:assert header is not None;digest.update(line);size+=len(line)
  assert header is not None;step,row=finish(header,digest,size)
  if step>after:yield row

def step_text(path,after):
 include=False;digest=hashlib.sha256();size=count=0
 with path.open('rb')as f:
  for line in f:
   if line.startswith(b'STEP50V2 '):include=int(line.split()[1])>after;count+=include
   if include:digest.update(line);size+=len(line)
 return dict(sha256=digest.hexdigest(),bytes=size,steps=count)

def qualify(hot,cold,proof,output):
 scope=check();report=json.loads(proof.read_bytes());eh=json.loads((hot/'EXECUTION.json').read_bytes());ec=json.loads((cold/'EXECUTION.json').read_bytes());bh=json.loads((hot/'BINDING.json').read_bytes());bc=json.loads((cold/'BINDING.json').read_bytes())
 assert bh==bc and eh['binding_sha256']==ec['binding_sha256'];assert eh['accepted_days']==2 and ec['accepted_days']==ec['start_day']==1 and ec['end_day']==2
 assert report['status']=='INDEPENDENT_100_DIGIT_ACTUAL_ORIGINAL_WATER_PRIMARY_PHASE_MASS_V2_ALL_CELLS_PARENTS_FULL_ORIGIN_AND_NATIVE_PASS'and report['actual_execution_source']==eh['actual_runtime_source'];files={}
 witness=proof.with_name(report['parent_witness_path']);assert H(witness.read_bytes())==report['parent_witness_sha256'];hot_pins={};ni=np=0
 with witness.open()as f:
  for line in f:
   row=json.loads(line)
   if row['stage']==0:key=(row['step'],row['role']);ni+=1
   elif row['stage']!=1:key=row['phase_ordinal'];np+=1
   else:continue
   assert key not in hot_pins;hot_pins[key]=dict(sha256=row['original_body_sha256'])
 assert ni==report['actual_initial_parents']and np==report['actual_phase_parents']
 def pin_raw(path):
  body=path.read_bytes();return path.name,dict(bytes=len(body),sha256=H(body))
 raw_files=[*(cold/'original').glob('energy50v2-initial-phase-*.bin'),*(cold/'original').glob('energy50v2-phase-parent-*.bin')]
 with concurrent.futures.ThreadPoolExecutor(max_workers=8)as pool:cold_pins=dict(pool.map(pin_raw,raw_files))
 assert len(cold_pins)==len(raw_files)
 with zipfile.ZipFile(hot/'accepted-column-1-day-2.zip')as a,zipfile.ZipFile(cold/'accepted-column-1-day-2.zip')as b:
  assert a.testzip()is None and b.testzip()is None
  for name in ['result.end','macro.bin']:
   x=a.read(name);y=b.read(name);assert x==y;files[name]=dict(bytes=len(x),sha256=H(x),every_byte_exact=True)
 with zipfile.ZipFile(hot/'accepted-column-1-day-1.zip')as a:
  assert a.testzip()is None;initial=native_body(a.read('macro.bin'));assert(cold/'origin/macro.bin').read_bytes()==a.read('macro.bin')and(cold/'origin/result.end').read_bytes()==a.read('result.end')
 hotframes=(r for r in frames(hot/'original/energy08-trace.txt')if r[0]>=initial['clock']);coldframes=frames(cold/'original/energy08-trace.txt');count=0
 for x,y in itertools.zip_longest(hotframes,coldframes):assert x is not None and x==y;count+=1
 n=0
 for p in(cold/'original').glob('energy50v2-step-*.bin'):assert p.read_bytes()==(hot/'original'/p.name).read_bytes();n+=1
 assert n==count>0
 ht=step_text(hot/'original/energy50v2-steps.txt',initial['steps']);ct=step_text(cold/'original/energy50v2-steps.txt',initial['steps']);assert ht==ct and ht['steps']==count
 parents=physical=0
 for x,y in itertools.zip_longest(packets(hot/'original',initial['steps'],hot_pins,True),packets(cold/'original',initial['steps'],cold_pins)):
  assert x is not None and y is not None and x[:-1]==y[:-1],(parents,x,y);parents+=1;physical+=y[2]+y[4]
 refusal=report['genuine_physical_refusal'];assert refusal['genuine_status']==5024 and refusal['genuine_physical_status']==5005 and refusal['all_direct_and_no_restore_retry_physical_parents_exact']and refusal['no_root_bound']['no_root_in_declared_domain']
 before=(hot/'original/energy50v2-probe-before.bin').read_bytes();after=(hot/'original/energy50v2-probe-after.bin').read_bytes();assert before==after and H(before)==refusal['full_accepted_pending_public_snapshot_sha256']
 result=dict(status='ACTUAL_ORIGINAL_WATER_PRIMARY_MASS_V2_HOT_COLD_ALL_NATIVE_STEP_CACHE_AND_PARENT_BYTES_EXACT',actual_reader_source=scope['actual_source'],original_hot_execution_source=eh['actual_runtime_source'],actual_cold_execution_source=ec['actual_runtime_source'],original_hot_independent_reader=report['actual_reader_source'],hot_independent_report_sha256=H(proof.read_bytes()),original_hot_full_parent_witness_sha256=report['parent_witness_sha256'],hot_original_body_hashes_reused_from_complete_actual_independent_read=True,every_cold_binary_body_fully_read_and_hashed=True,cold_binary_bodies=len(cold_pins),same_complete_source_input_build_binding=True,files=files,cold_cell_frames_exact=count,cold_complete_owner_cache_frames_exact=n,cold_parent_physical_records_exact=parents,cold_parent_physical_bytes_exact=physical,all_phase_context_forcing_and_soil_packet_bytes_exact=True,all_initial_and_caloric_binary_bytes_exact=True,all_step_port_origin_primary_stock_text_exact=ht,only_parent_diagnostic_ordinals_differ=True,each_cold_and_hot_parent_ordinal_independently_sequential=True,unchanged_hot_100_digit_parent_arithmetic_reused_only_after_literal_body_equality=True,genuine_after_acceptance_refusal_and_no_restore_retry=True,full_accepted_pending_and_public_thermal_snapshot_sha256=H(before),native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_calls=0,model_calls=0,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+chr(10));print(result);return result

if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in['hot','cold','proof','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();qualify(a.hot,a.cold,a.proof,a.output)
