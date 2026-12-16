"""One new original warm callback compile/link per same-compiler local context."""
import argparse,json,os,shutil,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
CONTRACT='tests/nomacro_science98/PROSPECTIVE_ORIGINAL_WARM_CALLBACK98_V1.json'
def build(original,water,e08,out,opt):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');assert out.is_dir() and not any(out.iterdir());c=json.loads((R/CONTRACT).read_bytes());a97=RetainedArchive(c['strict_water97']);c97=json.loads(git('show','HEAD:tests/nomacro_science97/PROSPECTIVE_STRICT_WATER_PREFIX97_V1.json'));a95=RetainedArchive(c97['original95_custody'])
 p96=dict(data='8adc9566a6df72667dde970b5bbfa309e551d2ca',path='integration/nomacro-science96/RAW/SCIENCE96_LOCAL_ACTUAL_WATER_CONSERVATIVE_CORRECTION_V1.zip',sha256='677b5e3e0ad4fc6374a7451063f143156cfea7e06664d4d53081b9abab47b46c');a96=RetainedArchive(p96)
 b95=json.loads((original/'BUILD95.json').read_bytes());b97=json.loads((water/'BUILD_EXECUTION97.json').read_bytes());b96=json.loads((e08/'BUILD96.json').read_bytes());assert (original/'BUILD95.json').read_bytes()==a95.read('builds/local-'+opt+'/BUILD95.json') and (water/'BUILD_EXECUTION97.json').read_bytes()==a97.read('local-'+opt+'/BUILD_EXECUTION97.json') and (e08/'BUILD96.json').read_bytes()==a96.read('local-'+opt+'/BUILD96.json')
 assert b95['effective_optimization']==b97['optimization']==b96['optimization']==opt and b97['actual_source']==c['water_policy_source']
 fc=Path(shutil.which('gfortran')).resolve();version=subprocess.check_output([str(fc),'--version'],text=True);assert all(b['compiler_sha256']==H(fc.read_bytes()) and b['compiler_version']==version for b in [b95,b97,b96])
 verified={}
 for name,sha in {**b95['compiled_objects'],**b95['modules']}.items():
  body=(original/name).read_bytes();assert H(body)==sha and body==a95.read('builds/local-'+opt+'/'+name);verified['original95/'+name]=sha
 lib=original/'build/ttutil-obj/libttutil.a';assert lib.read_bytes()==a95.read('builds/local-'+opt+'/build/ttutil-obj/libttutil.a');verified['original95/build/ttutil-obj/libttutil.a']=H(lib.read_bytes())
 head=water/'headcalc97.o';assert head.read_bytes()==a97.read('local-'+opt+'/headcalc97.o') and (water/'headcalc97.f90').read_bytes()==a97.read('local-'+opt+'/headcalc97.f90');verified['strict97/headcalc97.o']=H(head.read_bytes())
 physical=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90'];energy_objects=[]
 for path in physical:
  raw=git('show','HEAD:'+path);assert raw==git('show','20ceb67b57c3a37603d55e86490bfce40c3b9fd2:'+path) and H(raw)==b96['source_sha256'][path]
  name=Path(path).with_suffix('.o').name;p=e08/name;assert H(p.read_bytes())==b96['compiled_objects'][name] and p.read_bytes()==a96.read('local-'+opt+'/'+name);verified['e08/'+name]=H(p.read_bytes());energy_objects.append(p)
 for name,sha in b96['module_sha256'].items():assert H((e08/name).read_bytes())==sha and (e08/name).read_bytes()==a96.read('local-'+opt+'/'+name);verified['e08/'+name]=sha
 source=out/'original_warm_callback98.f90';source.write_bytes(git('show',actor+':tests/nomacro_science98/original_warm_callback98.f90'));runtime={p.name:H(p.read_bytes()) for p in fc.parent.glob('*.dll')};assert 'libgfortran-5.dll' in runtime
 events=[];r=dict(status='BEFORE98_ONE_NEW_CALLBACK_COMPILE',actual_source=actor,optimization=opt,compiler=str(fc),compiler_sha256=H(fc.read_bytes()),compiler_version=version,current_runtime_DLL_sha256=runtime,old_providers=dict(original95_source=b95['actual_source'],strict97_source=b97['actual_source'],E08_source=b96['actual_source']),retained_provider_products_actually_verified=verified,all_provider_products_exact_actual_Git_bytes=True,current_compiler_hash_and_version_exact_to_all_three_local_providers=True,all_three_E08_physical_sources_literal_to_qualified92=True,cross_host_archival_ABI_reuse=False,new_callback_source_sha256=H(source.read_bytes()),actual_compiles=0,actual_links=0,actual_model_processes=0,events=events,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def persist():(out/'BUILD_EXECUTION98.json').write_text(json.dumps(r,indent=2)+'\n')
 def command(cmd,cwd,timeout=60,env=None):
  start=time.monotonic();q=subprocess.run(list(map(str,cmd)),cwd=cwd,capture_output=True,timeout=timeout,env=env);label='command'+str(len(events));(out/(label+'.stdout')).write_bytes(q.stdout);(out/(label+'.stderr')).write_bytes(q.stderr);events.append(dict(argv=list(map(str,cmd)),cwd=str(cwd),returncode=q.returncode,seconds=time.monotonic()-start,stdout=label+'.stdout',stderr=label+'.stderr'));persist();return q
 persist();obj=out/'original_warm_callback98.o';flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];r['actual_compiles']=1
 q=command([fc,*flags,'-I',original/'build/swap-obj','-I',original/'build/ttutil-obj','-I',e08,'-c',source,'-o',obj],out)
 if q.returncode:r['status']='CALLBACK98_COMPILE_REFUSAL_PRESERVED_NO_MODEL';persist();raise AssertionError(q.stderr.decode(errors='replace')[-3000:])
 objects=[p for p in sorted((original/'build/swap-obj').glob('*.o')) if p.name!='headcalc.o'];assert len(objects)==62;r.update(actual_links=1,actual_linked_reused_original_swap_objects={p.name:H(p.read_bytes()) for p in objects},actual_linked_reused_strict_headcalc_sha256=H(head.read_bytes()),actual_linked_reused_E08_objects={p.name:H(p.read_bytes()) for p in energy_objects},unused_original_and96_program_observer_objects_not_linked=True)
 exe=out/'original98-corrected-prefix.exe';q=command([fc,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',exe,*objects,head,obj,*energy_objects,lib],out)
 if q.returncode:r['status']='CALLBACK98_LINK_REFUSAL_PRESERVED_NO_MODEL';persist();raise AssertionError(q.stderr.decode(errors='replace')[-3000:])
 results=out/'results';results.mkdir();inputs=[n for n in a95.manifest['files'] if n.startswith('prepared/cases-v5/case1/')];assert len(inputs)==10
 for name in inputs:(results/Path(name).name).write_bytes(a95.read(name))
 sys.path.insert(0,str(R/'app/hybrid_water'));from experimental_project import switches
 selectors=switches((results/'swap.swp').read_text(encoding='cp1252'));assert all(selectors[k]==v for k,v in dict(SWTILL=0,SWMACRO=0,SWBOTB=6,SWDRA=0,SWFROST=0,SWSNOW=0,SWSOLU=0,SWHEA=1,SWCALT=2).items())
 r.update(status='BEFORE98_BOUNDED_ORIGINAL_CORRECTED_CALLBACK_PROCESS',executable_sha256=H(exe.read_bytes()),input_inventory={p.name:H(p.read_bytes()) for p in results.iterdir()},actual_model_processes=1);persist()
 try:q=command([exe,'./swap.swp'],results,timeout=c['runtime_timeout_seconds_per_process'])
 except subprocess.TimeoutExpired:r['status']='ORIGINAL98_TIMEOUT_CENSORED_NOT_QUALIFIED';persist();raise
 if q.returncode!=98 or not (results/'PREFIX98_END.txt').is_file():r['status']='ORIGINAL98_CALLBACK_REFUSAL_PRESERVED_NOT_QUALIFIED';persist();raise AssertionError((q.returncode,q.stderr.decode(errors='replace')[-2000:]))
 marker=(results/'PREFIX98_END.txt').read_text().splitlines();assert marker[0]=='TEN_CORRECTED_CALLBACK_PREFIX_ONLY_FULL_CLI_CENSORED' and list(map(int,marker[1].split()))==[10,12,11,1]
 assert len(list(results.glob('e08-request98-*.bin')))==len(list(results.glob('e08-result98-*.bin')))==10
 assert (results/'late98_BEFORE.bin').read_bytes()==(results/'late98_AFTER_BAD.bin').read_bytes()==(results/'late98_AFTER_RETRY.bin').read_bytes()
 assert (results/'late98_VALID_CANDIDATE.bin').read_bytes()==(results/'late98_RETRY_CANDIDATE.bin').read_bytes()==(results/'e08-result98-004.bin').read_bytes()
 for name,sha in verified.items():
  prefix,path=name.split('/',1);provider={'original95':original,'strict97':water,'e08':e08}[prefix];assert H((provider/path).read_bytes())==sha
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');r.update(status='BOUNDED98_ORIGINAL_CONSERVATIVE_CALLBACK_AND_LATE_REFUSAL_RETRY_EXECUTED_INDEPENDENT_BALANCE_READ_PENDING',accepted_corrected_callbacks=10,actual_original_thermal_calls=10,actual_E08_trial_calls=12,actual_E08_positive_calls=11,actual_real_E08_water_refusals=1,declared_public_thermal_and_observed_water_images_exact_after_refusal_and_retry=True,valid_candidate_and_direct_retry_all_result_bytes_exact=True,all_reused_provider_bytes_unchanged_after_use=True,original_full_CLI_period_censored=True,new_calendar_days_completed=0,original_unchanged95_periods_reexecuted=0,result_files={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in results.iterdir()});persist();print(json.dumps({k:r[k] for k in ['status','actual_source','optimization','actual_compiles','actual_links','actual_model_processes','accepted_corrected_callbacks','actual_E08_trial_calls','actual_real_E08_water_refusals']}))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for name in ['original','water','e08','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.original,a.water,a.e08,a.output,a.opt)
