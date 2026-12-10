"""Current literal dependency surface and immutable bounded table science owner."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import check
import data
def publication_dependencies_unchanged():check();return True
def verify(output):
 source=check();science=data.verify();r=dict(source=source,science=science,FIRST_ORIGINAL_SOURCE_TABLE_CROSSING_QUALIFIED=True,FULL_SEASONAL_QUALIFIED=False,SECOND_FIELD_QUALIFIED=False,canonically_admitted=False,native_calls=0,compiler_calls=0);output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=verify(a.output);print(json.dumps(dict(source=r['source'],complete=r['science']['complete'])))
