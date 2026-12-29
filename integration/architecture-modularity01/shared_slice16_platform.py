"""Bounded Linux shared-slice qualification, retained numeric seed and fresh science."""
import argparse,hashlib,io,json,re,shutil,subprocess,sys,time,traceback,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
AUTH='8b0b7d6b206d07ecf74a454172b323158cdc7408'
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--provider',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);a=p.parse_args();a.work=a.work.resolve();a.work.mkdir()
 root=a.work/('shared-slice16-'+a.opt);root.mkdir();j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),events=[],warm150_days_replayed=0,scope='Retained numeric Linux seed; fresh same-host numeric and analytic public comparisons. No analytical Linux historical science or admission inferred.')
 def save():(a.work/'PLATFORM16.json').write_text(json.dumps(j,indent=2)+'\n')
 def run(label,args,expected=0):
  argv=[sys.executable,'-B',*map(str,args)];tick=time.monotonic();row=dict(label=label,argv=argv);j['events'].append(row);save()
  with(a.work/(label+'.stdout')).open('wb')as so,(a.work/(label+'.stderr')).open('wb')as se:
   try:q=subprocess.run(argv,cwd=R,stdout=so,stderr=se,timeout=300);row.update(returncode=q.returncode,censored=False)
   except subprocess.TimeoutExpired:row.update(returncode=124,censored=True);save();raise
  row['seconds']=time.monotonic()-tick;save();assert row['returncode']==expected and not row['censored'],label
 def script(label,name,*args):run(label,[D/name,*args])
 def git(path):return subprocess.check_output(['git','show',AUTH+':'+path],cwd=R)
 def build(label,bundle,case,policy):run(label,[R/'tools/solute/run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',case,'--original-output','--private-state-policy',policy,'--reference-work',a.provider,'--kernel-opt',a.opt,'--donor-opt',a.opt,'--build-only','--output',bundle])
 def public(label,bundle,case):script(label,'run_private_process10.py','--provider',a.provider,'--build',bundle,'--case-path',case,'--opt',a.opt,'--policy','compact-module-state-v2','--days',4,'--cut',2,'--output',root/label)
 def native_members(path):
  with zipfile.ZipFile(path)as z:return {n:z.read(n)for n in ('result.end','macro.bin')}
 save()
 try:
  # Authenticate both CAS layers and the independently retained CI descriptor.
  present=subprocess.run(['git','cat-file','-e',AUTH+'^{commit}'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  if present.returncode:subprocess.run(['git','fetch','--filter=blob:none','--depth=1','origin',AUTH],cwd=R,check=True)
  index_body=git('integration/architecture-modularity01/COMPACT14_RAW.json');index=json.loads(index_body);logical='arch-state14-input-cache/COMPACT_LINUX_'+a.opt+'_ORIGINAL.zip';member=index['members'][logical];obj=index['objects'][member['sha256']];part=git('integration/architecture-modularity01/'+obj['part']);assert H(part)==index['parts'][obj['part']]['sha256']
  with zipfile.ZipFile(io.BytesIO(part))as z:artifact=z.read(obj['member'])
  assert H(artifact)==member['sha256'];descriptor=next(x for x in json.loads(git('integration/architecture-modularity01/COMPACT14_CI_ARTIFACT_DESCRIPTORS.json'))['artifacts']if x['name']=='arch-compact14-'+a.opt);assert descriptor['digest']=='sha256:'+H(artifact)
  j['retained_linux_origin']=dict(ref=AUTH,index_sha256=H(index_body),part=obj['part'],part_sha256=H(part),member=obj['member'],artifact_sha256=H(artifact),descriptor=descriptor)
  with zipfile.ZipFile(io.BytesIO(artifact))as old:
   platform=json.loads(old.read('compact14/PLATFORM14.json'));assert platform['status']=='ACTUAL_COMPACT_ANNUAL_COLD_ROLLBACK_REFERENCE_AND_MEMORY_PASS'
   baseline=old.read('compact14/compact-bundle/BUILD.json');meta=json.loads(baseline)
   for name,sha in meta['identity']['donor_generated'].items():assert H(old.read('compact14/compact-bundle/'+name))==sha
   seed=root/'retained-linux-day150.zip';seed.write_bytes(old.read('compact14/active-prefix/actual/accepted-column-1-day-150.zip'))
   with zipfile.ZipFile(seed)as z:assert json.loads(z.read('checkpoint.json'))['receipt']['day']==150
  baseline_path=root/'retained-Linux-BUILD.json';baseline_path.write_bytes(baseline)
  compiler=Path(shutil.which('gfortran')).resolve();assert H(compiler.read_bytes())==meta['identity']['compiler_sha256'],'Retained toolchain differs: no inherited compiled-reference qualification'
  case=a.provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth'
  script('literal-default-full','verify_compact_emission14.py','--provider',a.provider,'--case',case,'--opt',a.opt,'--output',root/'default-full')
  script('literal-v1','qualify_compact_preflight14.py','--provider',a.provider,'--case',case,'--opt',a.opt,'--baseline-build',baseline_path,'--baseline-sha256',H(baseline),'--output',root/'literal-v1')
  reference=root/'reference-bundle';build('fresh-literal-v1-build',reference,case,'compact-module-state-v1')
  fresh=json.loads((reference/'BUILD.json').read_bytes())
  for key in ('donor_generated','donor_flags','donor_objects','donor_modules','ttutil_modules','ttutil_library','compiler_sha256','target'):assert fresh['identity'][key]==meta['identity'][key],key
  # Honest actual fresh bindings; the retained BUILD is never relabeled/mutated.
  files={}
  for directory in (reference,a.provider/'build/swap-obj',a.provider/'build/ttutil-obj'):
   for path in directory.iterdir():
    if path.is_file()and(path.suffix in('.o','.mod','.f90')or path.name in('BUILD.json','PRIVATE_PROCESS_INVENTORY10.json','libttutil.a')):files[str(path.resolve())]=H(path.read_bytes())
  files[str(seed)]=H(seed.read_bytes());bindings=root/'reference-bindings.json';bindings.write_text(json.dumps(dict(authority=dict(role='FRESH_LITERAL_V1_REFERENCE_WITH_AUTHENTICATED_RETAINED_LINUX_SEED_NOT_PUBLIC_RESTART',retained_origin=j['retained_linux_origin'],retained_BUILD_sha256=H(baseline),fresh_BUILD_sha256=H((reference/'BUILD.json').read_bytes()),literal_preflight_sha256=H((root/'literal-v1/PREFLIGHT14.json').read_bytes())),files=files),indent=2)+'\n')
  script('reference-root-probe','shared_slice16_probe.py','--provider',a.provider,'--bundle',reference,'--case',case,'--accepted-files',bindings,'--native-seed',seed,'--day',150,'--output',root/'reference-v3')
  bundle=root/'numeric-bundle';build('numeric-v2-build',bundle,case,'compact-module-state-v2')
  projected_seed=root/'projected-seed.zip';script('lossless-test-seed','shared_slice16_seed.py','--old-bindings',bindings,'--old-probe',root/'reference-v3','--old-bundle',reference,'--new-bundle',bundle,'--seed',seed,'--macp',5000,'--output',projected_seed)
  candidate=root/'candidate-bindings.json';script('candidate-bindings','shared_slice16_bind.py','--provider',a.provider,'--bundle',bundle,'--old-bindings',bindings,'--old-probe',root/'reference-v3','--seed',projected_seed,'--output',candidate)
  script('projected-root-probe','shared_slice16_probe.py','--provider',a.provider,'--bundle',bundle,'--case',case,'--accepted-files',candidate,'--native-seed',projected_seed,'--day',150,'--projected','--global-context-controls','--output',root/'projected-v3')
  script('all21-comparison','shared_slice16_compare.py','--work',a.work,'--opt',a.opt,'--suffix','v3')
  analytic=root/'analytic-input';shutil.copytree(case,analytic);control=analytic/'swap.swp';text=control.read_text(encoding='cp1252');text,count=re.subn(r'(?mi)^(\s*SWCALT\s*=\s*)[+-]?\d+\b',lambda m:m[1]+'1',text);assert count==1;control.write_text(text,encoding='cp1252')
  text=control.read_text(encoding='cp1252')
  for parameter,value in (('TAMPLI','10.0'),('TMEAN','9.0'),('TIMREF','180.0'),('DDAMP','150.0')):
   assert not re.search(r'(?mi)^\s*'+parameter+r'\s*=',text),parameter
   text+='\n'+parameter+' = '+value+'\n'
  control.write_text(text,encoding='cp1252')
  # Analytical soil heat is an admitted profile only with the original
  # oxygen-stress consumers disabled on every crop, as in the existing
  # process-option qualification. Do not silently relax the model guard.
  for crop in analytic.glob('*.crp'):
   text=crop.read_text(encoding='cp1252')
   for selector in ('SWOXYGEN','SWWRTNONOX'):
    text,count=re.subn(r'(?mi)^(\s*'+selector+r'\s*=\s*)[+-]?\d+\b',lambda m:m[1]+'0',text);assert count==1,(crop.name,selector,count)
   crop.write_text(text,encoding='cp1252')
  for mode,current_case in (('numeric',case),('analytic',analytic)):
   v1=reference if mode=='numeric'else root/'analytic-reference-bundle'
   v2=bundle if mode=='numeric'else root/'analytic-bundle'
   if mode=='analytic':build('analytic-v1-build',v1,current_case,'compact-module-state-v1');build('analytic-v2-build',v2,current_case,'compact-module-state-v2')
   script(mode+'-fresh-v1-public','run_private_process10.py','--provider',a.provider,'--build',v1,'--case-path',current_case,'--opt',a.opt,'--policy','compact-module-state-v1','--days',4,'--cut',2,'--output',root/(mode+'-reference-public'))
   public(mode+'-public',v2,current_case)
   before=(root/(mode+'-reference-public/direct/daily.jsonl')).read_bytes();after=(root/(mode+'-public/direct/daily.jsonl')).read_bytes();assert before==after
   from shared_slice16_seed import transform_root
   fields=next(x['fields']for x in json.loads((reference/'PRIVATE_PROCESS_INVENTORY10.json').read_text())['owners']if x['module']=='MOD_re_global')
   observed=(root/'reference-v3/native.stdout').read_text();matches=re.findall(r'SHARED_SLICE16_AUTHENTIC_PRIVATE_AND_ROOT_OFFSET\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)',observed);assert len(matches)==1;_,offset,size,n=map(int,matches[0]);assert n==113 and size==360076
   left=native_members(root/(mode+'-reference-public/direct/accepted-column-1-day-4.zip'));right=native_members(root/(mode+'-public/direct/accepted-column-1-day-4.zip'));assert left['result.end']==right['result.end']
   first=left['macro.bin'].index(b'S5PVT014');assert first==right['macro.bin'].index(b'S5PVT016');assert left['macro.bin'][:first]==right['macro.bin'][:first];aa=left['macro.bin'][first:];bb=right['macro.bin'][first:];projection,checks=transform_root(aa[offset:offset+size],fields,n,5000)
   assert aa[72:offset]==bb[72:offset] and projection==bb[offset:offset+len(projection)] and aa[offset+size:]==bb[offset+len(projection):]
   (root/(mode+'-PUBLIC_DIFFERENTIAL16.json')).write_text(json.dumps(dict(all21_logical_fields_exact=checks,other_owners_and_thermal_exact=True,public_native_prefix_exact=True,rows_sha256=H(after),old_root_bytes=size,new_root_bytes=len(projection),scope='Actual same-host fresh v1/v2 day4 comparison; analytic is fresh scope, not retained Linux analytic inheritance',reference_checkpoint_sha256=H((root/(mode+'-reference-public/direct/accepted-column-1-day-4.zip')).read_bytes()),candidate_checkpoint_sha256=H((root/(mode+'-public/direct/accepted-column-1-day-4.zip')).read_bytes()),result_end_sha256=H(right['result.end']),public_prefix_sha256=H(left['macro.bin'][:first]),plant_record_sha256=H(aa[72:offset]),other_owners_and_thermal_sha256=H(aa[offset+size:]),reference_BUILD_sha256=H((v1/'BUILD.json').read_bytes()),candidate_BUILD_sha256=H((v2/'BUILD.json').read_bytes()),reference_input_identity=json.loads((v1/'BUILD.json').read_bytes())['inputs'],candidate_input_identity=json.loads((v2/'BUILD.json').read_bytes())['inputs']),indent=2)+'\n')
   script(mode+'-external','private_external_transactions10.py','--provider',a.provider,'--bundle',v2,'--case',current_case,'--origin',root/(mode+'-public/prefix/accepted-column-1-day-2.zip'),'--day',2,'--trajectory',root/(mode+'-public/direct/daily.jsonl'),'--policy','compact-module-state-v2','--prepare-limit-seconds',20,'--output',root/(mode+'-external'))
   # Ordinary public foreign BUILD binding is deliberately refused, no seed rewrite.
   target=root/(mode+'-foreign-refusal');run(mode+'-foreign-refusal',[R/'tools/solute/run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',current_case,'--original-output','--private-state-policy','compact-module-state-v2','--reference-work',a.provider,'--kernel-opt',a.opt,'--donor-opt',a.opt,'--build-bundle',v2,'--restart',seed,'--restart-day',150,'--days',151,'--checkpoint-at',151,'--timeout-seconds',20,'--output',target],expected=1)
   assert 'Accepted checkpoint identity, day or content does not match' in(a.work/(mode+'-foreign-refusal.stderr')).read_text();assert not list(target.rglob('accepted-*.zip'));assert all(not p.read_bytes().strip()for p in target.rglob('daily.jsonl'))
   retry=root/(mode+'-own-after-refusal');run(mode+'-own-after-refusal',[R/'tools/solute/run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',current_case,'--original-output','--private-state-policy','compact-module-state-v2','--reference-work',a.provider,'--kernel-opt',a.opt,'--donor-opt',a.opt,'--build-bundle',v2,'--restart',root/(mode+'-public/prefix/accepted-column-1-day-2.zip'),'--restart-day',2,'--days',4,'--checkpoint-at',4,'--timeout-seconds',20,'--output',retry]);assert native_members(retry/'accepted-column-1-day-4.zip')==right
  assert H(seed.read_bytes())==files[str(seed)] and H(baseline_path.read_bytes())==H(baseline)
  j.update(status='ACTUAL_LINUX_SHARED_SLICE_ROOT_HISTORY_STORAGE_AND_NUMERIC_ANALYTIC_PUBLIC_PASS',native_limit_seconds=20,probe_compile_limit_seconds=60,public_build_outer_limit_seconds=300,per_public_compiler_deadline_claim=False,retained_seed_replayed_days=0,analytic_role='FRESH_SAME_HOST_V1_V2_COMPARISON_NOT_RETAINED_LINUX_ANALYTIC_QUALIFICATION')
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
