"""Three preselected source-bound uptake contracts, no parameter search."""
import argparse,copy,hashlib,importlib.util,json,os,re,struct,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app/hybrid_water'))
sys.path.insert(0,str(ROOT/'tests/macro_crop09'))
def module(name,path):
 s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
fixture=module('crop09_fixture','tests/macro_crop09/fixture.py').fixture
physical_words=module('crop09_physical','tests/macro_crop09/qualify.py').physical_words
from macro_crop09 import make_bundle,prepare,verify
from macro_crop09_run import run,ROOT_BUDGET
from macro_project import crop_packet
H=lambda b:hashlib.sha256(b).hexdigest()

def source_fixture(out,kind):
 project,reference=fixture(out);d=json.loads(project.read_text())
 changes=[]
 if kind!='positive':
  material=out/d['inputs']['material']['path'];doc=json.loads(material.read_text())
  for item in (d,doc):item['provenance'].update(role='manufactured-verification',reference='ZERO10 '+kind+' algebraic verification from original Andelst; no field calibration')
  material.write_text(json.dumps(doc,indent=2));changes.append('material provenance only')
  if kind=='zero-demand':
   weather=out/d['inputs']['weather']['path'];body=weather.read_bytes();lines=body.splitlines(keepends=True);count=0
   for i,line in enumerate(lines):
    tokens=list(re.finditer(rb'\S+',line))
    if len(tokens)==12 and [x.group()for x in tokens[1:4]]==[b'1',b'1',b'1998']:
     start,end=tokens[10].span();assert line[start:end]==b'0.3680';lines[i]=line[:start]+b'0.0000'+line[end:];count+=1
   assert count==1;weather.write_bytes(b''.join(lines));(reference/'sources/andelst_meteo.998').write_bytes(weather.read_bytes());changes.append('first ETref 0.3680 -> 0.0000')
  elif kind=='full-drought':
   crop=out/d['inputs']['crop']['path'];body=crop.read_bytes()
   for key,value in [('HLIM3H',b'-10.0'),('HLIM3L',b'-20.0'),('HLIM4',b'-40.0')]:
    body,n=re.subn(rb'(?mi)^(\s*'+key.encode()+rb'\s*=\s*)[^!\r\n]+',lambda m:m[1]+value+b' ',body,count=1);assert n==1
   crop.write_bytes(body);changes.append('manufactured HLIM3H/L/4 = -10/-20/-40 cm')
  else:raise ValueError(kind)
  old_id=struct.unpack_from('<q',(reference/'material.bin').read_bytes(),32)[0]
  packet=crop_packet({'swap.swp':(out/d['inputs']['soil_controls']['path']).read_bytes(),'crop.crp':(out/d['inputs']['crop']['path']).read_bytes(),'swap.bbc':(out/d['inputs']['bottom']['path']).read_bytes(),'swap.dra':(out/d['inputs']['drainage']['path']).read_bytes()},'crop',old_id)
  (reference/'forcing.bin').write_bytes(packet)
  for row in d['inputs'].values():row['sha256']=H((out/row['path']).read_bytes())
  project.write_text(json.dumps(d,indent=2))
 return project,reference,changes

def qualify(build,out,opt,reuse=None):
 build.mkdir(parents=True,exist_ok=True)
 out.mkdir(parents=True,exist_ok=False)
 result=dict(source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),optimization=opt,contexts=[],complete=False,native_limit_seconds=20,physics_changes=False,budget_changes=False)
 def persist():(out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
 persist()
 for kind in ('positive','zero-demand','full-drought'):
  case=out/kind;case.mkdir();project,reference,changes=source_fixture(case/'source',kind)
  bundle=build/kind;make_bundle(project,bundle,opt,reuse);reuse=bundle/'native-build/BUILD.json';meta,data,exe=verify(bundle)
  assert run(bundle,case/'hot')==0
  assert run(bundle,case/'cold',case/'hot/accepted-first.zip')==0
  hot=case/'hot';cold=case/'cold'
  assert(hot/'native.bin').read_bytes()==(cold/'native.bin').read_bytes()
  assert(hot/'accepted-history.json').read_bytes()==(cold/'accepted-history.json').read_bytes()
  history=json.loads((hot/'accepted-history.json').read_text());rows=history['rows']
  source=[list(map(float,l.split()[1:]))for l in(hot/'stdout').read_text().splitlines()if l.startswith(' CROP09_SOURCE')or l.startswith('CROP09_SOURCE')]
  assert len(source)==1 and source[0][0]>0 and source[0][2]==1
  if kind=='positive':assert all(r['root_uptake_cm']>0 and r['root_potential_cm']>0 for r in rows)
  elif kind=='zero-demand':assert source[0][1]==0 and all(all(r[k]==0 for k in ('root_uptake_cm',*ROOT_BUDGET))for r in rows)
  else:
   assert source[0][1]>0 and all(r['root_uptake_cm']==0 and r['root_potential_cm']>0 and r['root_drought_reduction_cm']==r['root_potential_cm']and r['root_oxygen_reduction_cm']==0 for r in rows)
   heads=[float(l.split()[-1])for l in(hot/'stdout').read_text().splitlines()if 'CROP10_ROOT_HEAD_MAX'in l];assert len(heads)==2 and max(heads)<-40
  old_id=struct.unpack_from('<q',(reference/'material.bin').read_bytes(),32)[0];prefix=case/'reference.bin';argv=list(map(str,[exe,'reference',reference,prefix,old_id,'-',.001,.002]));start=time.monotonic()
  try:
   q=subprocess.run(argv,capture_output=True,timeout=20,env={**os.environ,'PATH':str(Path(meta['build']['compiler']).parent)+os.pathsep+os.environ.get('PATH','')});route=dict(returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),censored=False)
  except subprocess.TimeoutExpired as e:route=dict(returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),censored=True)
  route.update(argv=argv,seconds=time.monotonic()-start,limit_seconds=20);(case/'REFERENCE.json').write_text(json.dumps(route,indent=2));assert route['returncode']==0 and not route['censored']and route['seconds']<=20
  comparisons=[physical_words(Path(str(prefix)+suffix).read_bytes(),Path(str(hot/'native.bin')+suffix).read_bytes(),old_id,meta['material']['material_id'])for suffix in ('-initial.bin','-first.bin','')]
  with zipfile.ZipFile(hot/'accepted-first.zip')as z:native=z.read('native.bin');record=json.loads(z.read('record.json'))
  negatives=[]
  mutations=[('wrong-binding',lambda d:d.update(binding='0'*64)),('old-history',lambda d:d.pop('schema')),('negative-root',lambda d:d['rows'][0].update(root_uptake_cm=-1)),('changed-root',lambda d:d['rows'][0].update(root_uptake_cm=0 if kind=='positive'else .001)),('missing-budget',lambda d:d['rows'][0].pop('root_potential_cm')),('wrong-water',lambda d:d['rows'][0].update(in_cm=1)),('wrong-clock',lambda d:d['rows'][0].update(t1=.002)),('wrong-stock',lambda d:d['rows'][0]['stocks_end_cm'].__setitem__(0,-1))]
  for label,mutate in mutations:
   bad=copy.deepcopy(record);mutate(bad);p=case/(label+'.zip')
   with zipfile.ZipFile(p,'x')as z:z.writestr('native.bin',native);z.writestr('record.json',json.dumps(bad))
   target=case/(label+'-output')
   try:run(bundle,target,p)
   except(ValueError,KeyError,TypeError,AssertionError)as e:negatives.append(dict(label=label,refused=True,error=str(e)))
   else:raise AssertionError('Expected refusal '+label)
   assert not target.exists()
  # Source regeneration must still reject a changed packet before native execution.
  packet=bundle/'forcing.bin';saved=packet.read_bytes();packet.write_bytes(saved[:-1]+bytes([saved[-1]^1]))
  try:
   try:verify(bundle)
   except ValueError as e:negatives.append(dict(label='changed-source-packet',refused=True,error=str(e)))
   else:raise AssertionError('Expected source refusal')
  finally:packet.write_bytes(saved)
  result['contexts'].append(dict(kind=kind,changes=changes,source_role=data['document']['provenance']['role'],native_sha256=H((hot/'native.bin').read_bytes()),rows=rows,source=source[0],reference_physical_words=comparisons,own_restart_native_and_history_exact=True,negatives=negatives,routes=[json.loads((p/'RESULT.json').read_text())['route']for p in(hot,cold)]+[route]))
  persist()
 result.update(complete=True,field_qualified=False,seasonal_qualified=False);persist();return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--reuse-record',type=Path);a=p.parse_args();print(json.dumps(qualify(a.build,a.output,a.opt,a.reuse_record)))
