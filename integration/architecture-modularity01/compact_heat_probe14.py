"""Link real original owners; measure actual module storage and dirty-worker reuse."""
import argparse,hashlib,json,os,shutil,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for name in('provider','bundle','case','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--expect-context-gap',action='store_true');p.add_argument('--population',type=int,default=0);a=p.parse_args();a.output.mkdir();sys.path.insert(0,str(R/'app/hybrid_water'))
 from daily_coupling import validate_bundle
 from experimental_project import load
 project=load(a.case,original_output=True);meta,_=validate_bundle(a.bundle,a.provider,project);flags=meta['identity']['donor_flags'];j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),BUILD_sha256=H(a.bundle/'BUILD.json'),events=[],module_providers={},scope='Original thermal module on actual coupled original state. Three manufactured nearby temperature profiles test process-only order/dirty-workspace isolation. Population measures thermal state allocation; no population water/model throughput or thread-safety claim.')
 def save():(a.output/'PROBE14.json').write_text(json.dumps(j,indent=2)+'\n')
 def command(label,argv):
  tick=time.monotonic()
  with(a.output/(label+'.stdout')).open('wb')as so,(a.output/(label+'.stderr')).open('wb')as se:
   q=subprocess.Popen(list(map(str,argv)),cwd=a.output,stdout=so,stderr=se)
   try:q.wait(timeout=max(0,20-(time.monotonic()-tick)));censored=False
   except subprocess.TimeoutExpired:q.kill();q.wait();censored=True
  row=dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,censored=censored,seconds=time.monotonic()-tick,limit_seconds=20,deadline_includes_process_creation=True);j['events'].append(row);save();assert row['returncode']==0 and not censored and row['seconds']<=20,label
 save()
 try:
  # Stage one intended provider per module. Generated bundle modules override
  # their original donor preimages; no conflicting search directories remain.
  for directory in(a.provider/'build/ttutil-obj',a.provider/'build/swap-obj',a.bundle):
   for path in directory.glob('*.mod'):
    target=a.output/path.name;shutil.copyfile(path,target);j['module_providers'][path.name]=dict(path=str(path),sha256=H(path))
  common=['gfortran',*flags,'-I'+str(a.output),'-J'+str(a.output)]
  inv=json.loads((a.bundle/'PRIVATE_PROCESS_INVENTORY10.json').read_bytes());fields=next(x['fields']for x in inv['owners']if x['module']=='MOD_SoilTemperature');reference='type::full_thermal_reference14_t\n'+'\n'.join(f['declaration']for f in fields)+'\nend type';source=(D/'compact_heat_probe14.f90').read_text();assert source.count('! FULL_REFERENCE_DECLARATION14')==1;(a.output/'observer.f90').write_text(source.replace('! FULL_REFERENCE_DECLARATION14',reference))
  command('observer',[*common,'-c','observer.f90']);command('rss',['gcc','-O2','-c',D/'compact_rss14.c','-o',a.output/'rss.o'])
  source=(a.bundle/'swap_main.f90').read_text(encoding='cp1252');anchor='use hybrid_day_window, only: return_at_day_end';assert source.count(anchor)==1;source=source.replace(anchor,'use compact_heat_probe14,only:compact_observe14\n'+anchor);anchor='      call swap(iCaller, iTask, tstart_in, tend_in)';assert source.count(anchor)==1;source=source.replace(anchor,anchor+'\n      call compact_observe14(window)');(a.output/'swap_main.f90').write_text(source,encoding='cp1252');command('main',[*common,'-c','swap_main.f90'])
  original=sorted((a.provider/'build/swap-obj').glob('*.o'));replacements={x.name:x for x in a.bundle.glob('*.o')};replacements['swap_main.o']=a.output/'swap_main.o';objects=[replacements.get(x.name,x)for x in original];objects +=[x for name,x in replacements.items()if name not in{x.name for x in original}];exe=a.output/('probe14.exe'if os.name=='nt'else'probe14');command('link',['gfortran',*objects,a.output/'observer.o',a.output/'rss.o',a.provider/'build/ttutil-obj/libttutil.a',*(['-lpsapi']if os.name=='nt'else[]),'-o',exe]);j['executable_sha256']=H(exe);save()
  run=a.output/'run';shutil.copytree(a.case,run);payload='1 -1\n2 -1\n3 -1\n0 -1\n';env={**os.environ,'COMPACT_EXPECT_CONTEXT_GAP14':'1'if a.expect_context_gap else'0','COMPACT_POPULATION14':str(a.population)};tick=time.monotonic()
  with(a.output/'native.stdout').open('wb')as so,(a.output/'native.stderr').open('wb')as se:
   q=subprocess.Popen([str(exe)],cwd=run,stdin=subprocess.PIPE,stdout=so,stderr=se,env=env)
   try:q.communicate(payload.encode(),timeout=max(0,20-(time.monotonic()-tick)));censored=False
   except subprocess.TimeoutExpired:q.kill();q.communicate();censored=True
  j['native']=dict(returncode=q.returncode,censored=censored,seconds=time.monotonic()-tick,limit_seconds=20,deadline_includes_process_creation=True);save();assert q.returncode==100 and not censored and j['native']['seconds']<=20
  text=(a.output/'native.stdout').read_text(errors='replace');assert 'COMPACT14_REAL_MODULE_REORDER_DIRTY_WORKSPACE_ROLLBACK_PASS'in text;j['observations']=[s.strip()for s in text.splitlines()if s.strip().startswith('COMPACT14_')];j['status']='KNOWN_CONTEXT_BINDING_GAP_REPRODUCED_NOT_QUALIFIED'if a.expect_context_gap else'ACTUAL_ORIGINAL_MODULE_CONTEXT_DIRTY_WORKSPACE_REORDER_ROLLBACK_AND_MEMORY_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
