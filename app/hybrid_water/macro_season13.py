"""Explicit full-season extension of the two source-bound active crop launchers."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import struct
import zlib
from macro_crop09 import prepare as prepare_crop, HOST as CROP_HOST
from macro_project08 import parse, keys
from macro_project import atomic_json, new_output, run_verified_application
from source_identity import source_commit

ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
SCHEMA='macro-v5-crop-season/1'
HOST=CROP_HOST+tuple('app/hybrid_water/'+n for n in ('macro_season13.py','macro_season13_build.py','native_inventory.py'))

def bound_source(root,row):
 keys(row,('path','sha256'));name=row['path']
 if not isinstance(name,str)or '\\'in name or ':'in name or PurePosixPath(name).is_absolute()or any(x in('','..','.')for x in name.split('/')):raise ValueError('Distinct regular relative source required')
 path=root/name
 if any(p.is_symlink()or p.is_junction()for p in(path,*path.parents))or not path.is_file()or path.stat().st_size>4194304:raise ValueError('Regular bounded source required')
 body=path.read_bytes()
 if H(body)!=row['sha256']:raise ValueError('Changed bound source '+name)
 return path,body

def prepare(path):
 path=Path(path).absolute()
 if any(p.is_symlink()or p.is_junction()for p in(path,*path.parents)):raise ValueError('Regular seasonal manifest required')
 raw=path.read_bytes();d=parse(raw);keys(d,('schema','profile','provenance','crop_projects','weather_files'))
 if d['schema']!=SCHEMA or d['profile']!='source-bound-IDEV1-water-seasons':raise ValueError('Explicit normalized seasonal profile required')
 keys(d['provenance'],('role','reference'))
 if d['provenance']['role']!='source-transfer'or not isinstance(d['provenance']['reference'],str)or not d['provenance']['reference'].strip():raise ValueError('Explicit original source-transfer role required')
 if not isinstance(d['crop_projects'],list)or not 1<=len(d['crop_projects'])<=64:raise ValueError('Complete bounded prescribed crop sequence required')
 sources={path.name:raw};crops=[];packets={};first=None;common=None
 def retain(name,body):
  if name in sources and sources[name]!=body:raise ValueError('Overlapping changed seasonal sources '+name)
  sources[name]=body
 for row in d['crop_projects']:
  source,body=bound_source(path.parent,row);data=prepare_crop(source)
  prefix=source.parent.relative_to(path.parent)
  for name,b in data['sources'].items():
   if name!='project.json':retain((prefix/name).as_posix(),b)
  retain(row['path'],body)
  initial=data['document'];inputs=initial['inputs']
  if initial['provenance']['role']!='source-transfer':raise ValueError('Manufactured crop is not seasonal field evidence')
  selected={kind:data['sources'][inputs[kind]['path']] for kind in ('material','soil_controls','bottom','drainage','weather','rain1','rain2')}
  if common is not None and selected!=common:raise ValueError('Crops must share exactly one material and water source context')
  if first is None:first=data;common=selected
  crops.append((Path(inputs['crop']['path']).stem,data['packets']['forcing.bin']))
 swp=common['soil_controls'].decode('cp1252')
 entries=re.findall(r"(?m)^\s*(\d{4}-\d{2}-\d{2})\s+(\d{4}-\d{2}-\d{2})\s+'([^']+)'\s+(\d+)\s*(?:!.*)?$",swp)
 if len(entries)!=len(crops)or any(kind!='1'or name!=crops[i][0] for i,(_,_,name,kind) in enumerate(entries)):raise ValueError('Complete source crop/calendar binding required')
 begin=date.fromisoformat(re.search(r'(?mi)^\s*TSTART\s*=\s*(\S+)',swp)[1]);end=date.fromisoformat(re.search(r'(?mi)^\s*TEND\s*=\s*(\S+)',swp)[1]);horizon=(end-begin).days+1;origin=date(1899,12,31)
 material=parse(common['material'])
 if not 1<=horizon<=10000 or material['values']['origin_t1900']!=(begin-origin).days or [material['values'][k] for k in ('start_year','start_month','start_day')]!=[begin.year,begin.month,begin.day]:raise ValueError('Material and full seasonal origin differ')
 if not isinstance(d['weather_files'],dict)or set(d['weather_files'])!={str(year)for year in range(begin.year,end.year+1)}:raise ValueError('Every complete weather year required')
 for year,row in d['weather_files'].items():
  source,body=bound_source(path.parent,row);retain(row['path'],body);packets['sources/andelst_meteo.'+year[-3:]]=body
 if packets['sources/andelst_meteo.'+str(begin.year)[-3:]]!=common['weather']:raise ValueError('First weather year differs from normalized crop binding')
 mid=first['material']['material_id'];bounds=[]
 for i,(start,stop,_,_) in enumerate(entries,1):
  a,b=map(date.fromisoformat,(start,stop))
  if a<begin or b>end or b<a or(i>1 and a<=date.fromisoformat(entries[i-2][1])):raise ValueError('Ordered source calendar inside full project period required')
  bounds.extend(((a-origin).days,(b-origin).days));packets['crop-'+str(i)+'.bin']=crops[i-1][1]
 raw_calendar=struct.pack('<4q',506061,mid,len(entries),horizon)+struct.pack('<'+str(len(bounds))+'d',*bounds)
 packets['project-calendar.bin']=raw_calendar+struct.pack('<I',zlib.crc32(raw_calendar))
 for name in ('material.bin','forcing.bin','controls09.bin'):packets[name]=first['packets'][name]
 packets['sources/andelst_rain.998']=common['rain1'];packets['sources/andelst_rain.999']=common['rain2']
 return dict(document=d,sources=sources,packets=packets,material=first['material'],typed=first['typed'],calendar=[list(row)for row in entries],complete_days=horizon,manifest_name=path.name)

def make_bundle(path,out,opt,reuse=None):
 data=prepare(path);out=new_output(out,Path(path).parent);out.mkdir();(out/'source').mkdir()
 for name,body in data['sources'].items():
  target=out/'source'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
 for name,body in data['packets'].items():
  target=out/'input/native-input'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
 from macro_season13_build import build
 b=build(out/'native-build',opt,reuse);host={n:H((ROOT/n).read_bytes())for n in HOST}
 project=dict(schema=SCHEMA,material_id=data['material']['material_id'],complete_days=data['complete_days'],calendar=data['calendar'],native_input_files={n:H(v)for n,v in data['packets'].items()})
 r=dict(schema=SCHEMA,manifest_name=data['manifest_name'],material=data['material'],project=project,sources={n:H(v)for n,v in data['sources'].items()},host_sources=host,build=b,host_source_head=source_commit(ROOT),native_limit_seconds=20,entry_aliases=['--macro-v5-crop-project','--macro-v5-crop-phase'])
 r['binding']=H(json.dumps(dict(project=project,sources=r['sources'],executable=b['executable_sha256'],host=host),sort_keys=True).encode());atomic_json(out/'APPLICATION.json',r);return r

def verify_bundle(bundle):
 bundle=Path(bundle).resolve();r=parse((bundle/'APPLICATION.json').read_bytes())
 if r['schema']!=SCHEMA or r['native_limit_seconds']!=20:raise ValueError('Unsupported seasonal bundle')
 data=prepare(bundle/'source'/r['manifest_name']);b=r['build']
 expected_project=dict(schema=SCHEMA,material_id=data['material']['material_id'],complete_days=data['complete_days'],calendar=data['calendar'],native_input_files={n:H(v)for n,v in data['packets'].items()})
 if r['project']!=expected_project or r['material']!=data['material']or r['sources']!={n:H(v)for n,v in data['sources'].items()}or set(r['host_sources'])!=set(HOST):raise ValueError('Changed normalized source, calendar or material binding')
 for name,body in data['packets'].items():
  if(bundle/'input/native-input'/name).read_bytes()!=body:raise ValueError('Changed regenerated normalized packet '+name)
 for name,digest in r['host_sources'].items():
  if H((ROOT/name).read_bytes())!=digest:raise ValueError('Changed normalized host '+name)
 for row in b['compile']:
  if H((ROOT/row['source']).read_bytes())!=row['source_sha256']:raise ValueError('Changed normalized compiled source '+row['source'])
 exe=bundle/'native-build'/Path(b['executable']).name
 if not b['build_complete']or H(exe.read_bytes())!=b['executable_sha256']:raise ValueError('Incomplete or changed normalized executable')
 expected=H(json.dumps(dict(project=r['project'],sources=r['sources'],executable=b['executable_sha256'],host=r['host_sources']),sort_keys=True).encode())
 if r['binding']!=expected:raise ValueError('Changed seasonal binding')
 return r,exe

def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--macro-v5-crop-project',action='store_true');g.add_argument('--macro-v5-crop-phase',action='store_true');p.add_argument('--full-seasons',required=True,action='store_true');p.add_argument('--input',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--kernel-opt',choices=('O0','O2'),default='O2');p.add_argument('--build-only',action='store_true');p.add_argument('--build-bundle',type=Path);p.add_argument('--reuse-record',type=Path);p.add_argument('--days',type=int);p.add_argument('--checkpoint-at',type=int,action='append',default=[]);p.add_argument('--restart',type=Path);a=p.parse_args(argv)
 if a.build_only:
  if a.input is None or a.build_bundle or a.restart or a.days:raise ValueError('Explicit normalized seasonal input/build required')
  r=make_bundle(a.input,a.output,a.kernel_opt,a.reuse_record);print(json.dumps(dict(status='BUILD_COMPLETE',binding=r['binding'])));return 0
 if not a.build_bundle or a.input or a.reuse_record:raise ValueError('Verified seasonal bundle required')
 meta,exe=verify_bundle(a.build_bundle)
 existed=a.output.exists()
 try:r=run_verified_application(meta,exe,a.build_bundle,a.output,a.days,a.restart,a.checkpoint_at)
 except Exception as error:
  report=a.output/'RESULT.json'
  if not existed and report.is_file():
   failed=parse(report.read_bytes());failed.update(status='PUBLIC_APPLICATION_REFUSED',failure_type=type(error).__name__,failure_message=str(error));atomic_json(report,failed)
  raise
 return 0 if r['status']in('FULL_ORIGINAL_PERIOD_COMPLETED','EXPLICIT_PREFIX_COMPLETED')else 1

if __name__=='__main__':raise SystemExit(main())
