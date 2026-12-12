"""Physical/recovery controls and honest inactive-phase handling; read only."""
import argparse,contextlib,copy,io,json,struct
from pathlib import Path
from tests.nomacro_science83 import read_persistent83 as reader
from tests.nomacro_science71.git_bytes import git
def main(directory,output):
 original=reader.parse
 def read(target):
  with contextlib.redirect_stdout(io.StringIO()):reader.main(directory,target)
 baseline=output.with_name(output.stem+'-BASELINE.json');read(baseline)
 cases=[(1,'PHASE_HEATED',1,.001),(1,'PHASE_EXPORTS',1,0.),(1,'CALORIC_BOUNDARY_T',0,0.),(1,'SURFACE_MASS',1,.001),(2,'SURFACE_T_AVAILABLE',0,'T'),(2,'ACTUAL_SURFACE_MODE_BARE',0,'0'),(2,'ACTUAL_PHASE_AND_SOIL_CALLS',0,'1'),(2,'CALORIC_BOUNDARY_T',0,1.),(2,'CALORIC_SOURCE_T',2,1.),(2,'ACTUAL_ACTIVE_GAS_DONOR_REFUSAL',0,'0'),(2,'ACTUAL_REFUSAL_DIRECT_RETRY_EXACT',0,'0'),(2,'ACTUAL_ONE_NEWTON_OUTCOME',1,'1')];refused=[]
 for step,key,at,value in cases:
  def altered(text):
   rows=copy.deepcopy(original(text))
   if step in rows:rows[step][key][at]=value if isinstance(value,str) else struct.pack('>d',value).hex()
   return rows
  reader.parse=altered
  try:read(output.with_name(output.stem+'-MUST_NOT_EXIST.json'))
  except AssertionError:refused.append(str(step)+':'+key+':'+str(at))
  else:raise AssertionError(('physical/recovery mutation accepted',step,key,at))
  finally:reader.parse=original
 def unknown_inactive(text):
  rows=copy.deepcopy(original(text))
  if 2 in rows:
   for key in list(rows[2]):
    if key.startswith('PHASE_') or key=='SURFACE_STAGE_HEAT':rows[2][key]=['INACTIVE_UNKNOWN_NOT_A_PHYSICAL_VALUE']
  return rows
 reader.parse=unknown_inactive;positive=output.with_name(output.stem+'-INACTIVE_PHASE_NOT_SELECTED.json')
 try:read(positive)
 finally:reader.parse=original
 assert json.loads(positive.read_bytes())==json.loads(baseline.read_bytes()) and len(refused)==12
 r=dict(status='TWELVE_WARM_BARE_DONOR_STOCK_AND_REAL_RECOVERY_MUTATIONS_REFUSED_INACTIVE_PHASE_NOT_PROMOTED',actual_reader=git('rev-parse','HEAD').decode().strip(),optimization=json.loads(baseline.read_bytes())['optimization'],refused=refused,inactive_phase_unknown_records_not_used_as_physical_zero=True,full_physical_report_unchanged_when_inactive_phase_values_unknown=True,compiler_executions=0,model_executions=0,source_or_raw_bytes_modified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
