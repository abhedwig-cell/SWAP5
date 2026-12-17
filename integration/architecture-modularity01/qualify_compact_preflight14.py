"""Qualify the stricter input gate without replaying unchanged original seasons."""
import argparse,hashlib,json,os,re,shutil,subprocess,sys,time,traceback
from dataclasses import replace
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for n in ('provider','case','baseline-build','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--baseline-sha256',required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--build-candidate',action='store_true');a=p.parse_args();a.output.mkdir()
 assert H(a.baseline_build)==a.baseline_sha256;old=json.loads(a.baseline_build.read_bytes())
 sys.path.insert(0,str(R/'app/hybrid_water'))
 import daily_host as host
 from experimental_project import load,inspect
 from compact_module_state14 import require_project
 from private_process_state10 import require_project as full_project
 from implicit_groundwater_state import enabled
 project=load(a.case,original_output=True);j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),baseline_BUILD_sha256=a.baseline_sha256,baseline_policy=old['identity']['private_process_state10']['policy'],negative_controls=[],events=[],scope='Only stricter active-heat/immutable-geometry admission; unchanged emitted Fortran inherits retained seasonal science. Fresh native execution is separately recorded, never inferred.')
 def save():(a.output/'PREFLIGHT14.json').write_text(json.dumps(j,indent=2)+'\n')
 save()
 try:
  require_project(project)
  for name,value,why in [('SWHEA',0,'active SWHEA1'),('SWCALT',0,'SWCALT1 or SWCALT2'),('SWTILL',1,'SWTILL0')]:
   case=a.output/('refuse-'+name);shutil.copytree(a.case,case);control=case/'swap.swp';source=control.read_text(encoding='cp1252');source,count=re.subn(r'(?mi)^(\s*'+name+r'\s*=\s*)[+-]?\d+\b',lambda m:m[1]+str(value),source)
   if name=='SWTILL'and count==0:source+='\nSWTILL = 1\n'
   else:assert count==1
   control.write_text(source,encoding='cp1252')
   # Deliberately malformed internal input descriptor: exercise the owning
   # builder guard even if the outer input parser would already reject it.
   candidate=replace(project,input_directory=str(case))
   full_project(candidate) # The stricter refusal belongs only to compact state.
   target=a.output/('refused-output-'+name);target.mkdir()
   try:host.build(a.provider,target,budget_retry=True,runtime_checkpoint=True,project=candidate,kernel_opt=a.opt,donor_opt=a.opt,source_only=True,private_state_policy='compact-module-state-v1')
   except ValueError as e:assert why in str(e);message=str(e)
   else:raise AssertionError('Unsupported compact input passed '+name)
   assert not list(target.iterdir()),'Refusal must precede all emission/compilation'
   j['negative_controls'].append(dict(selector=name,value=value,message=message,manufactured_invalid_internal_input_descriptor=True,default_full_owner_guard_not_restricted=True,files_emitted=0,compiler_executions=0,model_executions=0));save()
  emitted=a.output/'source-only';emitted.mkdir();retry=project.solute or project.age or enabled(project) or inspect(project.input_directory)['boundary']['SWBOTB']!=1
  source=host.build(a.provider,emitted,budget_retry=retry,runtime_checkpoint=True,project=project,kernel_opt=a.opt,donor_opt=a.opt,source_only=True,private_state_policy='compact-module-state-v1')
  mapping={'generated':'donor_generated','donor_flags':'donor_flags','unchanged_donor_objects':'donor_objects','donor_modules':'donor_modules','ttutil_modules':'ttutil_modules','ttutil_library':'ttutil_library'}
  assert all(source[k]==old['identity'][v]for k,v in mapping.items()),'Changed actual Fortran/provider/flags require scientific requalification'
  j['literal_compile_inputs']={k:source[k]for k in mapping};j['source_only_compiler_executions']=source['compiler_executions'];j['source_only_model_executions']=source['model_executions'];assert source['compiler_executions']==source['model_executions']==0;save()
  if a.build_candidate:
   bundle=a.output/'bundle';argv=[sys.executable,'-B',R/'tools/solute/run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',a.case,'--original-output','--private-state-policy','compact-module-state-v1','--reference-work',a.provider,'--kernel-opt',a.opt,'--donor-opt',a.opt,'--build-only','--output',bundle];tick=time.monotonic()
   with(a.output/'build.stdout').open('wb')as so,(a.output/'build.stderr').open('wb')as se:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=so,stderr=se,timeout=300)
   j['events'].append(dict(label='fresh-public-build',argv=list(map(str,argv)),returncode=q.returncode,seconds=time.monotonic()-tick));save();assert q.returncode==0
   new=json.loads((bundle/'BUILD.json').read_bytes())['identity'];keys=('donor_generated','donor_flags','donor_objects','donor_modules','ttutil_modules','ttutil_library','kernel_sources','kernel_flags','adapter','driver','compiler_sha256','target')
   assert all(new[k]==old['identity'][k]for k in keys)
   assert new['private_process_state10']['schema']==old['identity']['private_process_state10']['schema'];j['fresh_compiled_identity_fields_literal_to_retained_actor']=list(keys);save()
   argv=[sys.executable,'-B',D/'compact_continuation14.py','--provider',a.provider,'--bundle',bundle,'--case',a.case,'--opt',a.opt,'--output',a.output/'focused'];tick=time.monotonic()
   with(a.output/'focused.stdout').open('wb')as so,(a.output/'focused.stderr').open('wb')as se:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=so,stderr=se,timeout=180)
   j['events'].append(dict(label='actual-own-cold',argv=list(map(str,argv)),returncode=q.returncode,seconds=time.monotonic()-tick));save();assert q.returncode==0
  j.update(status='ACTUAL_COMPACT_PREFLIGHT_REFUSALS_AND_LITERAL_SCIENCE_DEPENDENCIES_PASS',fresh_native_own_cold_executed=a.build_candidate,full_season_model_days_reexecuted=0,inherits_science_only_under_literal_compile_inputs=True)
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
