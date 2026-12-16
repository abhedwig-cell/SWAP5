"""One changed callback per optimization, retained exact same-compiler original products."""
import argparse,json,os,shutil,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science100.common100 import identity_guard,reuse_controls,input_text

def build(out,opt):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and out.is_dir() and not any(out.iterdir());c=json.loads((R/'tests/nomacro_science101/PROSPECTIVE_PRESCRIBED_HEAT101_V1.json').read_bytes());a95=RetainedArchive(c['original95']);a99=RetainedArchive(c['local99'])
 c97=json.loads(git('show','HEAD:tests/nomacro_science99/PROSPECTIVE_FULL_WARM99_V1.json'));a97=RetainedArchive(c97['strict_water97']);a96=RetainedArchive(dict(data='8adc9566a6df72667dde970b5bbfa309e551d2ca',path='integration/nomacro-science96/RAW/SCIENCE96_LOCAL_ACTUAL_WATER_CONSERVATIVE_CORRECTION_V1.zip',sha256='677b5e3e0ad4fc6374a7451063f143156cfea7e06664d4d53081b9abab47b46c'))
 b99=json.loads(a99.read('local-'+opt+'/BUILD_EXECUTION99.json'));fc=Path(shutil.which('gfortran')).resolve();version=subprocess.check_output([str(fc),'--version'],text=True);runtime={p.name:H(p.read_bytes()) for p in fc.parent.glob('*.dll')};current=dict(compiler=str(fc),compiler_sha256=H(fc.read_bytes()),compiler_version=version,runtime_sha256=runtime)
 identity_guard(b99,opt,current,c['local99']['actual_source']);ctrl=reuse_controls(b99,opt,current,c['local99']['actual_source']);b95=json.loads(a95.read('builds/local-'+opt+'/BUILD95.json'));b97=json.loads(a97.read('local-'+opt+'/BUILD_EXECUTION97.json'));b96=json.loads(a96.read('local-'+opt+'/BUILD96.json'))
 for b in [b95,b97,b96]:assert b['compiler_sha256']==current['compiler_sha256'] and b['compiler_version']==version
 providers=out/'providers';providers.mkdir();retained={}
 def materialize(archive,logical,target,expected):
  raw=archive.read(logical);assert H(raw)==expected;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);retained[target.relative_to(out).as_posix()]=dict(custody=archive.pin,logical_member=logical,bytes=len(raw),sha256=H(raw));return target
 original=providers/'original95'
 for name,sha in {**b95['compiled_objects'],**b95['modules']}.items():
  if name.startswith('build/swap-obj/') or name.startswith('build/ttutil-obj/'):materialize(a95,'builds/local-'+opt+'/'+name,original/name,sha)
 libraw=a95.read('builds/local-'+opt+'/build/ttutil-obj/libttutil.a');lib=materialize(a95,'builds/local-'+opt+'/build/ttutil-obj/libttutil.a',original/'build/ttutil-obj/libttutil.a',H(libraw))
 headraw=a97.read('local-'+opt+'/headcalc97.o');head=materialize(a97,'local-'+opt+'/headcalc97.o',providers/'strict97/headcalc97.o',H(headraw));energy=[]
 for path in c['unchanged_sources']:
  body=git('show','HEAD:'+path);assert body==git('show','20ceb67b57c3a37603d55e86490bfce40c3b9fd2:'+path) and H(body)==b96['source_sha256'][path];name=Path(path).with_suffix('.o').name;energy.append(materialize(a96,'local-'+opt+'/'+name,providers/'E08'/name,b96['compiled_objects'][name]))
 for name,sha in b96['module_sha256'].items():materialize(a96,'local-'+opt+'/'+name,providers/'E08'/name,sha)
 return execute(out,opt,actor,c,a95,fc,current,ctrl,retained,original,head,energy,providers)

def execute(out,opt,actor,c,a95,fc,current,ctrl,retained,original,head,energy,providers,native_identity=None):
 runtime=current['runtime_sha256'];version=current['compiler_version'];lib=original/'build/ttutil-obj/libttutil.a'
 source=out/'original_heat_callback101.f90';source.write_bytes(git('show',actor+':tests/nomacro_science101/original_heat_callback101.f90'));events=[]
 b=dict(status='BEFORE101_CHANGED_CALLBACK_COMPILE',actual_source=actor,optimization=opt,compiler=str(fc),compiler_sha256=current['compiler_sha256'],compiler_version=version,current_runtime_sha256=runtime,qualified99_compiler_runtime_identity_exact=True,reuse_descriptor_controls_refused=ctrl,materialized_original_product_locators=retained,all_reused_products_exact_actual_Git_bytes=True,new_callback_sha256=H(source.read_bytes()),actual_compiles=0,actual_links=0,actual_model_processes=0,events=events,profiles=[],native_original_product_identity=native_identity,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'BUILD101.json').write_text(json.dumps(b,indent=2)+'\n')
 def command(cmd,cwd,timeout=60):
  label='command'+str(len(events));event=dict(argv=list(map(str,cmd)),cwd=str(cwd),status='BEFORE_PROCESS');events.append(event);save();start=time.monotonic()
  try:q=subprocess.run(event['argv'],cwd=cwd,capture_output=True,timeout=timeout,env={**os.environ,'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'})
  except subprocess.TimeoutExpired as e:
   (out/(label+'.stdout')).write_bytes(e.stdout or b'');(out/(label+'.stderr')).write_bytes(e.stderr or b'');event.update(status='TIMEOUT_CENSORED_NOT_QUALIFIED',returncode=None);save();raise
  (out/(label+'.stdout')).write_bytes(q.stdout);(out/(label+'.stderr')).write_bytes(q.stderr);event.update(returncode=q.returncode,seconds=time.monotonic()-start,stdout=label+'.stdout',stderr=label+'.stderr',status='PROCESS_RETURNED');save();return q
 save();obj=out/'original_heat_callback101.o';flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];b['actual_compiles']=1
 q=command([fc,*flags,'-I',original/'build/swap-obj','-I',original/'build/ttutil-obj','-I',providers/'E08','-c',source,'-o',obj],out);assert q.returncode==0,q.stderr.decode(errors='replace')[-3000:]
 objects=[p for p in sorted((original/'build/swap-obj').glob('*.o')) if p.name!='headcalc.o'];assert len(objects)==62;exe=out/'original101-prescribed-heat.exe';b['actual_links']=1
 q=command([fc,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',exe,*objects,head,obj,*energy,lib],out);assert q.returncode==0,q.stderr.decode(errors='replace')[-3000:];b['executable_sha256']=H(exe.read_bytes())
 sys.path.insert(0,str(R/'app/hybrid_water'));from experimental_project import switches
 results=out/'results';results.mkdir();inputs=[n for n in a95.manifest['files'] if n.startswith('prepared/cases-v5/case1/')];assert len(inputs)==10
 for sign in [1,-1]:
  profile=results/('heat-in' if sign==1 else 'heat-out');profile.mkdir();row=dict(top_prescribed_flux_W_m2=sign,label=profile.name,cases=[]);b['profiles'].append(row);save()
  for route in ['full-two-day','hot-day1','cold-day2']:
   target=profile/route;target.mkdir()
   for logical in inputs:(target/Path(logical).name).write_bytes(a95.read(logical))
   swp=target/'swap.swp';text=input_text(swp.read_bytes(),route);swp.write_text(text,encoding='cp1252')
   heat=target/'zero95.tgs';heat.write_text('* Explicit manufactured prescribed top heat flux, W/m2; not historical field calibration\n DATET TGTOP\n'+''.join(' 2002-05-'+str(day).zfill(2)+' '+str(sign)+'.0\n' for day in [9,10,11])+'* End of table\n',encoding='cp1252')
   if route=='cold-day2':(target/'restart.end').write_bytes((profile/'hot-day1/result.end').read_bytes())
   sel=switches(text);assert all(sel[k]==v for k,v in dict(SWTILL=0,SWMACRO=0,SWBOTB=6,SWDRA=0,SWFROST=0,SWSNOW=0,SWSOLU=0,SWHEA=1,SWCALT=2).items())
   case=dict(route=route,input_inventory={p.name:H(p.read_bytes()) for p in target.iterdir()},status='BEFORE101_MODEL');row['cases'].append(case);b['actual_model_processes']+=1;save();q=command([exe,'./swap.swp'],target,timeout=30)
   case.update(returncode=q.returncode,swap_ok=(target/'swap.ok').is_file(),swap_error_bytes=(target/'swap.err').stat().st_size if (target/'swap.err').exists() else 0);save();assert q.returncode==100 and case['swap_ok'] and case['swap_error_bytes']==0,(route,q.returncode,q.stderr.decode(errors='replace')[-2000:])
   lines=(target/'COUNTS101.txt').read_text().splitlines();assert lines[0]=='FULL_PERIOD_COUNTS_NOT_A_COMPLETION_CLAIM';count,trials,positive,water,heat=map(int,lines[1].split());assert 10<count<=512 and (trials,positive,water,heat)==(count+3,count+1,1,1)
   assert all((target/n).read_bytes()==(target/'late101_BEFORE.bin').read_bytes() for n in ['late101_AFTER_BAD.bin','late101_AFTER_HEAT_BAD.bin','late101_AFTER_RETRY.bin'])
   assert (target/'late101_VALID_CANDIDATE.bin').read_bytes()==(target/'late101_RETRY_CANDIDATE.bin').read_bytes()==(target/'e08-result101-004.bin').read_bytes()
   case.update(status='NORMAL_ORIGINAL_CLI_COMPLETION_INDEPENDENT_BALANCE_READ_PENDING',accepted_callbacks=count,actual_E08_trials=trials,actual_E08_positive=positive,real_water_refusals=1,real_heat_refusals=1,completed_calendar_days=2 if route=='full-two-day' else 1,censored=False,result_files={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in target.iterdir()});save()
 for name,row in retained.items():assert H((out/name).read_bytes())==row['sha256']
 assert git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain');b.update(status='ORIGINAL101_PRESCRIBED_HEAT_FULL_AND_NATIVE_COLD_EXECUTED_INDEPENDENT_ENERGY_READ_PENDING',accepted_callbacks=sum(x['accepted_callbacks'] for p in b['profiles'] for x in p['cases']),actual_E08_trials=sum(x['actual_E08_trials'] for p in b['profiles'] for x in p['cases']),actual_E08_positive=sum(x['actual_E08_positive'] for p in b['profiles'] for x in p['cases']),real_water_refusals=6,real_heat_refusals=6,completed_calendar_days=8,normal_original_CLI_periods_completed=6,censored=False);save();print(json.dumps({k:b[k] for k in ['status','actual_source','optimization','actual_compiles','actual_links','actual_model_processes','accepted_callbacks','real_water_refusals','real_heat_refusals']}))
 return b
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.output.resolve(),a.opt)
