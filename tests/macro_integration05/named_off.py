"""Real current Grassgrowth/Hupsel/SaltFarm public transactions, no rebuild."""
import argparse,hashlib,json,os,re,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()

def images(path,names):
 with zipfile.ZipFile(path)as z:return {n:z.read(n)for n in names}

def child(a):
 sys.path.insert(0,str(ROOT/'app/hybrid_water'))
 import daily_host as h
 from daily_coupling import CoupledDailyColumn,validate_bundle
 project={'grass':h.GRASSGROWTH,'hupsel':h.HUPSEL,'saltfarm':h.SALTFARM}[a.profile]
 assert not project.macro
 out=a.output.resolve();assert ROOT not in out.parents;out.mkdir(parents=True,exist_ok=False)
 bundle=a.bundle.resolve();reference=a.reference.resolve();before=(bundle/'BUILD.json').read_bytes();meta,case=validate_bundle(bundle,reference,project)
 swp=next(case.glob('*.swp'));switches=re.findall(r'(?mi)^\s*SWMACRO\s*=\s*([+-]?\d+)\b',swp.read_text(encoding='cp1252'));assert switches==['0'],switches
 r=dict(profile=a.profile,source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),BUILD_sha256=H(before),project_declares_macro=False,actual_input_SWMACRO=0,input_swp_sha256=H(swp.read_bytes()),kernel_source_hashes_verified=meta['identity']['kernel_sources'],compiler_sha256=meta['identity']['compiler_sha256'],existing_executable_sha256=meta['executable_sha256'],compiled_model_binaries_reused=True,new_compiler_calls=0,runs=[],complete=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 persist();hot=CoupledDailyColumn(bundle,reference,out/'hot',project,'INTEGRATION05-'+a.profile)
 first=hot.prepare();discarded=images(hot._candidate[3],h.CHECKPOINT_FILES);hot.discard(first);assert hot.day==hot.revision==0 and hot.checkpoint is None
 try:hot.accept(first)
 except ValueError:r['discarded_proposal_reuse_refused']=True
 else:raise AssertionError('Discarded proposal accepted')
 proposal=hot.prepare();retry=images(hot._candidate[3],h.CHECKPOINT_FILES);assert retry==discarded
 r['discard_direct_retry_complete_native_exact']=True;r['runs'].append(proposal.budget);hot.accept(proposal);assert hot.day==hot.revision==1
 day1=hot.checkpoint;day1_hash=H(day1.read_bytes());cold=CoupledDailyColumn(bundle,reference,out/'cold',project,'INTEGRATION05-'+a.profile,origin=day1,day=1)
 for label,column in [('hot2',hot),('cold2',cold)]:
  proposal=column.prepare();r['runs'].append(proposal.budget);column.accept(proposal);assert column.day==column.revision==2
  r[label+'_checkpoint_sha256']=H(column.checkpoint.read_bytes());persist()
 assert H(day1.read_bytes())==day1_hash
 direct=images(hot.checkpoint,h.CHECKPOINT_FILES);restored=images(cold.checkpoint,h.CHECKPOINT_FILES);assert direct==restored
 assert (bundle/'BUILD.json').read_bytes()==before
 r.update(complete=True,own_day1_day2_complete_native_exact=True,all_complete_native_members={k:dict(bytes=len(v),sha256=H(v))for k,v in direct.items()},initial_input_and_build_unchanged=True,canonical_admitted=False,MACRO_INTEGRATED_READY=False)
 persist();print('CURRENT_NAMED_SWMACRO0_NATIVE_DISCARD_RETRY_AND_COLD_PASS',a.profile)

def main():
 p=argparse.ArgumentParser();p.add_argument('--profile',choices=('grass','hupsel','saltfarm'),required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--reference',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--child',action='store_true');a=p.parse_args()
 if a.child:return child(a)
 out=a.output.resolve();out.parent.mkdir(parents=True,exist_ok=True);start=time.perf_counter();args=[sys.executable,'-B',__file__,*sys.argv[1:],'--child'];process=subprocess.Popen(args,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=os.name!='nt');censored=False
 try:stdout,stderr=process.communicate(timeout=20)
 except subprocess.TimeoutExpired:
  censored=True
  if os.name=='nt':subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True,check=False)
  else:
   import signal
   os.killpg(process.pid,signal.SIGKILL)
  stdout,stderr=process.communicate(timeout=10)
 out.with_suffix('.stdout').write_bytes(stdout);out.with_suffix('.stderr').write_bytes(stderr)
 record=dict(command=args,returncode=process.returncode,wall_seconds=time.perf_counter()-start,native_limit_seconds=20,censored=censored,compiler_calls=0,stdout_sha256=H(stdout),stderr_sha256=H(stderr),scope='Actual public native transactions; entire child route capped20seconds, including validation. Censored/failed output is not PASS.')
 out.with_suffix('.observer.json').write_text(json.dumps(record,indent=2)+'\n');print(stdout.decode(errors='replace'));assert not censored and process.returncode==0,stderr.decode(errors='replace')
if __name__=='__main__':main()
