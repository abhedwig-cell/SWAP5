"""One original first fixed-crop day transition on the production water route."""
import argparse,hashlib,json,re,struct,sys,zlib
from datetime import date
from pathlib import Path
from macro_crop09 import prepare as initial_prepare,HOST as INITIAL_HOST
from macro_project import new_output,atomic_json
from source_identity import source_commit
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
HOST=INITIAL_HOST+tuple('app/hybrid_water/'+n for n in('macro_phase11.py','macro_phase11_run.py','macro_phase11_build.py'))
def prepare(path):
 data=initial_prepare(path);d=data['document'];b=data['sources'];swp=b[d['inputs']['soil_controls']['path']].decode('cp1252')
 periods=re.findall(r"(?m)^\s*(\d{4}-\d{2}-\d{2})\s+(\d{4}-\d{2}-\d{2})\s+'([^']+)'\s+(\d+)\s*(?:!.*)?$",swp)
 if not periods or periods[0][3]!='1'or Path(d['inputs']['crop']['path']).stem!=periods[0][2]:raise ValueError('First fixed crop calendar/source binding required')
 start,stop=map(date.fromisoformat,periods[0][:2]);origin=date(1899,12,31);bounds=[(start-origin).days,(stop-origin).days]
 if d['provenance']['role']!='source-transfer'or data['material']['dimensions']['nodes']!=112:raise ValueError('One original112node source-transfer context selected')
 material=json.loads(b[d['inputs']['material']['path']]);v=material['values']
 # The native mapper independently checks the date against its bound material.
 data['calendar_bounds']=bounds;data['packets']=dict(data['packets']);mid=data['material']['material_id']
 raw=struct.pack('<4q2d',51101,mid,1,1,*bounds);data['packets']['calendar.bin']=raw+struct.pack('<I',zlib.crc32(raw))
 for kind,name in [('weather','andelst_meteo.998'),('rain1','andelst_rain.998'),('rain2','andelst_rain.999')]:data['packets']['sources/'+name]=b[d['inputs'][kind]['path']]
 return data
def make_bundle(path,out,opt,reuse=None):
 data=prepare(path);out=new_output(out,Path(path).parent);out.mkdir(parents=True);(out/'source').mkdir()
 for name,body in data['sources'].items():
  p=out/'source'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
 for name,body in data['packets'].items():
  p=out/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
 from macro_phase11_build import build
 b=build(out/'native-build',opt,reuse);host={n:H((ROOT/n).read_bytes())for n in HOST};r=dict(schema='macro-v5-crop-phase/1',source_head=source_commit(ROOT),material=data['material'],sources={n:H(v)for n,v in data['sources'].items()},packets={n:H(v)for n,v in data['packets'].items()},host=host,build=b,calendar_bounds=data['calendar_bounds'],native_limit_seconds=20)
 r['binding']=H(json.dumps({k:r[k]for k in('material','sources','packets','host')}|{'executable':b['executable_sha256']},sort_keys=True).encode());atomic_json(out/'APPLICATION.json',r);return r
def verify(bundle):
 bundle=Path(bundle);r=json.loads((bundle/'APPLICATION.json').read_text());data=prepare(bundle/'source/project.json')
 if r['schema']!='macro-v5-crop-phase/1'or r['material']!=data['material']or r['calendar_bounds']!=data['calendar_bounds']or r['native_limit_seconds']!=20:raise ValueError('Changed phase source contract')
 if r['sources']!={n:H(v)for n,v in data['sources'].items()}or r['packets']!={n:H(v)for n,v in data['packets'].items()}or set(r['host'])!=set(HOST):raise ValueError('Changed source/packet inventory')
 for n,b in data['packets'].items():
  if(bundle/n).read_bytes()!=b:raise ValueError('Changed regenerated phase packet '+n)
 for n,h in r['host'].items():
  if H((ROOT/n).read_bytes())!=h:raise ValueError('Changed phase host '+n)
 for row in r['build']['compile']:
  if H((ROOT/row['source']).read_bytes())!=row['source_sha256']:raise ValueError('Changed phase compiled source')
 exe=bundle/'native-build'/Path(r['build']['executable']).name
 if not r['build']['build_complete']or H(exe.read_bytes())!=r['build']['executable_sha256']:raise ValueError('Changed/incomplete phase executable')
 expected=H(json.dumps({k:r[k]for k in('material','sources','packets','host')}|{'executable':r['build']['executable_sha256']},sort_keys=True).encode())
 if r['binding']!=expected:raise ValueError('Changed phase binding')
 return r,data,exe
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--macro-v5-crop-phase',required=True,action='store_true');p.add_argument('--input',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--build-only',action='store_true');p.add_argument('--build-bundle',type=Path);p.add_argument('--kernel-opt',choices=('O0','O2'),default='O2');p.add_argument('--reuse-record',type=Path);p.add_argument('--restart',type=Path);a=p.parse_args(argv)
 if a.build_only:
  if a.input is None or a.restart or a.build_bundle:p.error('Explicit phase source build required')
  print(json.dumps(make_bundle(a.input,a.output,a.kernel_opt,a.reuse_record)));return 0
 if not a.build_bundle or a.input or a.reuse_record:p.error('Verified phase bundle required')
 from macro_phase11_run import run
 return run(a.build_bundle,a.output,a.restart)
