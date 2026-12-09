"""Actual dimensioned-material successor owner, bound to immutable raw proof."""
import argparse,importlib.util,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
source=load('general07_source','tests/macro_general07/source.py')
def publication_dependencies_unchanged():source.check();return True
def verify(output):
 scope=source.check();data=load('general07_data','tests/macro_general07/data.py');science=data.verify(output.parent/(output.stem+'-raw'))
 result=dict(source=scope,science=science,actual_head=scope['actual_head'],actual_tree=scope['actual_tree'],DIMENSIONED_MACRO_MATERIAL_QUALIFIED=True,INDEPENDENT_MACRO_INVENTORY_QUALIFIED=True,SHORT_MANUFACTURED_HANDOFF_QUALIFIED=True,GENERAL_PUBLIC_MACRO_PROJECT_READY=False,SECOND_AUTHENTIC_FIELD_QUALIFIED=False,canonical_admitted=False,native_calls=0,compiler_calls=0)
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(verify(a.output)))
