"""Actual existing generic weather/irrigation file and cold physical continuation.

One authenticated coherent production closure is shared by the old/new file
adapters. No provider substitutes or timeout retries are synthesized here.
The accepted historical driver supplies its original, explicitly bound grid
link scaffold and independent source oracles.
"""
import argparse,hashlib,importlib.util,json,os,re,shutil,struct,subprocess,sys,time,zlib
from pathlib import Path
from crop15_joint_prepare import prepare
R=Path(__file__).resolve().parents[2]
SOURCE='src/adapter/mod_crop_soil_n_joint_restart_file.f90'
BASE='2478f7a770519604740b775ba6b7552ca31294d7'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
 p.add_argument('--input-cache',type=Path,required=True);p.add_argument('--cache-build',type=Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args()
 a.output=a.output.resolve();a.output.mkdir(exist_ok=True)
 driver,fixture=prepare(a.output/'prepared',a.input_cache.resolve())
 cache=json.loads((a.cache_build/'BUILD.json').read_text());assert cache['optimization']==a.opt and cache['build_complete']
 compiler=Path(cache['compiler']);assert H(compiler)==cache['compiler_sha256']
 os.environ['PATH']=str(compiler.parent)+os.pathsep+os.environ['PATH'];os.environ['OMP_NUM_THREADS']='1'
 events=[];write_timings={}
 def run(args,cwd,label,native=False):
  budget=20 if native else 60;start=time.monotonic();timed_out=False
  try:q=subprocess.run(list(map(str,args)),cwd=cwd,capture_output=True,timeout=budget)
  except subprocess.TimeoutExpired as e:
   timed_out=True;q=subprocess.CompletedProcess(args,124,e.stdout or b'',e.stderr or b'')
  stem=f'{len(events):03d}-{label}';(a.output/(stem+'.stdout')).write_bytes(q.stdout);(a.output/(stem+'.stderr')).write_bytes(q.stderr)
  events.append(dict(command=list(map(str,args)),cwd=str(cwd),returncode=q.returncode,seconds=time.monotonic()-start,timed_out=timed_out,budget_seconds=budget,physical_native=native,log=stem))
  (a.output/'EVENTS.json').write_text(json.dumps(events,indent=2)+'\n')
  assert q.returncode==0,(label,q.returncode,q.stderr.decode(errors='replace'),q.stdout.decode(errors='replace'))
  text=q.stdout.decode(errors='replace')
  samples=[float(v)for v in re.findall(r'CROP15_JOINT_FILE_WRITE_SECONDS=\s*(\S+)',text)]
  if samples:write_timings[label]=dict(count=len(samples),total_seconds=sum(samples),maximum_seconds=max(samples),minimum_seconds=min(samples))
  return text
 # Explicit accepted legacy scaffold wins, exactly as in the incumbent runner.
 ordered=run([sys.executable,'-B',R/'tests/support/augment_bartholomeus_backend_sources.py','--all','tests/fsi/fsi04_real_headcalc_stubs.f90',SOURCE],R,'source-closure').splitlines()
 assert ordered[-1]==SOURCE and len(ordered)==len(set(ordered))
 entries={x['source']:x for x in cache['compile']}
 providers={}
 for relative in ordered:
  for module in re.findall(r'^\s*module\s+(\w+)\s*$',(R/relative).read_text(),re.M|re.I):
   assert module.lower()not in providers;providers[module.lower()]=relative
 common=a.output/'common';common.mkdir()
 module_inputs={}
 for module,provider in cache['module_providers14'].items():
  if provider['source']not in ordered:continue
  entry=entries[provider['source']]
  assert provider['source_sha256']==entry['source_sha256']and provider['object_sha256']==entry['object_sha256']
  assert H(Path(provider['path']))==provider['sha256']
  shutil.copy2(provider['path'],common/Path(provider['path']).name);module_inputs[module]=provider
 flags=[f for f in cache['flags']if not f.startswith(('-I','-J'))]
 def local_flags(out):return flags+['-I'+str(out),'-J'+str(out)]
 objects=[];changed=set();records=[]
 uses=re.compile(r'^\s*use\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?(\w+)',re.M|re.I)
 for index,relative in enumerate(ordered[:-1]):
  source=fixture/'grid_stubs.f90'if relative=='tests/fsi/fsi04_real_headcalc_stubs.f90'else R/relative
  dependencies={providers[name.lower()]for name in uses.findall(source.read_text())if name.lower()in providers}
  old=entries.get(relative)
  if old is not None:assert old['command']['argv'][1:1+len(cache['flags'])]==cache['flags']
  reuse=old is not None and not(dependencies&changed)and old['source_sha256']==H(source)
  reuse=reuse and Path(old['object']).exists()and H(Path(old['object']))==old['object_sha256']
  if reuse:obj=Path(old['object'])
  else:
   changed.add(relative);obj=common/f'{index:03d}-{source.stem}.o'
   run([compiler,*local_flags(common),'-c',source,'-o',obj],common,'provider')
  records.append(dict(source=relative,actual_source=str(source),source_sha256=H(source),object=str(obj),object_sha256=H(obj),cached=bool(reuse)))
  objects.append(obj)
 # Compile the same authoritative original HeadCalc and independent oracles
 # used by the retained driver. No translated replacement solver is supplied.
 externals=[R/'src/legacy/b1_10_port/headcalc.f90']+[fixture/(name+'_oracle.f90')for name in ('astro','daily_meteo','crop_germination','initial_owner','task2','preparation','sowing','oxygen','co2')]
 for index,source in enumerate(externals):
  obj=common/f'external-{index}.o';run([compiler,*local_flags(common),'-c',source,'-o',obj],common,'oracle')
  objects.append(obj);records.append(dict(source=str(source),source_sha256=H(source),object=str(obj),object_sha256=H(obj),cached=False))
 executables={};variants={}
 for variant in ('baseline','candidate'):
  out=a.output/variant;out.mkdir()
  for mod in common.glob('*.mod'):shutil.copy2(mod,out/mod.name)
  source=R/SOURCE
  if variant=='baseline':
   source=out/'baseline-joint.f90';source.write_bytes(subprocess.check_output(['git','show',BASE+':'+SOURCE],cwd=R))
  obj=out/'adapter.o';run([compiler,*local_flags(out),'-c',source,'-o',obj],out,'adapter')
  dobj=out/'driver.o';run([compiler,*local_flags(out),'-c',driver,'-o',dobj],out,'driver')
  exe=out/('crop15_joint.exe'if os.name=='nt'else'crop15_joint')
  linkargs=[*local_flags(out)]+(['-Wl,--stack,16777216']if os.name=='nt'else[])+[str(dobj),str(obj),*map(str,objects),'-o',str(exe)]
  rsp=out/'link.rsp';rsp.write_text('\n'.join('"'+v.replace('\\','/')+'"'for v in linkargs)+'\n')
  run([compiler,'@'+str(rsp)],out,'link');executables[variant]=exe
  variants[variant]=dict(adapter_source_sha256=H(source),object_sha256=H(obj),executable_sha256=H(exe),flags=local_flags(out))
 (a.output/'BUILD.json').write_text(json.dumps(dict(source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),compiler=str(compiler),compiler_sha256=H(compiler),cache_build=str(a.cache_build),cache_manifest_sha256=H(a.cache_build/'BUILD.json'),common_providers=records,common_recompiled=len(changed),module_inputs=module_inputs,variants=variants),indent=2)+'\n')
 weather=[fixture/name for name in ('weather.999','altered.999','bad.999','backup.999')]
 def execute(variant,mode,stocks,checkpoint='unused'):
  return run([executables[variant],*weather,mode,'neutral',checkpoint,stocks],executables[variant].parent,variant+'-'+stocks+'-'+mode,native=True)
 def image(variant,suffix):return Path(str(executables[variant])+'.morning.'+suffix)
 execute('baseline','native-write','zero')
 legacy=a.output/'legacy-S5WI0001.bin';shutil.copy2(image('baseline','checkpoint'),legacy)
 assert legacy.read_bytes()[:8]==b'S5WI0001'
 results={};images={}
 for stocks,tag in (('zero',b'S5WI0001'),('nonzero',b'S5WI0002')):
  execute('candidate','native-direct',stocks)
  expected=a.output/(stocks+'-continuous.bin');shutil.copy2(image('candidate','full'),expected)
  execute('candidate','native-write',stocks)
  checkpoint=a.output/(stocks+'-checkpoint.bin');shutil.copy2(image('candidate','checkpoint'),checkpoint)
  assert checkpoint.read_bytes()[:8]==tag
  if stocks=='zero':assert checkpoint.read_bytes()==legacy.read_bytes()
  text=execute('candidate','native-resume',stocks,legacy if stocks=='zero'else checkpoint)
  assert 'CROP15_JOINT_LIVE_RETAINED_EXACT=PASS'in text
  assert 'CROP15_JOINT_REFUSAL_ROLLBACK_BYTE_EXACT=PASS'in text
  assert image('candidate','resumed').read_bytes()==expected.read_bytes(),stocks+' continuous/cold whole-owner endpoint'
  images[stocks]=dict(checkpoint_sha256=H(checkpoint),endpoint_sha256=H(expected),tag=tag.decode())
  results[stocks]='ACTUAL_COLD9_10_CONTINUOUS_COMPLETE_BYTES_PASS'
 checkpoint=a.output/'nonzero-checkpoint.bin';raw=checkpoint.read_bytes()
 assert zlib.crc32(raw[:-4])==struct.unpack('<I',raw[-4:])[0]
 def crc_record(body):return body+struct.pack('<I',zlib.crc32(body))
 badcases={'crc':raw[:20]+bytes([raw[20]^1])+raw[21:], 'unknown-schema':crc_record(b'S5WI0003'+raw[8:-4]),'wrong-legacy-schema':crc_record(b'S5WI0001'+raw[8:-4]),'truncated':raw[:-1]}
 for label,data in badcases.items():
  bad=a.output/(label+'.bin');bad.write_bytes(data)
  text=execute('candidate','native-reject','nonzero',bad)
  assert 'TCS6_NATIVE_INVALID_NO_PARTIAL_PUBLICATION=PASS'in text
  results[label]='REFUSED_NO_PUBLICATION'
 text=execute('candidate','native-reject-config','nonzero',checkpoint)
 assert 'TCS6_NATIVE_INVALID_NO_PARTIAL_PUBLICATION=PASS'in text;results['config']='REFUSED_NO_PUBLICATION'
 result=dict(source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),baseline=BASE,optimization=a.opt,images=images,legacy_baseline_sha256=H(legacy),results=results,whole_file_write_timings=write_timings,timing_scope='Whole validated public file write; upper bound on scratch preflight overhead, not isolated solver timing',scope='Actual generic existing file caller, manufactured retained stocks; authentic physical water heat root irrigation days9..10; no broader biological season admission',events_sha256=H(a.output/'EVENTS.json'),build_sha256=H(a.output/'BUILD.json'),preparation_sha256=H(a.output/'prepared/CROP15_JOINT_PREPARED.json'))
 (a.output/'CROP15_JOINT_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print('CROP15_JOINT_ACTUAL_COLD_ADVANCE_ROLLBACK_LEGACY_PASS',a.opt)
if __name__=='__main__':main()
