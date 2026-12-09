"""Reuse hot independent arithmetic only after complete cold physical-byte equality."""
import argparse,hashlib,itertools,json,pathlib,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49.source import check
from tests.nomacro_energy49.native_words import native_body
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest()
def parent_frames(path):
 with path.open('rb')as f:
  header=None;body=hashlib.sha256();size=0;number=0
  for line in f:
   if line.startswith(b'PARENT49 '):
    if header is not None:yield header,body.hexdigest(),size
    header=line.split();number+=1;assert len(header)==9 and int(header[3])==number;body=hashlib.sha256();size=0
   else:assert header is not None;body.update(line);size+=len(line)
  if header is not None:yield header,body.hexdigest(),size
def qualify(hot,cold,proof,output):
 scope=check();report=json.loads(proof.read_bytes());eh=json.loads((hot/'EXECUTION.json').read_bytes());ec=json.loads((cold/'EXECUTION.json').read_bytes());bh=json.loads((hot/'BINDING.json').read_bytes());bc=json.loads((cold/'BINDING.json').read_bytes());assert bh==bc and eh['binding_sha256']==ec['binding_sha256'];assert eh['accepted_days']==2 and ec['accepted_days']==ec['start_day']==1 and ec['end_day']==2
 assert report['status']=='INDEPENDENT_100_DIGIT_ACTUAL_ORIGINAL_WATER_INTERNAL_LIQUID_PHASE_TO_BARE_ALL_CELLS_PARENTS_FULL_ORIGIN_AND_NATIVE_PASS'and report['actual_execution_source']==eh['actual_runtime_source'];files={}
 with zipfile.ZipFile(hot/'accepted-column-1-day-2.zip')as a,zipfile.ZipFile(cold/'accepted-column-1-day-2.zip')as b:
  assert a.testzip()is None and b.testzip()is None
  for name in ['result.end','macro.bin']:
   x=a.read(name);y=b.read(name);assert x==y;files[name]=dict(bytes=len(x),sha256=H(x),every_byte_exact=True)
 with zipfile.ZipFile(hot/'accepted-column-1-day-1.zip')as a:
  assert a.testzip()is None;initial=native_body(a.read('macro.bin'));assert(cold/'origin/macro.bin').read_bytes()==a.read('macro.bin')and(cold/'origin/result.end').read_bytes()==a.read('result.end')
 hotframes=[r for r in frames(hot/'original/energy08-trace.txt')if r[0]>=initial['clock']];coldframes=list(frames(cold/'original/energy08-trace.txt'));assert hotframes==coldframes
 count=0
 for p in (cold/'original').glob('energy49-step-*.bin'):
  assert p.read_bytes()==(hot/'original'/p.name).read_bytes();count+=1
 assert count==len(coldframes)>0
 a=(r for r in parent_frames(hot/'original/energy49-parents.txt')if int(r[0][1])>initial['steps']);b=parent_frames(cold/'original/energy49-parents.txt');parents=0;physical_bytes=0
 for x,y in itertools.zip_longest(a,b):
  assert x is not None and y is not None;hx,sx,nx=x;hy,sy,ny=y;assert hx[:3]+hx[4:]==hy[:3]+hy[4:]and sx==sy and nx==ny;parents+=1;physical_bytes+=nx
 before=(hot/'original/energy49-probe-before.bin').read_bytes();after=(hot/'original/energy49-probe-after.bin').read_bytes();assert before==after and len(before)>0
 marker=(hot/'original/energy49-probe-result.txt').read_text().split();assert marker==['REAL_REFUSAL_AND_NO_RESTORE_RETRY_EXACT','2','4924','4704','2'];assert len(report['bare_proof']['refusal_parents'])==2
 result=dict(status='ACTUAL_ORIGINAL_FULL_NATIVE_HOT_COLD_EVERY_BYTE_ALL_COLD_CELLS_PARENTS_FULL_OWNER_WORDS_AND_REAL_REFUSAL_EXACT',actual_reader_source=scope['actual_source'],original_hot_execution_source=eh['actual_runtime_source'],actual_cold_execution_source=ec['actual_runtime_source'],original_hot_independent_reader=report['actual_reader_source'],hot_independent_report_sha256=H(proof.read_bytes()),same_complete_source_input_build_binding=True,files=files,cold_cell_frames_exact=count,cold_complete_owner_cache_frames_exact=count,cold_parent_physical_records_exact=parents,cold_parent_physical_bytes_exact=physical_bytes,only_parent_diagnostic_ordinal_differs=True,each_cold_parent_original_ordinal_independently_sequential=True,unchanged_hot_100_digit_parent_arithmetic_reused_only_after_literal_body_equality=True,genuine_after_acceptance_refusal_and_no_restore_retry=True,full_accepted_pending_and_public_thermal_snapshot_sha256=H(before),native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_calls=0,model_calls=0,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['hot','cold','proof','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();qualify(a.hot,a.cold,a.proof,a.output)
