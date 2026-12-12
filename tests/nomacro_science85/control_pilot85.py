"""Read-only actual root rate/receipt/energy, old-scope and phase controls."""
import argparse,contextlib,copy,io,json,struct
from pathlib import Path
from tests.nomacro_science85 import read_pilot85 as reader
from tests.nomacro_science71.git_bytes import git

def main(directory,output):
 original=reader.parse
 cases=[('SURFACE_MASS',0,0.),('PHASE_EXPORTS',0,0.),('PHASE_HEATED',0,.001),('SURFACE_T_AVAILABLE',0,'F'),('ROOT_REQUEST_RATE',0,.002),('NATIVE_ROOT_PROVIDER_RATE',0,.002),('ACTUAL_ROOT_SINK_MASS',0,0.),('ACTUAL_GROSS_LIQUID_SOURCE',0,1e-5),('ACTUAL_GROSS_LIQUID_SINK',0,0.),('CALORIC_SOURCE_OUT',0,0.),('CALORIC_SOURCE_OUT',3,0.),('CALORIC_SOURCE_OUT',0,2e-5),('ACTUAL_CLOSED75_ROOT_SCOPE_REFUSAL',0,'0'),('ACTUAL_CLOSED75_ROOT_SCOPE_REFUSAL',1,'1'),('ACTUAL_FROZEN_ROOT_PORT',0,'0'),('SUBLIMATION_MASS',0,0.),('CALORIC_M1',0,22.),('ROOT_REQUEST_RATE',1,-.002)]
 refused=[]
 for key,at,value in cases:
  def altered(text):
   rows=copy.deepcopy(original(text));rows[1][key][at]=value if isinstance(value,str) else struct.pack('>d',value).hex();return rows
  reader.parse=altered
  try:
   with contextlib.redirect_stdout(io.StringIO()):reader.main(directory,output.with_name('MUST_NOT_EXIST_CONTROL85.json'))
  except AssertionError:refused.append(key+':'+str(at))
  else:raise AssertionError(('actual root receipt/energy or old-scope mutation accepted',key,at))
  finally:reader.parse=original
 assert len(refused)==18
 r=dict(status='EIGHTEEN_ACTUAL_FROZEN_ROOT_RATE_MASS_ENTHALPY_OLD_SCOPE_AND_PHASE_MUTATIONS_REFUSED',actual_reader=git('rev-parse','HEAD').decode().strip(),refused=refused,compiler_executions=0,model_executions=0,source_or_raw_bytes_modified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
