"""Compare genuine physical pool drivers using literal baseline and extracted pools."""
import argparse,hashlib,json,os,re,shutil,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
BASE='2478f7a770519604740b775ba6b7552ca31294d7';H=lambda b:hashlib.sha256(b).hexdigest()
NAMES=('initialize_parallel_outputs','build_parallel_aggregate','finalize_parallel_runtime','initialize_rejected_outputs','canonicalize_publication','find_template_index')
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);a=p.parse_args();a.output.mkdir(exist_ok=True);assert not(a.output/'WORKER15.json').exists()
 j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),opt=a.opt,events=[],structural={},scope='Both pool implementations use one identical current dependency closure. Baseline pool code is literal accepted2478; no historical fixed-HEAD source gate is executed. No newly admitted physical or threading profile.')
 def save():(a.output/'WORKER15.json').write_text(json.dumps(j,indent=2)+'\n')
 def command(label,argv,cwd,limit,env=None):
  tick=time.monotonic()
  with(a.output/(label+'.stdout')).open('wb')as so,(a.output/(label+'.stderr')).open('wb')as se:
   q=subprocess.Popen(list(map(str,argv)),cwd=cwd,stdout=so,stderr=se,env=env)
   try:q.wait(timeout=max(0.01,limit-(time.monotonic()-tick)));censored=False
   except subprocess.TimeoutExpired:q.kill();q.wait();censored=True
  row=dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,censored=censored,seconds=time.monotonic()-tick,limit_seconds=limit);j['events'].append(row);save();assert q.returncode==0 and not censored and row['seconds']<=limit,label
 save()
 try:
  helper=(R/'src/runtime/mod_fmr_parallel_pool_publication.f90').read_text();before=after=0
  for filename in ('mod_fmr_parallel_worker_pool.f90','mod_fmr_parallel_root_uptake_pool.f90'):
   path='src/runtime/'+filename;old=subprocess.check_output(['git','show',BASE+':'+path],cwd=R).decode();new=(R/path).read_text();before+=len(old.splitlines());after+=len(new.splitlines())
   routines=r'(?ims)^  (?:subroutine|logical function) (?:fmr_run_parallel_\w+|parallel_\w+_profile_admitted)\b.*?^  end (?:subroutine|function) \w+[^\n]*\n'
   assert re.findall(routines,old)==re.findall(routines,new),'Guard or OpenMP physical entry changed'
   for name in NAMES:
    pattern=r'(?ims)^  (?:subroutine|integer function) '+name+r'\b.*?^  end (?:subroutine|function) '+name+r'\b[^\n]*\n';x=re.search(pattern,old).group();y=re.search(pattern,helper).group();assert re.sub(r'\s','',x)==re.sub(r'\s','',y),name
   j['structural'][path]=dict(baseline_sha256=H(old.encode()),current_sha256=H(new.encode()),guards_and_execution_literal=True,all_six_extracted_helpers_literal=True)
  after+=len(helper.splitlines());j['production_lines_before']=before;j['production_lines_after']=after;j['production_lines_removed']=before-after;save()
  prepared=a.output/'prepared';command('prepare',[sys.executable,'-B',D/'worker15_prepare.py','--output',prepared],R,60);metadata=json.loads((prepared/'WORKER15_PREPARED.json').read_bytes());j['preparation']=metadata;save()
  environment={**os.environ,**metadata['environment']};opt='-'+a.opt;outputs={}
  pool_paths=set(metadata['baseline_pool_sources']);common_sources=[x for x in metadata['ordered_sources']if x not in pool_paths]
  # No common object may have consumed one view's pool module. Consumers
  # (the genuine drivers) are rebuilt against the intended per-view headers.
  for relative in common_sources:
   assert not re.search(r'(?mi)^\s*use\s+mod_fmr_parallel_(?:worker|root_uptake)_pool\b',(R/relative).read_text()),relative
  compiler=Path(shutil.which('gfortran')).resolve();compiler_sha=H(compiler.read_bytes());common=a.output/'common';common.mkdir();shared=[];identities={}
  for i,relative in enumerate(common_sources):
   source=R/relative;source_sha=H(source.read_bytes());obj=common/(str(i)+'-'+source.stem+'.o');flags=[*metadata['flags'],opt,'-I'+str(common),'-J'+str(common)];limit=60 if source.name in ('mod_fmr_serialized_reference_backend.f90','headcalc.f90')else 20
   command('common-compile-'+str(i),['gfortran',*flags,'-c',source,'-o',obj],common,limit);assert H(source.read_bytes())==source_sha;shared.append(obj);identities[relative]=dict(source_sha256=source_sha,object_sha256=H(obj.read_bytes()),object=str(obj),compiler_sha256=compiler_sha,flags=flags)
  modules={x.name:H(x.read_bytes())for x in common.glob('*.mod')};j['shared_compile_identity']=dict(compiler=str(compiler),compiler_sha256=compiler_sha,sources=identities,module_sha256=modules,unchanged_common_closure_compiled_once=True);save()
  for view in ('baseline','changed'):
   work=a.output/view;work.mkdir();objects=list(shared)
   for name,sha in modules.items():
    shutil.copyfile(common/name,work/name);assert H((work/name).read_bytes())==sha
   for i,relative in enumerate(x for x in metadata['ordered_sources']if x in pool_paths):
    source=R/relative
    if view=='baseline':source=Path(metadata['baseline_pool_sources'][relative]['path'])
    obj=work/(str(i)+'-'+source.stem+'.o');flags=[*metadata['flags'],opt,'-I'+str(work),'-J'+str(work)];command(view+'-pool-compile-'+str(i),['gfortran',*flags,'-c',source,'-o',obj],work,20);objects.append(obj)
   for name in ('v1_regression','root_attack'):
    source=prepared/(name+'.f90');obj=work/(name+'.o');exe=work/(name+('.exe'if os.name=='nt'else''));command(view+'-'+name+'-compile',['gfortran',*metadata['flags'],opt,'-I'+str(work),'-J'+str(work),'-c',source,'-o',obj],work,20);command(view+'-'+name+'-link',['gfortran','-fopenmp',opt,*objects,obj,'-o',exe],work,20);label=view+'-'+name+'-native';command(label,[exe],work,20,environment);body=(a.output/(label+'.stdout')).read_bytes();assert b'TRUE_MULTIWORKER_OVERLAP_CONTROL=PASS'in body and b'HARD_MASS_ALL_CASES=PASS'in body;outputs[(view,name)]=body
  assert H(compiler.read_bytes())==compiler_sha
  for relative,row in identities.items():assert H((R/relative).read_bytes())==row['source_sha256']and H(Path(row['object']).read_bytes())==row['object_sha256']
  for name in ('v1_regression','root_attack'):assert outputs[('baseline',name)]==outputs[('changed',name)],name
  j.update(status='ACTUAL_REAL_POOL_BASELINE_CHANGED_OUTPUT_EXACT_PASS',outputs={name:dict(sha256=H(outputs[('changed',name)]),bytes=len(outputs[('changed',name)]))for name in ('v1_regression','root_attack')})
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
