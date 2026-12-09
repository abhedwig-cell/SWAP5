"""Fixed original active-root source window, independent balances and own cold."""
import argparse,copy,hashlib,json,os,struct,subprocess,sys,time,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from fixture import fixture
from macro_crop09 import prepare,verify
from macro_crop09_run import run as application
H=lambda b:hashlib.sha256(b).hexdigest()

def physical_words(a,b,old,new):
 assert len(a)==len(b) and zlib.crc32(a[:-4])==struct.unpack('<I',a[-4:])[0] and zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
 q=struct.unpack('<'+str((len(a)-4)//8)+'q',a[:-4]);r=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);n=q[13];start=26+2*n;nd=q[start+2];surface=start+7+nd+5*nd*n+n;certificate=surface+18
 # Native4 header identity, Rutter source-window id and material certificate id.
 identities=(3,certificate+1)
 if q[surface+2]==2:
  assert q[surface+4]==r[surface+4]==1;identities+=(surface+5,)
 else:assert q[surface+4]==r[surface+4]==0 and q[surface+5]==r[surface+5]==0
 assert all(q[i]==old and r[i]==new for i in identities)
 assert all(x==y for i,(x,y)in enumerate(zip(q,r))if i not in identities)
 return dict(words=len(q),declared_identity_words=list(identities),all_other_native_words_exact=True)

def qualify(build,out,opt,reuse=None,bundle=None,project=None,reference=None,observed=False):
 prior=json.loads((out/'RESULT.json').read_text())if observed else None
 out.mkdir(parents=True,exist_ok=observed)
 if project is None:project,reference=fixture(out/'source-project')
 r=dict(source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),optimization=opt,scope='One original first active source window; no seasonal or second-field qualification',commands=[],complete=False)
 def persist():(out/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n')
 def command(label,argv,native=False):
  if observed:
   c=next(c for c in prior['commands']if c['label']==label);assert c['argv']==list(map(str,argv))and c['returncode']==0
   assert(out/(label+'.stdout')).is_file()and(out/(label+'.stderr')).is_file();r['commands'].append(c);persist();return
  start=time.monotonic();q=subprocess.run(list(map(str,argv)),cwd=ROOT,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PATH':str(Path(meta['build']['compiler']).parent)+os.pathsep+os.environ.get('PATH','')if native else os.environ.get('PATH','')},capture_output=True,timeout=20 if native else None)
  (out/(label+'.stdout')).write_bytes(q.stdout);(out/(label+'.stderr')).write_bytes(q.stderr);r['commands'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,seconds=time.monotonic()-start,limit_seconds=20 if native else None));persist();assert q.returncode==0,(label,q.stderr.decode(errors='replace')[-2500:])
 launcher=ROOT/'tools/solute/run_water.py'
 if bundle is None:
  build.mkdir(parents=True,exist_ok=False);bundle=build/'bundle'
  command('build',[sys.executable,'-B',launcher,'--macro-v5-crop-project','--build-only','--input',project,'--output',bundle,'--kernel-opt',opt,*(['--reuse-record',reuse]if reuse else[])])
 meta,data,exe=verify(bundle)
 command('hot',[sys.executable,'-B',launcher,'--macro-v5-crop-project','--build-bundle',bundle,'--output',out/'hot'])
 command('cold',[sys.executable,'-B',launcher,'--macro-v5-crop-project','--build-bundle',bundle,'--output',out/'cold','--restart',out/'hot/accepted-first.zip'])
 assert(out/'hot/native.bin').read_bytes()==(out/'cold/native.bin').read_bytes()
 assert(out/'hot/accepted-history.json').read_bytes()==(out/'cold/accepted-history.json').read_bytes()
 original_id=struct.unpack_from('<q',(reference/'material.bin').read_bytes(),32)[0];prefix=out/'reference.bin'
 command('reference',[exe,'reference',reference,prefix,original_id,'-',.001,.002],True)
 comparisons=[]
 for suffix in ('-initial.bin','-first.bin',''):
  comparisons.append(physical_words(Path(str(prefix)+suffix).read_bytes(),Path(str(out/'hot/native.bin')+suffix).read_bytes(),original_id,meta['material']['material_id']))
 negatives=[]
 def refuse(label,fn):
  try:fn()
  except (ValueError,AssertionError,KeyError,TypeError)as e:negatives.append(dict(label=label,refused=True,error=str(e)))
  else:raise AssertionError('Expected source refusal '+label)
 for label,kind,old,new in [('unsupported-crop','crop',b'IDEV = 1',b'IDEV = 2'),('unsupported-root','crop',b'SWCOMPENSATE = 0',b'SWCOMPENSATE = 1'),('unsupported-water','soil_controls',b'SWMACRO = 1',b'SWMACRO = 0')]:
  folder=out/label;folder.mkdir();manifest=copy.deepcopy(data['document'])
  for name,body in data['sources'].items():
   if name=='project.json':continue
   if name==manifest['inputs'][kind]['path']:
    assert old in body,(label,old);body=body.replace(old,new,1);manifest['inputs'][kind]['sha256']=H(body)
   p=folder/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
  (folder/'project.json').write_text(json.dumps(manifest));refuse(label,lambda:prepare(folder/'project.json'))
 folder=out/'source-window-after-day';folder.mkdir();manifest=copy.deepcopy(data['document'])
 for name,body in data['sources'].items():
  if name=='project.json':continue
  if name==manifest['inputs']['material']['path']:
   doc=json.loads(body);doc['values']['initial_step_day']=2.0;body=json.dumps(doc).encode();manifest['inputs']['material']['sha256']=H(body)
  if name==manifest['inputs']['soil_controls']['path']:
   import re
   body=re.sub(rb'(?mi)^(\s*DTMAX\s*=\s*)[^!\r\n]+',lambda m:m[1]+b'2.0 ',body,count=1);manifest['inputs']['soil_controls']['sha256']=H(body)
  p=folder/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
 (folder/'project.json').write_text(json.dumps(manifest));refuse('same-day-source-window',lambda:prepare(folder/'project.json'))
 p=bundle/'controls09.bin';saved=p.read_bytes();changed=bytearray(saved);struct.pack_into('<d',changed,16,2e-5);struct.pack_into('<I',changed,len(changed)-4,zlib.crc32(changed[:-4]));p.write_bytes(changed);(out/'CRC-correct-forged-controls.bin').write_bytes(changed)
 try:refuse('source-regeneration-not-CRC',lambda:verify(bundle))
 finally:p.write_bytes(saved)
 with zipfile.ZipFile(out/'hot/accepted-first.zip')as z:native=z.read('native.bin');record=json.loads(z.read('record.json'))
 for label,change in [('wrong-binding',lambda d:d.update(binding='0'*64)),('wrong-clock',lambda d:d['rows'][0].update(t1=.002)),('wrong-water',lambda d:d['rows'][0].update(in_cm=d['rows'][0]['in_cm']+1)),('zero-root',lambda d:d['rows'][0].update(root_uptake_cm=0)),('wrong-stock',lambda d:d['rows'][0]['stocks_end_cm'].__setitem__(0,d['rows'][0]['stocks_end_cm'][0]+1))]:
  bad=copy.deepcopy(record);change(bad);path=out/(label+'.zip')
  with zipfile.ZipFile(path,'x')as z:z.writestr('native.bin',native);z.writestr('record.json',json.dumps(bad))
  target=out/(label+'-output');refuse(label,lambda:application(bundle,target,path));assert not target.exists()
 source=[list(map(float,l.split()[1:]))for l in (out/'hot/stdout').read_text().splitlines()if l.split()and l.split()[0]=='CROP09_SOURCE'];assert len(source)==1 and source[0][0]>0 and source[0][1]>0 and source[0][2]==1
 hot=json.loads((out/'hot/RESULT.json').read_text());cold=json.loads((out/'cold/RESULT.json').read_text());assert hot['complete']and cold['complete']and hot['actual_positive_root_uptake_cm']>0
 r.update(original_execution_inherited_without_model_replay=observed,original_execution_source=prior['source_commit']if observed else r['source_commit'],complete=True,positive_actual_root_uptake_cm=hot['actual_positive_root_uptake_cm'],all_balances_within_original_budgets=True,own_cold_full_native_and_history_exact=True,original_constructor_physical_native_comparisons=comparisons,negatives=negatives,native_limit_seconds=20,physics_changes=False,budget_changes=False,field_qualified=False);persist();return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--reuse-record',type=Path);p.add_argument('--bundle',type=Path);p.add_argument('--project',type=Path);p.add_argument('--reference',type=Path);p.add_argument('--observed',action='store_true');a=p.parse_args();print(json.dumps(qualify(a.build,a.output,a.opt,a.reuse_record,a.bundle,a.project,a.reference,a.observed)))
