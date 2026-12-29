"""Read-only mixed stock, retention, donor and full-energy reader controls."""
import argparse,contextlib,copy,io,json,struct
from pathlib import Path
from tests.nomacro_science84 import read_pilot84 as reader
from tests.nomacro_science71.git_bytes import git

def main(directory,output):
 original=reader.parse
 cases=[('SURFACE_MASS',0,0.),('SURFACE_MASS',1,0.),('PHASE_HEATED',0,.001),('PHASE_HEATED',1,1.),('PHASE_EXPORTS',0,0.),('PHASE_EXPORTS',1,1.),('SURFACE_T_AVAILABLE',0,'F'),('ACTUAL_MIXED_PHASE_RETENTION_EXPORT',0,'0'),('SUBLIMATION_MASS',0,0.),('CALORIC_M1',0,22.)]
 refused=[]
 for key,at,value in cases:
  def altered(text):
   rows=copy.deepcopy(original(text));rows[1][key][at]=value if isinstance(value,str) else struct.pack('>d',value).hex();return rows
  reader.parse=altered
  try:
   with contextlib.redirect_stdout(io.StringIO()):reader.main(directory,output.with_name('MUST_NOT_EXIST_CONTROL84.json'))
  except AssertionError:refused.append(key+':'+str(at))
  else:raise AssertionError(('physical mixed phase/retention mutation accepted',key,at))
  finally:reader.parse=original
 r=dict(status='TEN_ACTUAL_MIXED_STOCK_RETENTION_EXPORT_DONOR_AND_CALORIC_READER_MUTATIONS_REFUSED',actual_reader=git('rev-parse','HEAD').decode().strip(),refused=refused,compiler_executions=0,model_executions=0,source_or_raw_bytes_modified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
