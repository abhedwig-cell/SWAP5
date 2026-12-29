"""In-memory coupled-root/skin witness corruptions; original files remain literal."""
import argparse,contextlib,copy,io,json,struct
from pathlib import Path
from tests.nomacro_science87 import read_pilot87 as reader
from tests.nomacro_science71.git_bytes import H,git

def main(directory,output):
 actor=git('rev-parse','HEAD').decode().strip();before={p.relative_to(directory).as_posix():H(p.read_bytes()) for p in directory.rglob('*') if p.is_file()}
 with contextlib.redirect_stdout(io.StringIO()):baseline=reader.main(directory,output.with_name(output.stem+'-BASELINE.json'))
 original=reader.parse
 cases=[('ROOT_REQUEST_RATE',0,.002),('NATIVE_ROOT_PROVIDER_RATE',1,0.),('ACTUAL_ROOT_SINK_MASS',0,0.),('CALORIC_SOURCE_OUT',0,0.),('CALORIC_SOURCE_OUT',3,0.),('CALORIC_SOURCE_OUT',0,2e-5),('CALORIC_SOURCE_OUT',0,-1e-5),('ACTUAL_CLOSED81_85_COMBINED_REFUSALS',0,'0'),('ACTUAL_CLOSED81_85_COMBINED_REFUSALS',1,'0'),('CALORIC_SOURCE_IN',0,1e-5),('CALORIC_SOURCE_OUT',1,1e-5),('CALORIC_M1',0,22.),('FACE',0,0.),('ACTUAL_SURFACE_MASS',3,0.),('ACTUAL_SURFACE_MASS',0,0.),('CALORIC_BOUNDARY_T',0,0.),('CALORIC_SOURCE_T',2,0.),('CALORIC_SOURCE_OUT',2,1e-5),('CALORIC_HEAT',0,501.),('SURFACE_T_AVAILABLE',0,'F'),('SURFACE_MASS',0,0.),('SKIN_T',0,0.)]
 refused=[]
 for key,at,value in cases:
  def altered(text):
   rows=copy.deepcopy(original(text));rows[1][key][at]=value if isinstance(value,str) else struct.pack('>d',value).hex();return rows
  reader.parse=altered
  try:
   with contextlib.redirect_stdout(io.StringIO()):reader.main(directory,output.with_name('MUST_NOT_EXIST_CONTROL87.json'))
  except AssertionError:refused.append(dict(key=key,index=at,value=value))
  else:raise AssertionError(('coupled root/surface physical mutation accepted',key,at,value))
  finally:reader.parse=original
 assert len(refused)==22 and before=={p.relative_to(directory).as_posix():H(p.read_bytes()) for p in directory.rglob('*') if p.is_file()}
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 result=dict(status='TWENTY_TWO_COMBINED_ROOT_SURFACE_CALORIC_WITNESS_MUTATIONS_REFUSED',actual_reader=actor,actual_producer=baseline['actual_producer'],refused=refused,all_original_source_and_raw_bytes_unchanged=True,source_or_raw_bytes_modified=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False,universal_private_rollback_qualified=False)
 output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
