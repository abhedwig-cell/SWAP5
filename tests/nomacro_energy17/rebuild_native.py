"""Re-use the exact original generated parent after a changed E17 adapter."""
import argparse,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy17 import original_project as model
p=argparse.ArgumentParser();p.add_argument('--parent-run',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args()
origin=a.parent_run.resolve();output=a.output.resolve();output.mkdir(exist_ok=False)
record=dict(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),original_parent=str(origin/'parent'),provider=str(origin/'provider/build'),case=str(origin/'case'),forcing=str(origin/'energy17.dat'),reason='Changed adapter/source only; preserve original failed run and reuse original generated parent without repeating its build or a qualified model period',excluded_pair_actual_selections=0)
(output/'REUSED_PARENT.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
model.build(origin/'parent',origin/'provider/build',output/'energy',a.opt,origin/'case',origin/'energy17.dat')
print(json.dumps(model.run(output/'energy',origin/'case',origin/'energy17.dat',output/'full',2)))
