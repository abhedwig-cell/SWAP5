"""Read-only actual phase/donor/native discriminator controls; never run a model."""
import argparse,contextlib,copy,io,json,struct
from pathlib import Path
from tests.nomacro_science82 import read_persistent82 as reader
from tests.nomacro_science71.git_bytes import git

def main(directory,output):
 original=reader.parse;cases=[('PHASE_HEATED',0,0.),('PHASE_EXPORTS',0,-.01),('PHASE_EXPORTS',1,1.),('FACE',0,-.01),('CALORIC_BOUNDARY_T',0,1.),('SNOW_SOURCE',1,2.),('SUBLIMATION_MASS',0,0.),('CALORIC_M1',0,22.)];refused=[]
 for key,at,value in cases:
  def altered(text):
   rows=copy.deepcopy(original(text));rows[1][key][at]=struct.pack('>d',value).hex();return rows
  reader.parse=altered
  try:
   with contextlib.redirect_stdout(io.StringIO()):reader.main(directory,output.with_name('MUST_NOT_EXIST_PERSISTENT_CONTROL82.json'))
  except AssertionError:refused.append(key+':'+str(at))
  else:raise AssertionError(('physical mutation was accepted',key,at))
  finally:reader.parse=original
 result=dict(status='EIGHT_ACTUAL_MELT_PHASE_DONOR_AND_STOCK_READER_MUTATIONS_REFUSED',actual_reader=git('rev-parse','HEAD').decode().strip(),refused=refused,compiler_executions=0,model_executions=0,source_or_raw_bytes_modified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
