"""One explicit source-bound public v5 interval; executable supplied explicitly."""
import argparse
import json
import re
from pathlib import Path
import struct
import subprocess
import sys
import zlib
from macro_v5_mapping import prepare_source_bound_v5,scalar,number


def prepare(directory,declaration,destination):
    mapped=prepare_source_bound_v5(directory,declaration)
    data=dict(mapped.source_bytes);swp=data['swap.swp'].decode('cp1252')
    words=[scalar(swp,k)for k in ('DTMIN','MAXIT','MAXBACKTR','CRITDEVBALCP','CRITDEVBALTOT',
        'CRITDEVH2CP','CRITDEVH1CP','CRITDEVPONDDT','PONDMX','RSRO','RSROEXP')]
    # COFANI is a per-layer source material property, expanded natively.
    dra=data['swap.dra'].decode('cp1252')
    line=re.findall(r'(?mi)^\s*COFANI\s*=\s*([^!\r\n]+)',dra)
    if len(line)!=1:raise ValueError('Missing source drainage anisotropy')
    anisotropy=[number(w)for w in line[0].split()]
    if len(anisotropy)!=8:raise ValueError('Unmapped drainage anisotropy')
    packet=struct.pack('<2q19d',50801,mapped.material_id,*words,*anisotropy)
    packet+=struct.pack('<I',zlib.crc32(packet))
    dest=Path(destination);dest.mkdir(parents=True,exist_ok=False)
    mapped.materialize_sources(dest/'sources')
    for name,b in [('material.bin',mapped.material_packet),('forcing.bin',mapped.crop_packet),('controls.bin',packet)]:
        (dest/name).write_bytes(b)
    (dest/'INPUT_IDENTITY.json').write_text(json.dumps(mapped.receipt,indent=2)+'\n')
    return mapped


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,required=True);p.add_argument('--v5-declaration',type=Path,required=True)
    p.add_argument('--native',type=Path,required=True);p.add_argument('--work',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():raise ValueError('Output already exists')
    m=prepare(a.input,json.loads(a.v5_declaration.read_text()),a.work)
    q=subprocess.run([str(a.native.resolve()),'run',str(a.work.resolve()),str(a.output.resolve()),str(m.material_id)],timeout=20)
    if q.returncode:raise SystemExit(q.returncode)


if __name__=='__main__':main()
