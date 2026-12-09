"""Explicit first-source-window crop/root input on existing production owners."""
from source_identity import source_commit
import argparse,hashlib,json,math,os,struct,subprocess,sys,time,zlib
from pathlib import Path,PurePosixPath
from macro_project08 import parse,keys
from macro_project import crop_packet,atomic_json,new_output
from macro_material_general07 import prepare_material,verify_prepared_material
from macro_v5_mapping import scalar,number
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
HOST=('tools/solute/run_water.py',)+tuple('app/hybrid_water/'+n for n in ('macro_crop09.py','macro_crop09_run.py','macro_crop09_build.py','macro_project08.py','macro_project.py','macro_public08.py','macro_v5_mapping.py','macro_material_general07.py','macro_inventory_general07.py','fortran_build.py','source_identity.py'))


def prepare(path):
 path=Path(path).absolute()
 if any(p.is_symlink()or p.is_junction()for p in(path,*path.parents)):raise ValueError('Regular source paths required')
 d=parse(path.read_bytes());keys(d,('schema','profile','provenance','inputs','interval_ends_day'))
 if d['schema']!='macro-v5-crop-project/1'or d['profile']!='original-fixed-IDEV1-water-first-window':raise ValueError('Unsupported crop source profile')
 keys(d['provenance'],('role','reference'))
 if d['provenance']['role']not in('source-transfer','manufactured-verification')or not isinstance(d['provenance']['reference'],str)or not d['provenance']['reference'].strip():raise ValueError('Explicit provenance required')
 kinds=('material','crop','soil_controls','bottom','drainage','weather','rain1','rain2');keys(d['inputs'],kinds);sources={'project.json':path.read_bytes()};b={}
 for kind,row in d['inputs'].items():
  keys(row,('path','sha256'));name=row['path'];rel=PurePosixPath(name)
  if rel.is_absolute()or any(x in('','..','.')for x in name.split('/'))or '\\'in name or ':'in name or name in sources:raise ValueError('Distinct relative source files required')
  p=path.parent/name
  if any(q.is_symlink()or q.is_junction()for q in(p,*p.parents))or not p.is_file()or p.stat().st_size>4194304:raise ValueError('Regular bounded source file required')
  body=p.read_bytes()
  if H(body)!=row['sha256']:raise ValueError('Source hash differs '+kind)
  b[kind]=body;sources[name]=body
 document=parse(b['material']);material,receipt=prepare_material(document);typed=verify_prepared_material(material,document,receipt)
 if document['provenance']['role']!=d['provenance']['role']:raise ValueError('Material and crop source role differ')
 swp=b['soil_controls'].decode('cp1252');crop=b['crop'].decode('cp1252');drain=b['drainage'].decode('cp1252')
 for key,value in{'IDEV':1,'SWCF':1,'SWRD':1,'SWRDC':0,'SWDROUGHT':1,'SWOXYGEN':0,'SWSALINITY':0,'SWCOMPENSATE':0,'SWINTER':3,'SWPREP':0,'SWSOW':0,'SWGERM':0,'SWHARV':0}.items():
  if scalar(crop,key)!=value:raise ValueError('Unsupported active crop selector '+key)
 for key,value in{'SWETR':1,'SWCROP':1,'SWIRFIX':0,'SWINCO':2,'SWCFBS':1,'SWMACRO':1,'SWBBCFILE':1,'SWHEA':1,'SWSOLU':0,'SWSNOW':0,'SWFROST':0,'SWKIMPL':0,'SWMBF':1,'SWABS':1,'SWSEP':1,'SWDARCY':1,'SWSOPHY':0,'SWRAIN':3,'SWPONDMX':0,'SWRUNON':0,'SWREDU':2,'SWHYST':0,'SWDRRAP':1}.items():
  if scalar(swp,key)!=value:raise ValueError('Unsupported source water selector '+key)
 bbc=b['bottom'].decode('cp1252')
 for text,selectors in ((bbc,{'SWBOTB':3,'SWBOTB3RESVERT':0,'SWBOTB3IMPL':1,'SW3':2}),(drain,{'DRAMET':3,'SWDIVD':1,'SWDIVDINF':0,'SWDISLAY':0,'SWINTFL':0,'SWALLO1':3,'SWDTYP1':1})):
  if any(scalar(text,k)!=v for k,v in selectors.items()):raise ValueError('Unsupported boundary or drainage source selector')
 if not 0<document['values']['initial_step_day']<=1:raise ValueError('Same-day first crop source window required')
 if scalar(swp,'DTMAX')!=document['values']['initial_step_day']:raise ValueError('Material/source window differs')
 ends=d['interval_ends_day']
 if not isinstance(ends,list)or len(ends)!=2 or any(type(x)not in(int,float)or not math.isfinite(x)for x in ends)or any(y<=x for x,y in zip([0.0]+ends,ends))or ends[-1]>document['values']['initial_step_day']:raise ValueError('Complete first source window intervals required')
 values=[scalar(swp,k)for k in('DTMIN','MAXIT','MAXBACKTR','CRITDEVBALCP','CRITDEVBALTOT','CRITDEVH2CP','CRITDEVH1CP','CRITDEVPONDDT','PONDMX','RSRO','RSROEXP')]
 import re
 anis=re.findall(r'(?mi)^\s*COFANI\s*=\s*([^!\r\n]+)',drain)
 if len(anis)!=1:raise ValueError('Explicit layer anisotropy required')
 values +=[number(x)for x in anis[0].split()]
 if len(values)!=11+document['dimensions']['layers']or any(not math.isfinite(x)or x<=0 for x in values)or values[:3]!=[1e-5,30.0,4.0]:raise ValueError('Original numerical/source controls required')
 packet=crop_packet({'swap.swp':b['soil_controls'],'crop.crp':b['crop'],'swap.bbc':b['bottom'],'swap.dra':b['drainage']},'crop',typed.parameter_id)
 raw=struct.pack('<2q',50901,typed.parameter_id)+struct.pack('<'+str(len(values))+'d',*values);raw+=struct.pack('<I',zlib.crc32(raw))
 packets={'material.bin':material,'forcing.bin':packet,'controls09.bin':raw,'sources/weather.dat':b['weather'],'sources/rain1.dat':b['rain1'],'sources/rain2.dat':b['rain2']}
 return dict(document=d,sources=sources,packets=packets,material=receipt,typed=typed)


def make_bundle(path,out,opt,reuse=None):
 data=prepare(path);out=new_output(out,Path(path).parent);out.mkdir();(out/'source').mkdir()
 for name,body in data['sources'].items():
  p=out/'source'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
 for name,body in data['packets'].items():
  p=out/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
 from macro_crop09_build import build
 b=build(out/'native-build',opt,reuse);host={n:H((ROOT/n).read_bytes())for n in HOST};r=dict(schema='macro-v5-crop-project/1',source_head=source_commit(ROOT),material=data['material'],sources={n:H(v)for n,v in data['sources'].items()},packets={n:H(v)for n,v in data['packets'].items()},host=host,build=b,interval_ends_day=data['document']['interval_ends_day'],native_limit_seconds=20);r['binding']=H(json.dumps({k:r[k]for k in('material','sources','packets','host')}|{'executable':b['executable_sha256']},sort_keys=True).encode());atomic_json(out/'APPLICATION.json',r);return r


def verify(bundle):
 bundle=Path(bundle);r=parse((bundle/'APPLICATION.json').read_bytes());d=prepare(bundle/'source/project.json')
 if r['material']!=d['material']or r['sources']!={n:H(v)for n,v in d['sources'].items()}or r['interval_ends_day']!=d['document']['interval_ends_day']or r['native_limit_seconds']!=20:raise ValueError('Changed bound source')
 if set(r['packets'])!=set(d['packets'])or set(r['host'])!=set(HOST)or not r['build']['build_complete']:raise ValueError('Incomplete application contract')
 for n,b in d['packets'].items():
  if(bundle/n).read_bytes()!=b or H(b)!=r['packets'][n]:raise ValueError('Changed source packet '+n)
 for n,h in r['host'].items():
  if H((ROOT/n).read_bytes())!=h:raise ValueError('Changed host')
 for row in r['build']['compile']:
  if H((ROOT/row['source']).read_bytes())!=row['source_sha256']:raise ValueError('Changed compiled source')
 exe=bundle/'native-build'/Path(r['build']['executable']).name
 if H(exe.read_bytes())!=r['build']['executable_sha256']:raise ValueError('Changed executable')
 expected=H(json.dumps({k:r[k]for k in('material','sources','packets','host')}|{'executable':r['build']['executable_sha256']},sort_keys=True).encode())
 if expected!=r['binding']:raise ValueError('Changed source/build binding')
 return r,d,exe


def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--macro-v5-crop-project',action='store_true',required=True);p.add_argument('--input',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--build-only',action='store_true');p.add_argument('--build-bundle',type=Path);p.add_argument('--kernel-opt',choices=('O0','O2'),default='O2');p.add_argument('--reuse-record',type=Path);p.add_argument('--restart',type=Path);a=p.parse_args(argv)
 if a.build_only:
  if a.input is None or a.restart or a.build_bundle:p.error('Explicit source build required')
  print(json.dumps(make_bundle(a.input,a.output,a.kernel_opt,a.reuse_record)));return 0
 if not a.build_bundle or a.input or a.reuse_record:p.error('Verified bundle required')
 from macro_crop09_run import run
 return run(a.build_bundle,a.output,a.restart)
