"""Selected genuine seasonal owner refusal, exact rollback/retry and read-only root receipts."""
import argparse,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--origin',type=Path,required=True);p.add_argument('--day',type=int,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir();sys.path.insert(0,str(R/'app/hybrid_water'));from macro_season13 import verify_bundle
 meta,_=verify_bundle(a.bundle);prior=meta['build'];compiler=prior['compile'][0]['command']['argv'][0];j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),BUILD_source=prior['source_head'],origin_sha256=H(a.origin),day=a.day,events=[],scope='Diagnostic source-bound strict one-Newton refusal, full committed native rollback, immediate ordinary-policy smaller retry and independent direct; no default-budget failure or full-day speed claim')
 def save():(out/'REPORT13.json').write_text(json.dumps(j,indent=2)+'\n')
 def run(label,argv,limit=20):
  started=time.monotonic();q=subprocess.Popen(list(map(str,argv)),cwd=out,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={**os.environ,'PATH':str(Path(compiler).parent)+os.pathsep+os.environ.get('PATH','')})
  try:stdout,stderr=q.communicate(timeout=max(0,limit-(time.monotonic()-started)));censored=False
  except subprocess.TimeoutExpired:q.kill();stdout,stderr=q.communicate();censored=True
  row=dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,censored=censored,seconds=time.monotonic()-started,limit_seconds=limit);j['events'].append(row);(out/(label+'.stdout')).write_bytes(stdout);(out/(label+'.stderr')).write_bytes(stderr);save()
  assert q.returncode==0 and not censored and row['seconds']<=limit,(label,row,stderr[-2000:]);return stdout.decode(errors='replace')
 save()
 try:
  source=R/'app/hybrid_water/macro_season13.f90';assert H(source)==next(x['source_sha256'] for x in prior['compile'] if x['source']=='app/hybrid_water/macro_season13.f90');text=source.read_text();j['original_main_sha256']=H(source)
  def change(old,new):
   nonlocal text
   assert text.count(old)==1,old;text=text.replace(old,new)
  change('type(fmr_production_application_config_t)::config','type(fmr_production_application_config_t)::config,normal')
  change('character(64)::word','character(64)::word,mode')
  change(" call require(t0==anint(t0).and.target==t0+1d0.and.target<=sources%last_day(),'one predeclared original day')", " call require(target>t0.and.target<=floor(t0)+1d0.and.target<=sources%last_day(),'explicit diagnostic source interval')\n call get_command_argument(6,mode)\n normal=config\n if(trim(mode)=='reject')then\n  config%tiles(1)%parameters%max_iterations=1;config%numerical%transaction%max_retries=0\n endif")
  anchor=' limit=ceiling((target-t0)/config%tiles(1)%parameters%min_step_duration)+1'
  change(anchor,""" if(trim(mode)=='reject')then
  call app%run_standalone_with_forcing(t0,min(until,t0+.002d0),[forcing],results,s)
  call require(s/=0.and.allocated(results),'strict authentic seasonal nonlinear trial refuses')
  call require(size(results)==1,'one actual refused seasonal column')
  call require(results(1)%solver_headcalc_calls>0.and..not.results(1)%committed,'actual seasonal process work before refusal')
  call require(.not.allocated(results(1)%accepted_water_flux_substeps),'no accepted flux publication after refusal')
  print *,'SEASON12_REJECTION_WORK',results(1)%solver_headcalc_calls,results(1)%solver_rejections
  call app%copy_committed_for_crop(1,owner,s);call require(s==0,'complete retained seasonal owner')
  call publish(trim(output)//'-rejected.bin')
  call app%close(s);call require(s==0,'close strict seasonal trial')
  config=normal
  call app%initialize(config,s,[owner]);call require(s==0,'immediate normal-policy retry from retained owner')
 endif
 dt=.001d0
"""+anchor)
  change('    c(7)=h*sum(a%subsurface_source-a%root_sink-a%drainage_sink)',"""    print *,'SEASON12_ACCEPTED_ROOT',a%t0,a%t1,h*sum(a%root_sink),forcing%substep_root%request%rooted_nodes,forcing%root_potential_transpiration
    c(7)=h*sum(a%subsurface_source-a%root_sink-a%drainage_sink)""")
  generated=out/'seasonal_probe.f90';generated.write_text(text);j['generated_main_sha256']=H(generated)
  flags=[x for x in prior['flags'] if not x.startswith(('-I','-J'))]+['-I'+str(out),'-J'+str(out)]
  flags += ['-I'+str(p) for p in dict.fromkeys(Path(x['object']).parent for x in reversed(prior['compile']))]
  objects=[]
  for row in prior['compile']:
   assert H(R/row['source'])==row['source_sha256'];assert H(row['object'])==row['object_sha256']
   if row['source']!='app/hybrid_water/macro_season13.f90':objects.append(Path(row['object']))
  run('compile',[compiler,*flags,'-c',generated,'-o',out/'main.o']);objects.append(out/'main.o');exe=out/'seasonal_probe.exe';rsp=out/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in [*flags,*objects,'-o',exe]));run('link',[compiler,'@'+str(rsp)]);j['executable_sha256']=H(exe)
  def native(label,origin,end,mode):return run(label,[exe,a.bundle/'input/native-input',origin,out/(label+'.bin'),meta['project']['material_id'],format(end,'.17g'),mode])
  end=a.day+.001;direct=native('direct',a.origin,end,'direct');retry=native('retry',a.origin,end,'reject')
  assert H(a.origin)==j['origin_sha256'];assert (out/'retry.bin-rejected.bin').read_bytes()==(out/'retry.bin-initial.bin').read_bytes()==a.origin.read_bytes();assert (out/'retry.bin').read_bytes()==(out/'direct.bin').read_bytes()
  hot=native('two-half',a.origin,a.day+.002,'direct');cold=native('cold-half',out/'direct.bin',a.day+.002,'direct');assert (out/'two-half.bin').read_bytes()==(out/'cold-half.bin').read_bytes()
  import re
  markers=re.findall(r'SEASON12_REJECTION_WORK\s+(\d+)\s+(\d+)',retry);assert len(markers)==1 and int(markers[0][0])>0
  roots=[list(map(float,line.split()[1:])) for line in direct.splitlines() if line.split() and line.split()[0]=='SEASON12_ACCEPTED_ROOT'];assert roots and all(x[2]>=0 for x in roots)
  j.update(status='ACTUAL_SEASONAL_MACRO_PROCESS_REFUSAL_FULL_ROLLBACK_INDEPENDENT_RETRY_AND_COLD_PASS',full_rollback_native_exact=True,retry_independent_direct_native_exact=True,two_half_own_cold_native_exact=True,rejection_headcalc_calls=int(markers[0][0]),rejection_solver_rejections=int(markers[0][1]),accepted_root_amount_cm=sum(x[2]for x in roots),accepted_root_receipts=roots)
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],flush=True)
if __name__=='__main__':main()
