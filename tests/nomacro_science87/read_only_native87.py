"""Corrected current read/control of original native87 packages: only Git child processes allowed."""
import argparse,contextlib,io,json,os,stat,subprocess,sys
from pathlib import Path,PurePosixPath
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science87.original_native87 import OriginalNative87,SOURCE
from tests.nomacro_science87 import read_persistent87 as reader,control_persistent87 as controls

def main(output,opt,artifact=None):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');assert not output.exists();output.mkdir(parents=True)
 actual_popen=subprocess.Popen;commands=[]
 def guarded(args,*a,**kw):
  assert isinstance(args,(list,tuple)) and args and not kw.get('shell',False),'Only explicit Git argument lists permitted'
  name=Path(str(args[0])).name.lower();assert name in ['git','git.exe'] and len(args)>1 and args[1] in ['show','status','diff','rev-parse','ls-tree','cat-file','for-each-ref','merge-base','fetch'],('Compiler/model or unknown child refused',name,str(args[1:3]))
  commands.append(list(map(str,args)));return actual_popen(args,*a,**kw)
 subprocess.Popen=guarded
 try:
  original=OriginalNative87(opt,artifact)
  if os.environ.get('GITHUB_ACTIONS')=='true':assert original.descriptor['original_profile_matches_current_host']
  directory=output/'original-model-input';directory.mkdir();before={}
  for name in sorted(original.members):
   pure=PurePosixPath(name);assert not pure.is_absolute() and '..' not in pure.parts and '\\' not in name and ':' not in name
   info=original.z.getinfo(name);assert not stat.S_ISLNK(info.external_attr>>16)
   target=directory.joinpath(*pure.parts);assert target.resolve().is_relative_to(directory.resolve());target.parent.mkdir(parents=True,exist_ok=True);body=original.read(name);target.write_bytes(body);before[name]=H(body)
  with contextlib.redirect_stdout(io.StringIO()):r=reader.main(directory,output/'CURRENT_INDEPENDENT_READ87.json')
  old=json.loads(original.read('PRODUCER_INDEPENDENT_READ87.json'));a,b=dict(old),dict(r);assert a.pop('actual_reader')==SOURCE and b.pop('actual_reader')==actor and a==b
  # Deliberately put the final current control report inside the observed model
  # directory: positive BASELINE/AFTER reports must remain in memory. All151
  # original files remain literal; this one declared final report is new output.
  with contextlib.redirect_stdout(io.StringIO()):c=controls.main(directory,directory/'CORRECTED_CURRENT_CONTROLS87.json')
  after={p.relative_to(directory).as_posix():H(p.read_bytes()) for p in directory.rglob('*') if p.is_file()}
  added=set(after)-set(before);assert added=={'CORRECTED_CURRENT_CONTROLS87.json'} and all(after[n]==sha for n,sha in before.items())
  assert len(c['refused'])==36 and c['positive_control_reports_kept_in_memory'] and c['all_original_source_and_raw_bytes_unchanged'] and c['full_baseline_report_exact_after_controls']
  assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 finally:subprocess.Popen=actual_popen
 r=dict(status='CURRENT87_READ_ONLY_ORIGINAL_NATIVE_MODEL_ENERGY_AND_CORRECTED_36_CONTROLS_PASS',actual_reader=actor,actual_original_producer=SOURCE,optimization=opt,current_reader_host=os.name,original=original.descriptor,original_native_jobs_remain_failure=True,original_model_and_independent_read_steps_remain_success=True,corrected_current_independent_report_equal_original_after_actual_reader_only=True,original_regular_members_read_and_unchanged=151,original_member_sha256=before,only_declared_new_control_output_added=True,declared_new_control_output='CORRECTED_CURRENT_CONTROLS87.json',corrected_immutable_directory_guard_tested_with_output_inside_input_directory=True,corrected_physical_recovery_and_cold_controls_refused=36,observed_child_commands=commands,only_explicit_Git_children_permitted=True,compiler_executions=0,model_executions=0,new_heat_periods=0,all_original_energy_and_mass_limits_unchanged=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'READ_ONLY87_RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--original-artifact',type=int);a=p.parse_args();main(a.output.resolve(),a.opt,a.original_artifact)
