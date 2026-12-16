"""Valid manufactured analytic heat variation; preserve original field data."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();shutil.copytree(a.source,a.output)
    changes=[]
    for name,key,before,after in [('swap.swp','SWCALT',2,1),('grass.crp','SWOXYGEN',2,0)]:
        path=a.output/name;text=path.read_text(encoding='cp1252')
        pattern=rf'(?m)^([ \t]*{key}[ \t]*=[ \t]*){before}\b'
        text,count=re.subn(pattern,lambda m:m[1]+str(after),text);assert count==1
        if name=='swap.swp':
            for parameter in ('TAMPLI','TMEAN','TIMREF','DDAMP'):
                assert not re.search(rf'(?mi)^[ \t]*{parameter}[ \t]*=',text)
            text+='\nTAMPLI = 10.0\nTMEAN = 9.0\nTIMREF = 180.0\nDDAMP = 150.0\n'
        path.write_text(text,encoding='cp1252');changes.append(dict(file=name,selector=key,before=before,after=after,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    record=dict(scope='Manufactured valid analytical heat control, not a second authentic field',changes=changes,parameters=dict(TAMPLI=10,TMEAN=9,TIMREF=180,DDAMP=150))
    a.output.with_suffix('.provenance.json').write_text(json.dumps(record,indent=2)+'\n')


if __name__=='__main__':main()
