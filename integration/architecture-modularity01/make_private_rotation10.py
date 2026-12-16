"""Manufactured harvest/new-crop boundary using the original Grass inputs."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

R=Path(__file__).resolve().parents[2]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',required=True,type=Path);p.add_argument('--output',required=True,type=Path)
    a=p.parse_args();shutil.copytree(a.source,a.output)
    f=a.output/'swap.swp';original=f.read_text(encoding='cp1252')
    pattern=r"(?m)^[ \t]*\d{4}-\d{2}-\d{2}[ \t]+\d{4}-\d{2}-\d{2}[ \t]+'[^']+'[ \t]+[12][ \t]*(?:!.*)?$"
    found=list(re.finditer(pattern,original));assert found
    text=original
    for i,m in reversed(list(enumerate(found))):
        text=text[:m.start()]+("1980-01-01 1980-01-03 'grass' 2\n1980-01-05 1984-12-31 'grass' 2" if i==0 else '')+text[m.end():]
    f.write_text(text,encoding='cp1252')
    sys.path.insert(0,str(R/'app/hybrid_water'));from experimental_project import load
    project=load(a.output,original_output=True)
    manifest=dict(kind='manufactured source-owner rotation verification; not new authentic field',
                  source=str(a.source),changes='Original Grass WOFOST Jan1-to3; same original Grass WOFOST Jan5 onward; all other physical inputs literal',
                  project=project.case,files={p.relative_to(a.output).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in a.output.rglob('*') if p.is_file()})
    a.output.with_suffix('.provenance.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(project.case)


if __name__=='__main__':main()
