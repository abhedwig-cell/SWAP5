"""Source IDEV1 daily physical forcing, using the existing immutable calendar."""
import argparse,json,re,struct,subprocess,zlib
from datetime import date
from pathlib import Path
from macro_public08 import prepare

def prepare_day(directory,declaration,destination):
 m=prepare(directory,declaration,destination)
 text=dict(m.source_bytes)['swap.swp'].decode('cp1252')
 rows=re.findall(r"(?m)^\s*(\d{4}-\d{2}-\d{2})\s+(\d{4}-\d{2}-\d{2})\s+'([^']+)'\s+(\d+)\s*(?:!.*)?$",text)
 if not rows:raise ValueError('Missing source crop calendar')
 start,end,name,kind=rows[0];origin=date(1899,12,31)
 a=(date.fromisoformat(start)-origin).days;b=(date.fromisoformat(end)-origin).days
 if a!=m.receipt['origin_t1900']or name!='wintcer1'or kind!='1':raise ValueError('Outside first source IDEV1 period')
 crop=dict(m.source_bytes)['wintcer1.crp'].decode('cp1252')
 if not re.search(r'(?mi)^\s*IDEV\s*=\s*1\s*(?:!.*)?$',crop):raise ValueError('Only source IDEV1 physical calendar')
 raw=struct.pack('<4q2d',51101,m.material_id,1,1,a,b);raw+=struct.pack('<I',zlib.crc32(raw))
 (Path(destination)/'calendar.bin').write_bytes(raw)
 return m

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('input','v5-declaration','native','work','checkpoint','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args()
 if a.output.exists():raise ValueError('Output already exists')
 if not a.checkpoint.is_file():raise ValueError('Own checkpoint is missing')
 m=prepare_day(a.input,json.loads(a.v5_declaration.read_text()),a.work)
 q=subprocess.run([str(a.native.resolve()),'wet',str(a.work.resolve()),str(a.checkpoint.resolve()),str(a.output.resolve()),str(m.material_id)],timeout=20)
 if q.returncode:raise SystemExit(q.returncode)
if __name__=='__main__':main()
