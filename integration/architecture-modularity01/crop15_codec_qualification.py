"""Qualify genuine codec variants with one authenticated cached production closure.

No numerical model execution. Cache reuse requires matching source and object
hashes; a recompiled dependency forces recompilation of its consumers.
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
R=Path(__file__).resolve().parents[2]
CODEC='src/adapter/mod_wofost_crop_native_codec.f90'
BASE='2478f7a770519604740b775ba6b7552ca31294d7'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
USES=re.compile(r'^\s*use\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?(\w+)',re.M|re.I)
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
 mode=p.add_mutually_exclusive_group(required=True)
 mode.add_argument('--cache-build',type=Path);mode.add_argument('--fresh',action='store_true',help='compile the exact production dependency closure once in output/cache')
 p.add_argument('--opt',choices=['O0','O2'],required=True)
 p.add_argument('--run-budget',type=int,default=30,help='codec/compile process budget, not the physical native deadline')
 a=p.parse_args();a.output.mkdir(exist_ok=True)
 events=[]
 def run(args,cwd,label):
  start=time.monotonic();timed_out=False
  try:q=subprocess.run(list(map(str,args)),cwd=cwd,capture_output=True,timeout=a.run_budget)
  except subprocess.TimeoutExpired as e:
   timed_out=True;q=subprocess.CompletedProcess(args,124,e.stdout or b'',e.stderr or b'')
  stem=f'{len(events):03d}-{label}';(a.output/(stem+'.stdout')).write_bytes(q.stdout);(a.output/(stem+'.stderr')).write_bytes(q.stderr)
  events.append(dict(command=list(map(str,args)),cwd=str(cwd),returncode=q.returncode,seconds=time.monotonic()-start,log=stem,timed_out=timed_out,budget_seconds=a.run_budget))
  (a.output/'EVENTS.json').write_text(json.dumps(events,indent=2)+'\n')
  assert q.returncode==0,(label,q.stderr.decode(errors='replace'))
  return q.stdout
 ordered=run([sys.executable,'-B',R/'tests/support/augment_bartholomeus_backend_sources.py','--all',CODEC],R,'closure').decode().splitlines()
 assert ordered[-1]==CODEC
 if a.fresh:
  # Build only the codec's real dependencies; each variant still recompiles its
  # own codec and driver below through the same authenticated cache pathway.
  a.cache_build=a.output/'cache';a.cache_build.mkdir()
  compiler=Path(shutil.which('gfortran')).resolve()
  flags=['-'+a.opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off']
  if a.opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
  flags+=['-I'+str(a.cache_build),'-J'+str(a.cache_build)]
  fresh=dict(compiler=str(compiler),compiler_sha256=H(compiler),optimization=a.opt,flags=flags,build_complete=False,compile=[],module_providers14={},source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),closure=ordered[:-1])
  def save_build():(a.cache_build/'BUILD.json').write_text(json.dumps(fresh,indent=2)+'\n')
  save_build()
  for i,relative in enumerate(ordered[:-1]):
   source=R/relative;source_sha=H(source);obj=a.cache_build/f'{i:03d}-{source.stem}.o'
   argv=[str(compiler),*flags,'-c',str(source),'-o',str(obj)]
   run(argv,a.cache_build,'fresh-provider')
   assert H(source)==source_sha,relative
   object_sha=H(obj)
   fresh['compile'].append(dict(source=relative,source_sha256=source_sha,object=str(obj),object_sha256=object_sha,command=dict(argv=argv,returncode=events[-1]['returncode'],seconds=events[-1]['seconds'],censored=events[-1]['timed_out'],limit_seconds=a.run_budget)))
   for name in re.findall(r'^\s*module\s+(\w+)\s*$',source.read_text(),re.M|re.I):
    mod=a.cache_build/(name.lower()+'.mod');assert mod.is_file(),name
    fresh['module_providers14'][name.lower()]=dict(source=relative,source_sha256=source_sha,object_sha256=object_sha,path=str(mod),sha256=H(mod))
   save_build()
  assert H(compiler)==fresh['compiler_sha256']
  for row in fresh['compile']:
   assert H(R/row['source'])==row['source_sha256'] and H(Path(row['object']))==row['object_sha256']
  for provider in fresh['module_providers14'].values():assert H(Path(provider['path']))==provider['sha256']
  fresh['build_complete']=True;save_build()
 cache=json.loads((a.cache_build/'BUILD.json').read_text());assert cache['optimization']==a.opt
 compiler=Path(cache['compiler']);assert H(compiler)==cache['compiler_sha256']
 os.environ['PATH']=str(compiler.parent)+os.pathsep+os.environ['PATH']
 entries={x['source']:x for x in cache['compile']}
 assert cache['build_complete']
 module_inputs={}
 for name,provider in cache['module_providers14'].items():
  if provider['source']not in ordered:continue
  entry=entries[provider['source']]
  assert provider['source_sha256']==entry['source_sha256']
  assert provider['object_sha256']==entry['object_sha256']
  assert H(Path(provider['path']))==provider['sha256']
  module_inputs[name]=provider
 # One private module directory per variant; copied cache modules are immutable inputs.
 results={};manifests={}
 for variant in ('baseline','candidate'):
  out=a.output/variant;out.mkdir()
  for provider in module_inputs.values():
   mod=Path(provider['path']);shutil.copy2(mod,out/mod.name)
  # Preserve accepted ABI/physical/debug flags exactly; relocate only module paths.
  flags=[f for f in cache['flags']if not f.startswith(('-I','-J'))]+['-I'+str(out),'-J'+str(out)]
  objects=[];changed=set();records=[]
  providers={}
  for relative in ordered:
   body=(R/relative).read_text()
   for name in re.findall(r'^\s*module\s+(\w+)\s*$',body,re.M|re.I):providers[name.lower()]=relative
  for i,relative in enumerate(ordered):
   source=R/relative
   if relative==CODEC and variant=='baseline':
    source=out/'baseline-codec.f90';source.write_bytes(subprocess.check_output(['git','show',BASE+':'+CODEC],cwd=R))
   dependencies={providers[m.lower()]for m in USES.findall(source.read_text())if m.lower()in providers}
   old=entries.get(relative);reuse=relative!=CODEC and old is not None and not(dependencies&changed)
   if old is not None:assert old['command']['argv'][1:1+len(cache['flags'])]==cache['flags']
   reuse=reuse and old['source_sha256']==H(source) and Path(old['object']).exists() and H(Path(old['object']))==old['object_sha256']
   if reuse:obj=Path(old['object'])
   else:
    changed.add(relative);obj=out/f'{i:03d}-{source.stem}.o'
    run([compiler,*flags,'-c',source,'-o',obj],out,'provider')
   records.append(dict(source=relative,sha256=H(source),object=str(obj),object_sha256=H(obj),cached=bool(reuse)))
   objects.append(obj)
  # This is the actual production closure, not test substitute implementations.
  # Missing external routines are errors rather than silently stubbed physics.
  for name,driver in [('matrix',R/'tests/dataqual15_hupsel/native_crop_adapter_matrix.f90'),('driver',R/'integration/architecture-modularity01/crop15_codec_driver.F90')]:
   obj=out/(name+'.o');exe=out/(name+'.exe')
   cpp=['-cpp','-DLEGACY_BASELINE']if variant=='baseline'else['-cpp']
   run([compiler,*flags,*cpp,'-c',driver,'-o',obj],out,'driver-compile')
   response=out/(name+'-objects.rsp');response.write_text('\n'.join('"'+str(x)+'"'for x in [*objects,obj]))
   run([compiler,*flags,'@'+str(response),'-o',exe],out,'link')
   results[variant+'-'+name]=run([exe],out,'run').decode()
  manifests[variant]=dict(flags=flags,providers=records,rebuilt=len(changed),module_inputs=module_inputs)
 for mode in range(4):
  for value in range(2):
   name=f'schema-{mode}-{value}.bin'
   assert(a.output/'baseline'/name).read_bytes()==(a.output/'candidate'/name).read_bytes(),name
 assert all(re.search(marker+r'\s+T',results['baseline-driver'])for marker in ('BASELINE_MISSING_RETAINED','BASELINE_REUSED_TARGET_FAILURE','BASELINE_PARTIAL_READ_MUTATION'))
 assert 'CROP15_COMPLETE_REUSE_ABSENT_ATOMIC_SCHEMA_PASS'in results['candidate-driver']
 result=dict(source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),baseline=BASE,optimization=a.opt,compiler_sha256=H(compiler),cache_build=str(a.cache_build),cache_manifest_sha256=H(a.cache_build/'BUILD.json'),process_budget_seconds=a.run_budget,budget_scope='Codec qualification only, no physical native deadline modification',variants=manifests,results=results,legacy_matrix_sha256={p.name:H(p)for p in (a.output/'candidate').glob('schema-*.bin')},scope='Shared native crop codec only; no season admission, B2 remains external')
 (a.output/'CROP15_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print('CROP15_CODEC_QUALIFICATION_PASS',a.opt)
if __name__=='__main__':main()
