"""Instrument literal public callback and real E08 exports; retain original opcodes."""
import argparse,json,pathlib,shutil,subprocess,sys,time,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git

def build(standard,out,opt):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');assert out.is_dir() and not any(out.iterdir())
 meta=json.loads((standard/'BUILD.json').read_bytes());record=dict(status='BEFORE_PUBLIC102_PROBE_BUILD',actual_source=actor,standard_compile_source=meta['actual_source'],standard_BUILD_sha256=H((standard/'BUILD.json').read_bytes()),optimization=opt,actual_compiles=0,actual_links=0,objcopy_processes=0,model_executions=0,events=[],whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'BUILD_PROBE102.json').write_text(json.dumps(record,indent=2)+'\n')
 def command(cmd):
  event=dict(argv=list(map(str,cmd)),status='BEFORE_PROCESS');record['events'].append(event);save();start=time.monotonic();p=subprocess.run(event['argv'],cwd=out,capture_output=True,timeout=60);label='probe-command'+str(len(record['events']));(out/(label+'.stdout')).write_bytes(p.stdout);(out/(label+'.stderr')).write_bytes(p.stderr);event.update(returncode=p.returncode,seconds=time.monotonic()-start,stdout=label+'.stdout',stderr=label+'.stderr');save();assert p.returncode==0,(event['argv'][0],p.returncode,p.stderr.decode(errors='replace')[-1000:]);return p
 save()
 try:
  bundle=out/'bundle';bundle.mkdir()
  for p in standard.iterdir():
   if p.is_file():shutil.copyfile(p,bundle/p.name)
  public=(R/'app/soil_energy08/original_temperature.f90').read_bytes();assert H(public)==meta['sources']['app/soil_energy08/original_temperature.f90']
  anchor=b'\n! Stable original entry.';assert public.count(anchor)==1;prefix,tail=public.split(anchor,1);assert prefix+anchor+tail==public;body=prefix if prefix.endswith(b'\n') else prefix+b'\n'
  module=out/'public_temperature_module102.f90';module.write_bytes(body)
  probe=out/'callback_probe102.f90';probe.write_bytes((R/'tests/nomacro_science102/callback_probe.f90').read_bytes())
  compile_cmd=meta['commands'][0];fc=compile_cmd[0];assert H(pathlib.Path(fc).read_bytes())==meta['compiler_sha256']
  include=[]
  for i,x in enumerate(compile_cmd):
   if x=='-I':include.extend(['-I',compile_cmd[i+1]])
  flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all']
  for source in [module,probe]:record['actual_compiles']+=1;command([fc,*flags,'-I',str(out),'-I',str(standard),*include,'-J',str(out),'-c',str(source)])
  objcopy=pathlib.Path(shutil.which('objcopy'));record['objcopy_sha256']=H(objcopy.read_bytes());old=standard/'mod_soil_energy08.o';oldsha=H(old.read_bytes());real=out/'real_energy08_102.o';export=out/'probe_exports102.o'
  for source,target,rename in [(old,real,'__mod_soil_energy08_MOD_trial_soil_energy08=real_trial102_'),(out/'callback_probe102.o',export,'__mod_science102_probe_MOD_intercept102=__mod_soil_energy08_MOD_trial_soil_energy08')]:record['objcopy_processes']+=1;command([objcopy,'--redefine-sym',rename,source,target])
  for label,obj in [('before',old),('after',real)]:record['objcopy_processes']+=1;command([objcopy,'--dump-section','.text='+str(out/('E08_TEXT_'+label+'.bin')),obj,out/('inspection-'+label+'.o')])
  assert oldsha==H(old.read_bytes()) and (out/'E08_TEXT_before.bin').read_bytes()==(out/'E08_TEXT_after.bin').read_bytes()
  record['literal_real_E08_text_section_sha256']=H((out/'E08_TEXT_before.bin').read_bytes());record['E08_export_rename_only_text_opcodes_exact']=True;record['E14_literal_module_prefix_sha256']=H(body);record['public_module_source_sha256']=H(public);record['original_E08_object_sha256']=oldsha;record['renamed_E08_object_sha256']=H(real.read_bytes())
  link=list(meta['commands'][-1]);assert link[link.index('-o')+1]==str(standard/('energy08-donor.exe' if sys.platform=='win32' else 'energy08-donor'))
  link[link.index('-o')+1]=str(bundle/('energy08-donor.exe' if sys.platform=='win32' else 'energy08-donor'))
  replacements={str(standard/'original_temperature.o'):str(out/'public_temperature_module102.o'),str(old):str(real)}
  for original in replacements:assert link.count(original)==1
  link=[replacements.get(x,x) for x in link];link.append(str(export));record['actual_links']+=1;command(link)
  result=dict(meta);result.update(model=meta['model']+'-qualification-probe102',donor_sha256=H(pathlib.Path(link[link.index('-o')+1]).read_bytes()),public_bundle_compile_source=meta['actual_source'],actual_probe_source=actor,qualification_instrumentation_only=True)
  result['probe102']=dict(literal_public_module_prefix_sha256=H(body),callback_source_sha256=H(probe.read_bytes()),real_E08_text_opcodes_exact=True,all_private_original_scratch_qualified=False)
  (bundle/'BUILD.json').write_text(json.dumps(result,indent=2)+'\n');record.update(status='PUBLIC102_REAL_INTERFACE_PROBE_BUILD_COMPLETE_NO_MODELS',probe_bundle=str(bundle));save()
 except BaseException as e:record.update(status='PUBLIC102_PROBE_BUILD_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(out/'ORIGINAL_BUILD_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
 assert git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain')
 print(json.dumps({k:record[k] for k in ['status','actual_compiles','actual_links','objcopy_processes','model_executions']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--standard',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.standard.resolve(),a.output.resolve(),a.opt)
