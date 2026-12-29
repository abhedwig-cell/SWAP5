"""Read-only mixed stock, real recovery, retry-trace and inactive donor controls."""
import argparse,contextlib,copy,io,json,struct
from pathlib import Path
from tests.nomacro_science85 import read_persistent85 as reader
from tests.nomacro_science71.git_bytes import git

def main(directory,output):
 original=reader.parse
 def run(destination):
  with contextlib.redirect_stdout(io.StringIO()):reader.main(directory,destination)
  return json.loads(destination.read_bytes())
 baseline=run(output.with_name(output.stem+'-BASELINE.json'))
 cases=[(1,'SURFACE_MASS',0,0.),(1,'SURFACE_MASS',1,0.),(1,'PHASE_HEATED',0,.001),(1,'PHASE_HEATED',1,1.),(1,'PHASE_EXPORTS',0,0.),(1,'PHASE_EXPORTS',1,1.),(1,'SURFACE_T_AVAILABLE',0,'F'),(1,'ACTUAL_MIXED_PHASE_RETENTION_EXPORT',0,'0'),(1,'SUBLIMATION_MASS',0,0.),(1,'CALORIC_M1',0,22.),(2,'SURFACE_MASS',0,0.),(2,'PHASE_HEATED',0,.02),(2,'PHASE_EXPORTS',0,.001),(2,'SNOW_DONOR_KNOWN',0,'1'),(2,'VAPOR_DONOR_SELECTED',0,'1'),(2,'ACTUAL_ACTIVE_GAS_DONOR_REFUSAL',0,'8511'),(2,'ACTUAL_ONE_NEWTON_OUTCOME',1,'0'),(2,'ACTUAL_REFUSAL_DIRECT_RETRY_EXACT',0,'0'),(2,'ACTUAL_RETRY_MELT_ITERATION_1',2,1.)]
 for step in [1,2]:
  cases.extend([(step,'ROOT_REQUEST_RATE',0,.002),(step,'NATIVE_ROOT_PROVIDER_RATE',0,.002),(step,'ACTUAL_ROOT_SINK_MASS',0,0.),(step,'ACTUAL_GROSS_LIQUID_SOURCE',0,.00001),(step,'ACTUAL_GROSS_LIQUID_SINK',0,0.),(step,'CALORIC_SOURCE_OUT',0,0.),(step,'ACTUAL_CLOSED75_ROOT_SCOPE_REFUSAL',0,'0'),(step,'ACTUAL_CLOSED75_ROOT_SCOPE_REFUSAL',1,'1'),(step,'ACTUAL_FROZEN_ROOT_PORT',0,'0')])
 cases.append((2,'ACTUAL_SAME_SOLVE_OBSERVER_BINDING_REFUSALS',0,'0'))
 assert len(cases)==38
 refused=[]
 for step,key,at,value in cases:
  def altered(text):
   rows=copy.deepcopy(original(text));rows[step][key][at]=value if isinstance(value,str) else struct.pack('>d',value).hex();return rows
  reader.parse=altered
  try:run(output.with_name('MUST_NOT_EXIST_CONTROL85.json'))
  except AssertionError:refused.append(str(step)+':'+key+':'+str(at))
  else:raise AssertionError(('physical mixed phase or recovery mutation accepted',step,key,at))
  finally:reader.parse=original
 def inactive_unknown(text):
  rows=copy.deepcopy(original(text))
  if 2 in rows:
   rows[2]['SNOW_SOURCE'][1]='UNKNOWN_NOT_SELECTED'
   rows[2]['PHASE_EXPORTS'][1]=rows[2]['PHASE_EXPORTS'][3]='UNKNOWN_ZERO_MASS_DONOR_NOT_SELECTED'
  return rows
 reader.parse=inactive_unknown
 try:unknown=run(output.with_name(output.stem+'-INACTIVE_DONORS_UNKNOWN.json'))
 finally:reader.parse=original
 assert unknown==baseline and len(refused)==38
 r=dict(status='THIRTY_EIGHT_FROZEN_ROOT_CALORIC_PHASE_AND_REAL_RECOVERY_MUTATIONS_REFUSED_INACTIVE_DONORS_NOT_IMPUTED',actual_reader=git('rev-parse','HEAD').decode().strip(),optimization=baseline['optimization'],refused=refused,inactive_snow_and_zero_mass_export_donors_not_used_as_physical_zero=True,full_physical_report_unchanged_when_inactive_donor_values_unknown=True,compiler_executions=0,model_executions=0,source_or_raw_bytes_modified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
