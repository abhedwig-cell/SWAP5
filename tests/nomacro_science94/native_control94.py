"""New native binding with unchanged eight independent physical corruption controls."""
import argparse,contextlib,io,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science94.native_scope94 import scope
from tests.nomacro_science94.control_e08_comparison94 import control
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();actor,sel,ar=scope();b=json.loads((a.directory/'BUILD.json').read_bytes());assert b['actual_source']==actor and b['all13_compiler_objects_fresh_current_host']
 with contextlib.redirect_stdout(io.StringIO()):control(a.directory/'e08',a.output)
 r=json.loads(a.output.read_bytes());assert r['actual_reader_source']==actor and r['count']==8 and r['all_original_input_and_result_bytes_unchanged'];print(json.dumps(dict(status='NATIVE94_EIGHT_COHERENT_CONTROLS_PASS',actual_source=actor,count=8,model_executions=0)))
