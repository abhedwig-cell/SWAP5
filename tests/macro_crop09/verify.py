"""Actual current source and immutable source-crop scientific owner."""
import argparse,importlib.util,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
source=load('crop09_current_source','tests/macro_crop09/source.py')
def publication_dependencies_unchanged():source.check();return True
def verify(output):
 current=source.check();data=load('crop09_original_raw','tests/macro_crop09/data.py');science=data.verify(output.parent/(output.stem+'-raw'));r=dict(actual_head=current['actual_head'],actual_tree=current['actual_tree'],source=current,science=science,SOURCE_BOUND_FIRST_WINDOW_ACTIVE_CROP_ROOT_QUALIFIED=True,FULL_SEASONAL_CROP_MAPPING=False,SECOND_AUTHENTIC_FIELD_QUALIFIED=False,canonical_admitted=False,native_calls=0,compiler_calls=0);output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(verify(a.output)))
