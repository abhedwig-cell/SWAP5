"""Coupled physical/recovery witness and specific cold-frame refusal controls; no file changes."""
import argparse,contextlib,copy,io,json,struct
from pathlib import Path
from tests.nomacro_science87 import read_persistent87 as reader
from tests.nomacro_science71.git_bytes import H,git

def main(directory,output):
 actor=git('rev-parse','HEAD').decode().strip();original_parse,original_archive=reader.parse,reader.RetainedArchive
 before={p.relative_to(directory).as_posix():H(p.read_bytes()) for p in directory.rglob('*') if p.is_file()};cache={}
 def immutable_archive(pin):
  key=(pin['data'],pin['path'],pin['sha256'])
  if key not in cache:cache[key]=original_archive(pin)
  return cache[key]
 reader.RetainedArchive=immutable_archive
 def run(destination):
  with contextlib.redirect_stdout(io.StringIO()):return reader.main(directory,None)
 refused=[]
 try:
  baseline=run(output.with_name(output.stem+'-BASELINE.json'))
  cases=[]
  for step in [1,2,3]:cases.extend([(step,'ROOT_REQUEST_RATE',0,.002),(step,'NATIVE_ROOT_PROVIDER_RATE',1,0.),(step,'ACTUAL_ROOT_SINK_MASS',0,0.),(step,'CALORIC_SOURCE_OUT',0,0.),(step,'CALORIC_SOURCE_OUT',3,0.),(step,'ACTUAL_SURFACE_MASS',3,0.),(step,'ACTUAL_CLOSED81_85_COMBINED_REFUSALS',0,'0')])
  cases.extend([(2,'ACTUAL_SAME_SOLVE_ROOT_POINT_BINDING_REFUSALS',0,'0'),(2,'ACTUAL_SAME_SOLVE_BINDING_STATUSES',1,'0'),(2,'ACTUAL_ONE_NEWTON_OUTCOME',1,'0'),(2,'ACTUAL_OUTER_HEAT_REFUSAL',1,'0'),(2,'ACTUAL_ACTIVE_GAS_DONOR_REFUSAL',2,'0'),(2,'EXACT_DIRECT_RETRY_AFTER_SELECTED_REFUSALS',2,'0'),(2,'CALORIC_SOURCE_OUT',1,1e-5),(2,'CALORIC_SOURCE_OUT',0,-1e-5),(3,'CALORIC_SOURCE_IN',0,1e-5),(3,'SKIN_T',0,0.),(3,'SURFACE_T_AVAILABLE',0,'F')])
  assert len(cases)==32
  for step,key,at,value in cases:
   def altered(text):
    rows=copy.deepcopy(original_parse(text))
    if step in rows and rows[step]['SCENARIO']==['frozen']:rows[step][key][at]=value if isinstance(value,str) else struct.pack('>d',value).hex()
    return rows
   reader.parse=altered
   try:run(output.with_name('MUST_NOT_EXIST_PERSISTENT_CONTROL87.json'))
   except AssertionError:refused.append(dict(kind='parsed_physical_or_real_recovery_witness',step=step,key=key,index=at,value=value))
   else:raise AssertionError(('combined persistent physical/recovery corruption accepted',step,key,at,value))
   finally:reader.parse=original_parse
  original_read=Path.read_bytes
  for mode,step,kind in [('cold2',2,'before'),('cold2',2,'accepted'),('cold3',3,'before'),('cold3',3,'accepted')]:
   target=directory/('frozen-'+mode)/('step'+str(step)+'-'+kind+'.bin')
   def changed(p):
    b=original_read(p)
    if p==target:
     body=bytearray(b);body[-16]^=1;return bytes(body)
    return b
   Path.read_bytes=changed
   try:run(output.with_name('MUST_NOT_EXIST_COLD_CONTROL87.json'))
   except AssertionError:refused.append(dict(kind='specific_in_memory_cold_frame',path=target.relative_to(directory).as_posix(),changed_final_binary128_low_word_bit=True))
   else:raise AssertionError(('changed cold diagnostic frame accepted',str(target)))
   finally:Path.read_bytes=original_read
  assert run(output.with_name(output.stem+'-AFTER.json'))==baseline
 finally:reader.parse=original_parse;reader.RetainedArchive=original_archive
 assert len(refused)==36 and before=={p.relative_to(directory).as_posix():H(p.read_bytes()) for p in directory.rglob('*') if p.is_file()}
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 r=dict(status='THIRTY_SIX_COMBINED_ROOT_SURFACE_CALORIC_RECOVERY_AND_COLD_MUTATIONS_REFUSED',actual_reader=actor,actual_producer=baseline['actual_producer'],optimization=baseline['optimization'],refused=refused,positive_control_reports_kept_in_memory=True,baseline_report_sha256=H(json.dumps(baseline,sort_keys=True).encode()),immutable_retained_archives_transparently_cached=True,all_original_source_and_raw_bytes_unchanged=True,full_baseline_report_exact_after_controls=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False,universal_private_rollback_qualified=False)
 output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
