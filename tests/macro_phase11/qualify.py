"""One original first daily crop transition, exact boundary restart and controls."""
import argparse,copy,hashlib,importlib.util,json,math,os,re,struct,subprocess,sys,time,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'));sys.path.insert(0,str(ROOT/'tests/macro_crop09'))
from fixture import fixture
from macro_phase11 import make_bundle,verify
from macro_phase11_run import run
from macro_v5_mapping import scalar,crop_table
H=lambda b:hashlib.sha256(b).hexdigest()
def physical(a,b,old,new,expected_offset):
 assert len(a)==len(b)and all(zlib.crc32(x[:-4])==struct.unpack('<I',x[-4:])[0]for x in(a,b))
 q=struct.unpack('<'+str((len(a)-4)//8)+'q',a[:-4]);r=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);n=q[13];start=26+2*n;nd=q[start+2];surface=start+7+nd+5*nd*n+n;certificate=surface+18;identities=(3,certificate+1)
 assert all(q[i]==old and r[i]==new for i in identities)
 offset=None
 if q[surface+4]==1:
  offset=q[surface+5]-old;assert offset==r[surface+5]-new==expected_offset;identities+=(surface+5,)
 else:assert q[surface+4]==r[surface+4]==0 and q[surface+5]==r[surface+5]==0
 assert all(x==y for i,(x,y)in enumerate(zip(q,r))if i not in identities)
 return dict(words=len(q),declared_identity_words=list(identities),source_window_offset=offset,all_other_native_words_exact=True)
def qualify(build,out,opt,reuse=None,bundle=None,project=None,reference=None,observed_hot=False,observed_native=False):
 out.mkdir(parents=True,exist_ok=observed_hot)
 if project is None:project,reference=fixture(out/'source-project')
 if bundle is None:bundle=build/'bundle';make_bundle(project,bundle,opt,reuse)
 meta,data,exe=verify(bundle);r=dict(source_commit=meta['source_head'],current_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),observed_native_without_replay=observed_native,optimization=opt,scope='One original first daily IDEV1 crop transition, no full-season/field extension',complete=False,commands=[],native_limit_seconds=20,physics_changes=False,budget_changes=False)
 def persist():(out/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n')
 persist()
 if observed_hot:assert json.loads((out/'hot/RESULT.json').read_text())['complete']
 else:assert run(bundle,out/'hot')==0
 if observed_native:assert json.loads((out/'cold/RESULT.json').read_text())['complete']
 else:assert run(bundle,out/'cold',out/'hot/accepted-boundary.zip')==0
 assert(out/'hot/native.bin').read_bytes()==(out/'cold/native.bin').read_bytes()
 assert(out/'hot/accepted-history.json').read_bytes()==(out/'cold/accepted-history.json').read_bytes()
 d=data['document'];text=data['sources'][d['inputs']['crop']['path']].decode('cp1252');lcc=scalar(text,'LCC');stage=2/lcc;table=crop_table(text,'LAITB');expected_lai=table[1]+(stage-table[0])/(table[2]-table[0])*(table[3]-table[1])
 source=[list(map(float,l.split()[1:]))for l in(out/'hot/stdout').read_text().splitlines()if l.split()and l.split()[0]=='PHASE11_CROP'];assert len(source)==2 and source[0][0:3]==[0,0,0]and source[1][0:2]==[1,1]
 assert source[1][2]==stage and abs(source[1][3]-expected_lai)<=8*sys.float_info.epsilon*expected_lai and source[1][3]>source[0][3]
 assert source[0][4]==source[1][4]==30 and source[0][6]==source[1][6]==1.2 and source[1][5]>source[0][5]
 first=(out/'hot/native.bin-initial-window.bin').read_bytes();assert H(first)=='6bc84079704b2ae1990bdbef31d3a71c998886463767265e479b30e98b4945ab'
 # Regenerate the same source calendar for the strict original constructor.
 reference=Path(reference);old=struct.unpack_from('<q',(reference/'material.bin').read_bytes(),32)[0];raw=struct.pack('<4q2d',51101,old,1,1,*data['calendar_bounds']);(reference/'calendar.bin').write_bytes(raw+struct.pack('<I',zlib.crc32(raw)))
 prefix=out/'reference.bin';argv=list(map(str,[exe,'reference',reference,prefix,old,'-']));start=time.monotonic()
 if observed_native:
  route=json.loads((out/'REFERENCE.json').read_text());assert route['argv']==argv
 else:
  route=reference_route(argv,meta)
 (out/'REFERENCE.json').write_text(json.dumps(route,indent=2));assert route['returncode']==0 and not route['censored']and route['seconds']<=20
 windows=[list(map(float,l.split()[1:]))for l in(out/'hot/stdout').read_text().splitlines()if l.split()and l.split()[0]=='DAY11_SOURCE_DAY']
 assert [v[4]for v in windows]==[.002,.8665,1.0]and [v[0]for v in windows]==[0,0,1]
 comparisons=[physical(Path(str(prefix)+s).read_bytes(),Path(str(out/'hot/native.bin')+s).read_bytes(),old,meta['material']['material_id'],sum(v[4]<t for v in windows))for s,t in [('-initial.bin',0),('-first.bin',.001),('-initial-window.bin',.002),('-boundary.bin',1),('',1.002)]]
 with zipfile.ZipFile(out/'hot/accepted-boundary.zip')as z:native=z.read('native.bin');record=json.loads(z.read('record.json'))
 negatives=[]
 for label,mutate in [('stale-phase',lambda d:d['next_phase'].update(completed_days=0,development_stage=0)),('double-phase',lambda d:d['next_phase'].update(completed_days=2,development_stage=4/lcc)),('wrong-binding',lambda d:d.update(binding='0'*64)),('missing-phase',lambda d:d.pop('next_phase')),('negative-root',lambda d:d['rows'][0].update(root_uptake_cm=-1)),('changed-water',lambda d:d['rows'][0].update(in_cm=1)),('changed-clock',lambda d:d['rows'][0].update(t1=.002)),('changed-stock',lambda d:d['stocks_end_cm'].__setitem__(0,-1))]:
  bad=copy.deepcopy(record);mutate(bad);p=out/(label+'.zip')
  with zipfile.ZipFile(p,'x')as z:z.writestr('native.bin',native);z.writestr('record.json',json.dumps(bad))
  target=out/(label+'-output')
  try:run(bundle,target,p)
  except(ValueError,KeyError,TypeError,AssertionError)as e:negatives.append(dict(label=label,refused=True,error=str(e)))
  else:raise AssertionError('Expected phase refusal '+label)
  assert not target.exists()
 p=bundle/'calendar.bin';saved=p.read_bytes();changed=bytearray(saved);struct.pack_into('<d',changed,32,1);struct.pack_into('<I',changed,len(changed)-4,zlib.crc32(changed[:-4]));p.write_bytes(changed);(out/'CRC-correct-forged-calendar.bin').write_bytes(changed)
 try:
  try:verify(bundle)
  except ValueError as e:negatives.append(dict(label='source-regenerated-calendar',refused=True,error=str(e)))
  else:raise AssertionError('Expected source refusal')
 finally:p.write_bytes(saved)
 histories=json.loads((out/'hot/accepted-history.json').read_text());routes=[json.loads((out/p/'RESULT.json').read_text())['route']for p in('hot','cold')]+[route]
 r.update(complete=True,phase_views=source,source_windows=windows,source_derived_next_phase=dict(completed_days=1,development_stage=stage),expected_source_lai=expected_lai,initial_window_accepted_raw_bytes_exact=True,all_own_native_and_history_exact=True,original_constructor_physical_native_comparisons=comparisons,negatives=negatives,native_sha256=H((out/'hot/native.bin').read_bytes()),boundary_sha256=H(native),routes=routes,maximum_native_seconds=max(t['seconds']for t in routes),maximum_component_residual_cm=max(t['maximum_component_residual_cm']for t in histories['rows']),field_qualified=False,seasonal_qualified=False);persist();return r
def reference_route(argv,meta):
 start=time.monotonic()
 try:
  q=subprocess.run(argv,capture_output=True,timeout=20,env={**os.environ,'PATH':str(Path(meta['build']['compiler']).parent)+os.pathsep+os.environ.get('PATH','')});route=dict(returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),censored=False)
 except subprocess.TimeoutExpired as e:route=dict(returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),censored=True)
 route.update(argv=argv,seconds=time.monotonic()-start,limit_seconds=20);return route
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--reuse-record',type=Path);p.add_argument('--bundle',type=Path);p.add_argument('--project',type=Path);p.add_argument('--reference',type=Path);p.add_argument('--observed-hot',action='store_true');p.add_argument('--observed-native',action='store_true');a=p.parse_args();print(json.dumps(qualify(a.build,a.output,a.opt,a.reuse_record,a.bundle,a.project,a.reference,a.observed_hot,a.observed_native)))
