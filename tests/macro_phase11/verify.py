"""Actual source and immutable bounded first crop-phase science owner."""
import argparse,json
from pathlib import Path
from source import check
import data
def publication_dependencies_unchanged():check();return True
def verify(output):
 current=check();science=data.verify(output.parent/(output.stem+'-raw'));r=dict(actual_head=current['actual_head'],actual_tree=current['actual_tree'],source=current,science=science,FIRST_SOURCE_FIXED_CROP_DAILY_PHASE_QUALIFIED=True,FULL_SEASONAL_CROP_MAPPING=False,SECOND_AUTHENTIC_FIELD_QUALIFIED=False,canonical_admitted=False,native_calls=0,compiler_calls=0);output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(verify(a.output)))
