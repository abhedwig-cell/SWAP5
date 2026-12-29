"""One original day62->63 table transition, own continuation and exact reference."""
import argparse,copy,hashlib,json,math,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from build import build
from fixture import fixture
from oracle import validate
from native_inventory import read_native
from fortran_build import build as reference_build
H=lambda b:hashlib.sha256(b).hexdigest()
def command(argv,out,label,compiler):
 start=time.monotonic()
 try:
  q=subprocess.run(list(map(str,argv)),capture_output=True,timeout=20,env={**os.environ,'PATH':str(Path(compiler).parent)+os.pathsep+os.environ.get('PATH','')});r=dict(returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),censored=False)
 except subprocess.TimeoutExpired as e:r=dict(returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),censored=True)
 r.update(argv=list(map(str,argv)),seconds=time.monotonic()-start,limit_seconds=20);(out/(label+'.json')).write_text(json.dumps(r,indent=2));(out/(label+'.stdout')).write_bytes(r['stdout'].encode());(out/(label+'.stderr')).write_bytes(r['stderr'].encode());return r
def qualify(buildroot,out,cache,opt,reuse=None,existing=None,observed_hot=False,observed_reference=None):
 out.mkdir(parents=True,exist_ok=observed_hot);directory,seeds,ends,custody=fixture(cache)
 if existing:b=json.loads(Path(existing).read_text())
 else:b=build(buildroot/'native-build',opt,reuse)
 exe=Path(b['executable']);seed=seeds[opt];mid=custody['material_id'];material=(directory/'material.bin').read_bytes();crop=(directory/'crop-1.bin').read_bytes()
 r=dict(producer=b['source_head'],reader=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),optimization=opt,scope='One original inherited day62 context and first table crossing; no day0..62replay',complete=False,custody=custody,build=b,native_limit_seconds=20,physics_changes=False,budget_changes=False)
 def persist():(out/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n')
 persist()
 hot=json.loads((out/'HOT.json').read_text())if observed_hot else command([exe,'hot',directory,out/'native.bin',mid,seed],out,'HOT',b['compiler'])
 assert hot['returncode']==0 and not hot['censored']and hot['seconds']<=20
 observations=validate(hot['stdout'],crop,material)
 cold=command([exe,'cold',directory,out/'cold.bin',mid,out/'native.bin-post-first.bin'],out,'COLD',b['compiler']);assert cold['returncode']==0 and not cold['censored']and cold['seconds']<=20
 assert(out/'cold.bin').read_bytes()==(out/'native.bin').read_bytes()and(out/'cold.bin-initial.bin').read_bytes()==(out/'native.bin-post-first.bin').read_bytes()
 assert(out/'native.bin-initial.bin').read_bytes()==seed.read_bytes()
 archival_exact=(out/'native.bin-boundary.bin').read_bytes()==ends[opt].read_bytes()
 if os.name=='nt':assert archival_exact
 r['archival_windows_boundary_exact']=archival_exact
 if observed_reference:
  prior=Path(observed_reference);ref=json.loads((buildroot/'reference'/'BUILD.json').read_text());reference=json.loads((prior/'REFERENCE.json').read_text())
  assert ref['optimization']==opt and H(Path(ref['executable']).read_bytes())==ref['executable_sha256']
  for row in ref['compile']:assert H((ROOT/row['source']).read_bytes())==row['source_sha256']
  assert reference['argv'][0]==ref['executable'] and Path(reference['argv'][2]).read_bytes()==seed.read_bytes()
  for suffix in ('','-initial.bin'):(out/('reference.bin'+suffix)).write_bytes((prior/('reference.bin'+suffix)).read_bytes())
  r['reference_inherited_from']=str(prior)
 else:
  ref=reference_build(buildroot/'reference',opt,Path(b['executable']).parent/'BUILD.json');reference=command([ref['executable'],directory,seed,out/'reference.bin',mid,63],out,'REFERENCE',b['compiler'])
 assert reference['returncode']==0 and not reference['censored']and reference['seconds']<=20
 assert(out/'reference.bin').read_bytes()==(out/'native.bin-boundary.bin').read_bytes()and(out/'reference.bin-initial.bin').read_bytes()==seed.read_bytes()
 negatives=[]
 bad=out/'corrupt-input.bin';body=bytearray(seed.read_bytes());body[-1]^=1;bad.write_bytes(body)
 for label,mode,identity,input in[('wrong-cold-clock','cold',mid,seed),('wrong-hot-clock','hot',mid,out/'native.bin-post-first.bin'),('wrong-material','hot',mid+1,seed),('corrupt-native','hot',mid,bad)]:
  prefix=out/(label+'-refused.bin');q=command([exe,mode,directory,prefix,identity,input],out,label,b['compiler']);assert q['returncode']not in(None,0)and not q['censored']and q['seconds']<=20 and not prefix.exists()and not Path(str(prefix)+'-initial.bin').exists();negatives.append(dict(label=label,refused=True,route=q))
 lines=hot['stdout'].splitlines()
 for label,mutate in[('snapped-day62',lambda p:p.__setitem__(2,str(observations['source_knot']))),('stale-day63-root',lambda p:p.__setitem__(4,'30.0'))]:
  target='day62'if label.startswith('snapped')else'day63';changed=[]
  for l in lines:
   p=l.split()
   if len(p)>2 and p[:2]==['TABLE12_VIEW',target]:mutate(p);l=' '.join(p)
   changed.append(l)
  text='\n'.join(changed);(out/(label+'.stdout')).write_bytes(text.encode())
  try:validate(text,crop,material)
  except AssertionError:negatives.append(dict(label=label,refused=True,readonly_false_promotion=True))
  else:raise AssertionError('Expected source-view refusal '+label)
 changed=[]
 for l in lines:
  p=l.split()
  if p[:2]==['TABLE12_CDF','day63']:l='TABLE12_CDF day63 '+' '.join(str(i/31)for i in range(32))
  changed.append(l)
 text='\n'.join(changed);(out/'wrong-density.stdout').write_bytes(text.encode())
 try:validate(text,crop,material)
 except AssertionError:negatives.append(dict(label='wrong-density',refused=True,readonly_false_promotion=True))
 else:raise AssertionError('Expected wrong-density refusal')
 states={name:read_native((out/name).read_bytes(),material)for name in('native.bin-initial.bin','native.bin-boundary.bin','native.bin-post-first.bin','native.bin','cold.bin')}
 assert [states[n]['clock']for n in('native.bin-initial.bin','native.bin-boundary.bin','native.bin-post-first.bin','native.bin')]==[62,63,63.001,63.002]
 roots=[list(map(float,l.split()[1:]))for l in hot['stdout'].splitlines()if l.split()and l.split()[0]=='CROP09_ROOT'];inventory=[list(map(float,l.split()[1:]))for l in hot['stdout'].splitlines()if l.split()and l.split()[0]=='PUBLIC_INVENTORY'];assert len(roots)==len(inventory)>2
 support=lambda text:[list(map(float,l.split()[1:]))for l in text.splitlines()if l.split()and l.split()[0]=='TABLE12_SUPPORT']
 active=support(hot['stdout']);cold_support=support(cold['stdout']);assert len(active)==len(roots) and len(cold_support)==1
 assert all(x[4]==0 and (x[2]==30 and x[3]==0 if x[0]<63 else x[2]==31 and x[3]>0)for x in active)
 assert cold_support==active[-1:];r['accepted_root_support']=dict(cell31_before_cm=sum(x[3]for x in active if x[0]<63),cell31_after_cm=sum(x[3]for x in active if x[0]>=63),outside_support_cm=sum(x[4]for x in active),cold_last_interval_exact=True)
 previous=states['native.bin-initial.bin']['stock_cm'];ins=0;outs=0
 for a,v in zip(roots,inventory):
  assert 0<=a[3]<=1e-10 and abs(v[2]-previous-a[4]+a[5])<=1e-9;ins+=a[4];outs+=a[5];assert abs(v[2]-v[1]-ins+outs)<=1e-9;previous=v[2]
 assert abs(previous-states['native.bin']['stock_cm'])<=1e-12
 r.update(complete=True,observations=observations,states=states,reference_build=ref,routes=dict(hot=hot,cold=cold,reference=reference),negatives=negatives,current_boundary_original_native_exact=archival_exact,current_reference_boundary_exact=True,own_cold_native_exact=True,maximum_native_seconds=max(t['seconds']for t in[hot,cold,reference,*[n['route']for n in negatives if 'route'in n]]),maximum_component_residual_cm=max(x[3]for x in roots),accepted_intervals=len(roots),field_qualified=False,seasonal_qualified=False);persist();return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--reuse-record',type=Path);p.add_argument('--existing',type=Path);p.add_argument('--observed-hot',action='store_true');p.add_argument('--observed-reference',type=Path);a=p.parse_args();result=qualify(a.build,a.output,a.cache,a.opt,a.reuse_record,a.existing,a.observed_hot,a.observed_reference);print(json.dumps({k:result[k]for k in('complete','optimization','maximum_native_seconds','accepted_root_support')}))
